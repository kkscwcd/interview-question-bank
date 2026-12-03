---
title: Idempotency, Retries & Reliability
order: 8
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

**In more depth:**

Choose a stable idempotency key, normally the producer-generated event ID or a business operation key. Within the same local database transaction as the business update, insert that key into an inbox or processed-event table with a unique constraint. If the insert conflicts, treat the event as already processed and return success. The unique constraint closes the race between concurrent deliveries.

Alternatively, make the state transition inherently conditional, such as UPDATE orders SET status='PAID' WHERE id=? AND status='PENDING', and check the affected row count. For external side effects, pass an idempotency key to the downstream API when supported or persist an outbound operation record and reconcile it.

Do not use an in-memory set or short-lived cache as the only deduplication mechanism for durable messages. Define how long keys are retained, considering broker redelivery and replay windows. Idempotency means repeating the same operation has the same intended effect; it does not mean the handler is side-effect free.

**Key concepts:** inbox table, unique constraint, event ID, conditional update, downstream idempotency key

> **Interview trap:** A SELECT followed by INSERT without a unique constraint still has a race condition.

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

**In more depth:**

The dual-write problem occurs when one use case must update a database and publish a message. Publishing first can produce an event for a transaction that later rolls back. Committing first and publishing second can lose the event if the process crashes between the two operations.

The outbox pattern writes business state and an outbox row in the same database transaction. A separate publisher claims unsent rows, publishes them, and records success. Publishing is still at-least-once, so consumers remain idempotent. Rows use stable event IDs, a status or claim token, attempt count, and timestamps. Multiple publisher instances coordinate through locking or claim updates.

Change data capture can publish outbox rows from the database log, or an application poller can do it. I monitor oldest unpublished age, publish failures, backlog, and replay operations.

```java
@Transactional
public BillingAccount createAccount(CreateAccount command) {
    BillingAccount account = repository.save(BillingAccount.create(command));
    outbox.save(new OutboxEvent(
            UUID.randomUUID(),
            "BillingAccount",
            account.getId().toString(),
            "BillingAccountCreated",
            json.write(account.toEvent()),
            Instant.now()));
    return account;
}
```

```sql
-- Claim a bounded batch without two workers taking the same rows
SELECT *
FROM outbox_event
WHERE published_at IS NULL
ORDER BY created_at, id
  FOR UPDATE SKIP LOCKED
LIMIT 100;
```

**Likely follow-up questions:**

- Can the outbox publisher send the same event twice?
- How do multiple publisher instances coordinate?
- What metric reveals a stuck outbox before customers report it?

> **Senior signal:** Say atomic local write, separate at-least-once publisher, idempotent consumers, claim coordination, and oldest-event monitoring.

## What is a dead letter queue/topic and how should you use it?

A DLQ (or DLT in Kafka) holds messages that failed after all retries, so one bad message doesn't block or slow the rest.

Good practice:

- Retry **transient** failures (timeouts, 503s, deadlocks) with exponential back-off and a limit.
- Send **permanent** failures (validation errors, unparseable messages, unknown references) to the DLQ **immediately**.
- Include diagnostic headers: original topic/queue, partition/offset, exception class and message, timestamp, attempt count.
- **Alert** when messages land in the DLQ, and have a tool or runbook to inspect, fix and **replay** them.
- Keep the DLQ consumer idempotent too, because replays create duplicates by design.

**In more depth:**

A poison message repeatedly fails because of invalid content, incompatible schema, deterministic code behavior, or a permanent dependency rejection. It must not block a partition or cycle indefinitely.

The dead-letter record should preserve original payload, headers, event ID, source destination, timestamp, failure category, stack or diagnostic reference, and attempt count. Sensitive data is protected. Alerts are based on rate and age, not only total count.

Replay is an operational feature, not a manual copy-paste. The operator corrects the cause, selects messages with authorization, records who initiated replay, preserves or deliberately creates an operation ID, sends through the normal validation and idempotency path, and observes the result. Some messages require a compensating business decision rather than replay.

**Likely follow-up questions:**

- Should every exception go directly to the DLQ?
- How do you stop one Kafka poison pill from blocking a partition?
- What audit data is required for replay?

> **Senior signal:** Include diagnosis, security, operator workflow, idempotency, and the possibility that replay is not the correct remediation.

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

## How do you distinguish transient failures, poison messages, and business rejections?

