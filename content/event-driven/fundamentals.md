---
title: Event-Driven Fundamentals
order: 1
---

## What is event-driven architecture and why use it?

In an event-driven architecture, services communicate by **publishing events** ("OrderPlaced", "PaymentFailed") to a broker instead of calling each other directly. Interested services **subscribe** and react on their own schedule.

Benefits:

- **Loose coupling**: the producer doesn't know who consumes the event, so you can add consumers without changing it.
- **Resilience**: if a consumer is down, events wait in the broker and are processed when it comes back.
- **Scalability**: consumers scale independently and absorb traffic spikes.
- **Audit and replay**: with a log-based broker like Kafka you can replay history.

Trade-offs: eventual consistency, harder debugging and tracing, duplicate and out-of-order messages, and the need for schema management.

## What is the difference between a message queue and a publish/subscribe topic?

- **Queue (point-to-point)**: each message is delivered to **one** consumer. Several consumers on the same queue share the work (competing consumers). Example: an `email-jobs` queue.
- **Topic (publish/subscribe)**: each message is delivered to **every** subscriber. Example: `order.placed` read by billing, shipping and analytics.

Brokers combine both. In Kafka, each **consumer group** gets every message (pub/sub between groups), while consumers inside one group share partitions (queue-like). In RabbitMQ, an exchange fans messages out to several queues. In Solace, a queue can subscribe to topics, so topic messages are stored in a queue for its consumers.

## Compare Kafka, RabbitMQ and Solace.

| | Apache Kafka | RabbitMQ | Solace PubSub+ |
|---|---|---|---|
| Model | Distributed, partitioned **log**; consumers track offsets | **Message broker** with exchanges routing to queues | Event broker with hierarchical **topics** and queues |
| Message retention | Kept for a configured time/size, even after reading; replay possible | Removed once acknowledged (Streams add a log) | Removed once acknowledged; replay log optional |
| Ordering | Per partition | Per queue (single consumer) | Per queue / per partition of a partitioned queue |
| Routing | By topic and partition key | Flexible: direct, topic, fanout, headers exchanges | Rich topic wildcards (`orders/*/created`, `orders/>`) |
| Throughput | Very high (millions/s), batch-oriented | High, lower latency per message | High, low latency; hardware appliances available |
| Protocols | Kafka protocol | AMQP 0-9-1, MQTT, STOMP, AMQP 1.0 | SMF, JMS, MQTT, AMQP 1.0, REST, WebSocket |
| Typical use | Event streaming, logs, analytics, event sourcing | Task queues, request/reply, complex routing | Enterprise/financial event mesh, hybrid cloud, many protocols |

## What are delivery guarantees: at-most-once, at-least-once and exactly-once?

- **At-most-once**: a message is delivered zero or one times. Acknowledge (commit) **before** processing. Fast, but messages can be lost if the consumer crashes.
- **At-least-once**: a message is delivered one or more times. Acknowledge **after** processing. Nothing is lost, but a crash after processing and before acknowledging causes a **redelivery**. This is the most common choice.
- **Exactly-once**: the effect happens once. Kafka offers exactly-once **within Kafka** (idempotent producer + transactions for read-process-write). Once there are external side effects (database writes, emails, payments), you get exactly-once only by combining at-least-once delivery with an **idempotent consumer**.

## What is an event vs a command vs a query message?

- **Event**: a fact that already happened, named in the past tense: `OrderPlaced`, `PaymentCaptured`. The producer doesn't care who reacts. Pub/sub.
- **Command**: a request to do something, named in the imperative: `ShipOrder`, `SendInvoice`. Sent to one specific handler, which may reject it. Point-to-point.
- **Query**: asks for data and expects a reply; usually better as a synchronous API call.

Mixing them up (e.g. publishing "commands" disguised as events) creates hidden coupling.

## What are common event-driven patterns?

