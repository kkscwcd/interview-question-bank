---
title: Idempotency, Retries & Reliability
order: 5
---

## What is an idempotent consumer and why do you need one?

An operation is **idempotent** if doing it twice has the same effect as doing it once. Most brokers deliver **at least once**, so the same message can arrive again because of:

- a consumer crash after processing but before acknowledging or committing the offset,
- a Kafka rebalance, or a `max.poll.interval.ms` timeout,
- producer retries or duplicate publishes,
- broker failover and redelivery, or manual replays.

An idempotent consumer detects or tolerates duplicates so that, for example, a customer is never charged twice.

## How do you implement an idempotent consumer in Spring Boot?

The most reliable way is a **processed-messages table** with a unique key, written in the **same database transaction** as the business change:

```sql
create table processed_message (
    message_id   varchar(100) primary key,
    consumer     varchar(100) not null,
    processed_at timestamp    not null
);
```

```java
@Component
@RequiredArgsConstructor
class PaymentListener {
    private final PaymentService paymentService;

    @KafkaListener(topics = "payments", groupId = "payment-service")
    public void onPayment(PaymentRequested event) {
        try {
            paymentService.processOnce(event);
        } catch (DuplicateMessageException ex) {
            log.info("Duplicate message {} ignored", event.eventId());    // ack and move on
        }
    }
}

@Service
@RequiredArgsConstructor
class PaymentService {
    private final ProcessedMessageRepository processed;
    private final PaymentRepository payments;

    @Transactional
    public void processOnce(PaymentRequested event) {
        if (processed.existsById(event.eventId())) {
            throw new DuplicateMessageException(event.eventId());
        }
        payments.save(Payment.from(event));                  // business change
        processed.saveAndFlush(new ProcessedMessage(event.eventId(), "payment-service"));
        // A concurrent duplicate fails here on the primary key (DataIntegrityViolationException)
        // and its whole transaction, including the payment, rolls back.
    }
}
```

Key points:

- The **message ID must be stable**: a business event ID set by the producer (`eventId` field, Kafka header, AMQP `messageId`, JMS message ID), not something generated on each send.
- The unique constraint, not the `existsById` check, is what guarantees correctness under concurrency. The check is only a fast path.
- Because the dedupe record and the business change commit together, a crash can never leave one without the other.
- Clean up old rows after the broker's maximum redelivery or replay window.

## What other techniques make message processing idempotent?

- **Natural idempotency**: design operations so repeats are harmless. Use "set status = SHIPPED" instead of "toggle", and **upserts** (`INSERT ... ON CONFLICT DO NOTHING/UPDATE`) instead of blind inserts.
- **Business unique keys**: a unique constraint on `payment(order_id)` makes a second payment for the same order fail.
- **Version or sequence checks**: apply an event only if `event.version == entity.version + 1`. Older or duplicate events are ignored, which also protects against reordering.
- **Distributed cache dedupe**: Redis `SET key value NX EX 86400` before processing. It's fast, but not transactional with your database, so it's best for side effects like emails, where an occasional duplicate is acceptable.
- **Idempotency keys for external APIs**: pass the event ID as the `Idempotency-Key` header to payment providers (Stripe, Adyen) so their side de-duplicates too.

## What is the Transactional Outbox pattern?

Problem (**dual write**): saving to the database and then publishing to Kafka are two separate operations. If the app crashes in between, the database says "order placed" but no event is ever sent, or vice versa.

Solution:

1. In the **same local transaction**, save the business data **and** an event row in an `outbox` table.
2. A separate **relay** reads new outbox rows and publishes them to the broker, then marks them sent.
   - **Polling publisher**: a scheduled job selects unsent rows (`FOR UPDATE SKIP LOCKED`), publishes them and updates them.
   - **Change data capture**: **Debezium** reads the database transaction log and streams outbox inserts to Kafka, with low latency and no polling.

```java
@Transactional
public Order place(CreateOrderRequest req) {
    Order order = orders.save(Order.from(req));
    outbox.save(new OutboxEvent(UUID.randomUUID().toString(), "Order", order.getId().toString(),
                                "OrderPlaced", json(order)));
    return order;                // both rows commit together, or neither does
}
```