A transient failure may succeed later: timeout, throttling, temporary database unavailability, or broker disconnect. Retry it with bounded exponential backoff, jitter, and an overall deadline. A poison message cannot be parsed or validated because its bytes or schema are incompatible; repeated business execution will not fix it. Route it to quarantine or a dead-letter destination with diagnostic metadata.

A business rejection is a valid message that violates a domain rule, such as an already-closed account. Retrying unchanged input may be pointless. Record the rejection, publish a compensating or failure event when the workflow requires it, and acknowledge the original to prevent an infinite loop.

Retry ownership must be clear. Layered retries in the HTTP client, listener container, broker redelivery, and orchestrator can multiply into a retry storm. Define one primary retry policy per boundary, classify exceptions, cap attempts and elapsed time, and alert on dead-letter growth.

**Key concepts:** transient classification, exponential backoff, jitter, quarantine, DLQ/DMQ, retry budget

> **Interview trap:** A dead-letter queue is not a trash bin. It needs ownership, alarms, diagnosis, and controlled replay.

## Give a concrete production example of an idempotent event handler.

A credible answer based on a Solace integration is: SAP published a business event through a Solace queue and our Spring Boot connector processed it before updating a downstream AEM or Sales system. Because broker delivery and retries can repeat an event, I used the upstream event ID as the idempotency key.

The handler first attempted to insert that ID into a processed-event or inbox table protected by a unique constraint. In the same local database transaction, it validated the payload and applied the required state change. If the insert failed with a duplicate-key condition, the handler treated the message as already processed and returned success without repeating the business update. The message was acknowledged only after the transaction completed.

For the downstream call, the safest design is to persist an outbox or integration job in that same transaction and invoke the external system separately with its own idempotency key. Metrics tracked processed, duplicate, retried, and dead-letter outcomes. Adapt the exact persistence and acknowledgement details to what your project actually used.

**Likely follow-up questions:**

- Why is an in-memory Set not sufficient?
- What happens if the service commits and crashes before acknowledgement?
- How do you make the downstream Sales call idempotent?

> **Senior signal:** The answer needs a durable unique key, atomic local update, acknowledgement after commit, and a separate plan for external side effects.

## How do you implement the inbox pattern?

The inbox table records consumed message identities under a unique key, usually tenant plus consumer plus event ID. The handler inserts the inbox record and changes business state in one local transaction. A duplicate insert proves the effect was already committed or is being handled according to a deliberate status model.

A simple processed marker is enough when the entire effect is local and atomic. A richer inbox can record status, payload hash, attempt count, timestamps, and error information. I compare a payload fingerprint so the same ID with different content is treated as a contract violation rather than silently ignored.

Cleanup follows retention and replay requirements. The unique key must remain at least as long as the broker or operator can replay the event.

```sql
CREATE TABLE event_inbox (
    consumer_name VARCHAR(100) NOT NULL,
    event_id VARCHAR(120) NOT NULL,
    payload_hash CHAR(64) NOT NULL,
    processed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (consumer_name, event_id)
);
```

```java
@Transactional
public void handle(AccountChanged event) {
    try {
        inboxRepository.insert("sales-sync", event.id(), sha256(event));
    } catch (DuplicateKeyException duplicate) {
        inboxRepository.verifySamePayload("sales-sync", event.id(), sha256(event));
        return;
    }
    accountService.apply(event);
    outboxRepository.add(SalesSyncRequested.from(event));
}
```

**Likely follow-up questions:**

- How long should inbox rows be retained?
- What if the same event ID arrives with a different payload?
- Why must inbox insert and business update share a transaction?

> **Senior signal:** Mention payload fingerprint and retention. These show you have thought beyond the basic unique-key diagram.

## How do you design retry with exponential backoff and jitter?

I first classify errors. Validation, authorization, unsupported schema, and permanent business rejection are not retried. Timeouts, rate limits, temporary unavailability, and selected connection failures may be retried if the operation is idempotent.

Exponential backoff spaces attempts, and jitter prevents many consumers from retrying simultaneously. The policy has a maximum attempts or elapsed-time budget and respects broker visibility, HTTP Retry-After, and the business deadline. Retries at multiple layers are coordinated so a client, service, SDK, and broker do not multiply attempts unexpectedly.

Every attempt carries the same operation ID, and metrics distinguish first attempts from retries. After the retry budget is exhausted, the message goes to a dead-letter or investigation workflow rather than looping forever.

**Likely follow-up questions:**

- What is a retry storm?
- Should a 400 response be retried?
- How do nested retry layers multiply load?

> **Senior signal:** Classification before retry is the key. Backoff alone does not make a retry safe.