- **Event notification**: a small event ("Order 42 changed"); consumers call back for details.
- **Event-carried state transfer**: the event contains the data consumers need, so they don't call back.
- **Event sourcing**: store the sequence of events as the source of truth and rebuild state by replaying them.
- **CQRS**: separate write models from read models; events update the read models.
- **Saga**: a business transaction across services, as a series of local transactions with compensating actions on failure. **Choreography**: services react to each other's events. **Orchestration**: a central orchestrator sends commands.
- **Transactional outbox**: write the event to an outbox table in the same DB transaction as the business change, then publish it.
- **Dead letter queue (DLQ)**: park messages that keep failing so they don't block the rest.

## How do Spring application events work (@EventListener, @TransactionalEventListener)?

Spring has an in-process event bus, useful for decoupling modules inside one application:

```java
public record OrderPlacedEvent(Long orderId, String customerEmail) { }

@Service
@RequiredArgsConstructor
class OrderService {
    private final ApplicationEventPublisher events;
    private final OrderRepository orders;

    @Transactional
    public Order place(CreateOrderRequest req) {
        Order order = orders.save(Order.from(req));
        events.publishEvent(new OrderPlacedEvent(order.getId(), req.email()));
        return order;
    }
}

@Component
class OrderNotifications {

    @EventListener                                   // runs immediately, in the same transaction and thread
    void audit(OrderPlacedEvent e) { }

    @Async
    @TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT)   // only if the order was committed
    void sendEmail(OrderPlacedEvent e) { }
}
```

- `@EventListener` runs synchronously by default; add `@Async` to run it in another thread.
- `@TransactionalEventListener` waits for the transaction outcome (`AFTER_COMMIT` by default; also `AFTER_ROLLBACK`, `AFTER_COMPLETION`, `BEFORE_COMMIT`), so you never email about an order that was rolled back.
- These events live in memory: they are lost if the app crashes. For cross-service or must-not-lose events, use a broker plus the outbox pattern. **Spring Modulith** adds an event publication registry that persists them.

## What is Spring Cloud Stream?

Spring Cloud Stream is a framework for message-driven microservices that hides broker details behind **binders** (Kafka, RabbitMQ, Solace, Pulsar, Kinesis, Azure Event Hubs…). You write plain Java functions and bind them to destinations in configuration:

```java
@Configuration
class OrderFunctions {

    @Bean
    Function<OrderPlaced, InvoiceCreated> createInvoice(InvoiceService invoices) {
        return invoices::createFor;               // consume one topic, produce to another
    }

    @Bean
    Consumer<PaymentFailed> handlePaymentFailure(OrderService orders) {
        return event -> orders.cancel(event.orderId());
    }
}
```

```yaml
spring:
  cloud:
    function:
      definition: createInvoice;handlePaymentFailure
    stream:
      bindings:
        createInvoice-in-0:  { destination: orders.placed, group: billing }
        createInvoice-out-0: { destination: invoices.created }
        handlePaymentFailure-in-0: { destination: payments.failed, group: orders }
```

Binding names follow `<function>-in-<index>` / `<function>-out-<index>`. To send messages from ordinary code, use `StreamBridge.send("orders.placed", event)`. Switching from Kafka to Solace or RabbitMQ is mostly a dependency and configuration change.

## How do you handle schema changes in events?

Events are a contract, and consumers may be deployed later than producers:

- Make **backward-compatible** changes only: add optional fields with defaults; never rename or remove fields, or change types, in place.
- Use a schema format with evolution rules (**Avro**, **Protobuf** or JSON Schema) and a **Schema Registry** (Confluent, Apicurio) that rejects incompatible schemas.
- For breaking changes, publish a new event type or version (`OrderPlaced.v2`) and run both until all consumers move.
- Consumers should ignore unknown fields (`spring.jackson.deserialization.fail-on-unknown-properties=false`, which is already the default in Spring Boot).

## How do you trace a request across services that communicate through events?

- Propagate a **correlation ID / trace context** in message headers. Micrometer Tracing (with OpenTelemetry or Brave) does this automatically for `KafkaTemplate`, `RabbitTemplate` and listeners when observation is enabled (e.g. `spring.kafka.template.observation-enabled=true` and `spring.kafka.listener.observation-enabled=true`).
- Put the trace ID in the logging MDC so log lines from all services can be joined.
- Send traces to Zipkin, Jaeger, Tempo or a commercial APM to see the whole flow.