The relay may publish an event more than once (for example, it crashes after publishing but before marking the row), so consumers must still be idempotent. The outbox guarantees **no lost events**, and idempotency handles **duplicates**.

## What is a dead letter queue/topic and how should you use it?

A DLQ (or DLT in Kafka) holds messages that failed after all retries, so one bad message doesn't block or slow the rest.

Good practice:

- Retry **transient** failures (timeouts, 503s, deadlocks) with exponential back-off and a limit.
- Send **permanent** failures (validation errors, unparseable messages, unknown references) to the DLQ **immediately**.
- Include diagnostic headers: original topic/queue, partition/offset, exception class and message, timestamp, attempt count.
- **Alert** when messages land in the DLQ, and have a tool or runbook to inspect, fix and **replay** them.
- Keep the DLQ consumer idempotent too, because replays create duplicates by design.

## How do you design retries in message consumers?

- **Blocking (in-place) retries** keep ordering but stop the partition or queue while waiting. Use them for short delays (milliseconds to a few seconds).
- **Non-blocking retries** (Kafka retry topics, RabbitMQ TTL/delay queues, Solace delayed redelivery) let other messages continue, but retried messages are processed out of order.
- Use **exponential back-off with jitter** so many consumers don't retry at the same moment.
- **Classify exceptions** into retryable and non-retryable ones.
- Put a **circuit breaker** around downstream calls. When a dependency is down, **pause the consumer** (Kafka `pause()`, stop the RabbitMQ container) instead of burning through retries and filling the DLQ.

## How do you handle out-of-order events?

- Use a **partition key** (Kafka key, Solace partition key, RabbitMQ consistent hashing) so all events for an entity go through one ordered lane.
- Put a **sequence number or version** in each event, and let consumers ignore events older than the current state (or buffer them until the gap is filled).
- Prefer **state-carrying events** ("order is now SHIPPED, version 7") over deltas, so a late event can be detected and discarded safely.
- Use event timestamps from the source, not processing time, when ordering matters for analytics.

## How do you achieve exactly-once processing end to end?

True exactly-once delivery across systems isn't possible, but you can get **exactly-once effects**:

1. **Producer**: Kafka idempotent producer (`enable.idempotence=true`, `acks=all`), plus the outbox pattern for database-originated events.
2. **Within Kafka**: transactions for consume-process-produce, with `isolation.level=read_committed` on consumers.
3. **Consumer with external side effects**: at-least-once delivery plus **idempotent processing** (dedupe table in the same DB transaction, upserts, or idempotency keys).

Alternatively, store the consumed **offset in the same database transaction** as the result, and seek to it on startup. Then the offset and the data can never disagree.

## How do you handle backpressure when consumers can't keep up?

- **Pull-based brokers** (Kafka) naturally buffer. Consumers fetch at their own pace, and lag grows instead of the consumer being overwhelmed.
- **Push-based brokers** (RabbitMQ, Solace) use **prefetch / window size** to limit unacknowledged messages per consumer.
- **Scale out** consumers, up to the partition count in Kafka or the partitions of a Solace partitioned queue.
- **Batch** work (bulk database inserts) to raise throughput.
- **Pause** consumption when a downstream dependency is saturated, and resume later.
- Monitor **lag / queue depth** and alert before retention limits or disk quotas are reached, otherwise messages can be lost.

## What should you check in an event-driven system before going to production?

- Delivery guarantee chosen per flow (at-least-once by default) and **idempotent consumers** everywhere.
- **Outbox** (or CDC) for events produced from database changes.
- **Partition keys** chosen for ordering; enough partitions for future scale.
- **Retry + DLQ** policy, alerts on DLQ arrivals, and a replay procedure.
- **Schema registry** and compatibility rules for event contracts.
- Producer durability settings: `acks=all`, replication factor 3, `min.insync.replicas=2` (Kafka); publisher confirms and quorum queues (RabbitMQ); guaranteed messaging (Solace).
- **Graceful shutdown** of listeners, so in-flight messages finish and offsets are committed.
- **Observability**: lag/queue-depth metrics, tracing headers propagated, correlation IDs in logs.
- **Security**: TLS, authentication (SASL/OAuth/certificates) and topic-level ACLs.
