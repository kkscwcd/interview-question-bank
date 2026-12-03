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

**In more depth:**

Use a work queue when one logical worker should process each task from a consumer group. Multiple consumers compete for messages to scale processing. Use publish-subscribe when several independent capabilities each need their own copy of an event. In Kafka, separate consumer groups provide independent subscriptions. In Solace, separate durable queues can subscribe to the same topic. With SQS, fan-out usually uses SNS or EventBridge to deliver copies into separate queues.

The choice is about business ownership, not merely broker vocabulary. A topic can feed queues, and a log can support competing consumers through groups. Define failure isolation: one slow subscriber should not block unrelated subscribers. Give each consumer its own retry and dead-letter policy where possible.

For commands, avoid broadcasting work that must be executed once unless every handler is intentionally part of the command. For events, avoid sharing one competing queue among unrelated consumers, because only one would receive each message.

**Key concepts:** competing consumers, consumer group, fan-out, durable subscription, queue per capability

> **Interview trap:** Multiple application instances in the same consumer group scale one logical subscriber; they do not create multiple business deliveries.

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

**In more depth:**

At-most-once means a message is processed zero or one time: failures may lose work, but duplicates are avoided by not retrying. At-least-once retries until acknowledgement, so work should eventually occur but duplicates are possible. Most durable brokers and real systems operate with at-least-once delivery at application boundaries.

"Exactly once" must be scoped precisely. A broker may deduplicate producer retries or atomically commit input offsets and Kafka output records, but it cannot automatically make an arbitrary database, email system, and REST service participate in the same atomic transaction. End-to-end effects generally require idempotency, deduplication, transactional outbox/inbox records, or business reconciliation.

In an interview, state the failure window. If processing succeeds but acknowledgement fails, the message is delivered again. If acknowledgement happens before the side effect, a crash can lose work. Choose the acknowledgement boundary based on the required trade-off and make the handler safe to repeat.

**Key concepts:** acknowledgement boundary, retry, deduplication, idempotent side effect, scoped exactly-once

> **Interview trap:** Never claim exactly-once end-to-end without naming the transaction boundary and every participating system.

**In more depth:**

At-most-once may lose a message but does not redeliver it. At-least-once retries until acknowledgement, so duplicates are possible. Most durable brokers and queue consumers should be treated as at-least-once at the application boundary.

Exactly-once is always scoped. Kafka transactions can provide exactly-once processing for supported Kafka read-process-write pipelines when producers, consumers, topics, and isolation are configured correctly. That does not automatically make a MySQL update, email, or third-party billing call exactly once.

For business correctness, I design an idempotent effect: stable operation ID, unique constraint or conditional write, transactional state transition, and replay-safe external integration. The question I answer is not only how many times the message was delivered, but how many times the business effect was applied.

**Likely follow-up questions:**

- Can SQS Standard deliver a message more than once?
- Does Kafka exactly-once cover an external REST call?
- What is the difference between duplicate delivery and duplicate business effect?

> **Senior signal:** Always state the scope of exactly-once. Interviewers look for overclaims.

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

## What is the difference between an event and a command? Compare event notification and event-carried state transfer.

A command is an instruction addressed to a capability, such as CreateSalesLead. It can be accepted or rejected and usually has one logical owner. An event is an immutable statement that something already happened, such as UserRegistered. Producers should not know which consumers will react.

Event notification carries minimal data, often an entity ID, so consumers query the source for details. This keeps messages small but adds runtime coupling, extra calls, and failure modes. Event-carried state transfer includes the data consumers need, improving autonomy and replayability but increasing payload governance, privacy exposure, and schema evolution work.

Name events in past tense and commands in imperative form. Do not publish a vague UserEvent with a mutable action field as the only contract. Model business meaning, ownership, versioning, and retention. A senior engineer also asks whether the message represents a fact, a work request, or a reply because that decision drives routing, retries, and authorization.

**Key concepts:** command, domain/integration event, event notification, event-carried state transfer

> **Interview trap:** An event should not instruct every consumer how to behave; that turns choreography into hidden orchestration.

## What should a production event envelope contain, and how do you evolve schemas safely?

A useful envelope commonly includes a unique event ID, event type, schema version, occurred-at timestamp, producer or source, correlation ID, causation ID, tenant or partition key where relevant, trace context, and payload. Put routing metadata in headers only when every required consumer preserves those headers; critical business meaning should not depend on fragile transport-specific metadata.

Use Avro, Protobuf, JSON Schema, or governed JSON contracts. Define compatibility rules and test them in CI. Backward compatibility generally means new consumers can read old data or old consumers can read new producer data depending on the registry terminology; say which direction you mean. Add optional fields with defaults, avoid changing field meaning, and use a new event type for a fundamentally different fact.

Treat sensitive data as a contract concern. Minimize personally identifiable information, define retention, encrypt where necessary, and avoid placing secrets in headers or logs. Version the schema, not every deployment.

**Key concepts:** event ID, type, version, timestamp, correlation/causation, schema registry, compatibility

> **Interview trap:** Renaming or repurposing a field is often more dangerous than adding a new optional field.

## How do you preserve event ordering while still scaling consumers?

Global ordering is expensive and usually unnecessary. Identify the business entity that requires order, such as userId, orderId, or accountId, and route all messages for that key to the same Kafka partition, Solace queue flow strategy, or SQS FIFO message group. Different keys can then process in parallel.

Ordering at the broker does not guarantee ordered business effects when the consumer uses multiple worker threads, asynchronous callbacks, retries, or remote calls. A failed earlier message can be bypassed by later work unless the retry design deliberately blocks or isolates that key. Include sequence numbers or aggregate versions when consumers must detect gaps or stale events.

Adding Kafka partitions changes key-to-partition mapping for default hash partitioning and does not reorder records already stored, but it can affect future key placement. SQS FIFO ordering is within a message group, not across the queue. Solace ordering guarantees depend on delivery mode, endpoint, and consumer design.

**Key concepts:** partition key, message group ID, aggregate version, per-key serialization

> **Interview trap:** "Kafka preserves order" is incomplete. Kafka preserves order within a partition, and the application can still violate it.

## Compare saga choreography, saga orchestration, transactional outbox, and inbox patterns.

A saga coordinates a business transaction across services using local transactions and compensating actions. In choreography, services react to events and publish subsequent events. It is loosely coupled but the overall flow can become hard to visualize and change. In orchestration, a coordinator sends commands and records saga state. This makes timeouts, retries, and observability explicit but centralizes workflow logic.

The transactional outbox reliably captures messages to publish from a local database transaction. The inbox or processed-event pattern makes a consumer idempotent. These patterns support a saga but are not themselves the saga. Compensation is also not a database rollback; it is a new business action, such as releasing inventory or issuing a refund, and it can fail.

Persist workflow state, deadlines, correlation IDs, and attempted compensations. Design for late and duplicate messages. For long-running workflows, a durable orchestrator or workflow engine can be safer than a chain of in-memory callbacks.

**Key concepts:** choreography, orchestration, compensating action, outbox, inbox, workflow state

> **Interview trap:** Do not hold one database transaction open across several services to simulate a distributed transaction.

## Scenario: a user signs up, the service receives an event, saves data, extracts fields, and sends them to a Sales system. Which annotations and APIs do you use?

First identify the inbound transport. For HTTP signup, use @PostMapping. For Kafka, use @KafkaListener. For Solace through JMS, use @JmsListener; with Spring Cloud Stream, the preferred programming model is a @Bean Consumer\<Message\<UserSignedUp\>\>. For AWS SQS with Spring Cloud AWS, use @SqsListener. For an event only inside the same Spring process, use @EventListener or @TransactionalEventListener.

Persist through a @Service method marked @Transactional, using a @Repository or Spring Data repository. Map the event to a domain command and validate it. Store a processed-event key and the user change atomically. If Sales is called by HTTP, use RestClient or WebClient, or a declarative @HttpExchange/@PostExchange interface; there is no @WebClient. If Sales receives Kafka, use KafkaTemplate; Solace JMS uses JmsTemplate, Cloud Stream uses StreamBridge or a function output; SQS uses SqsTemplate or the AWS SDK client.

For reliability, avoid saving to the database and directly pushing to Sales as an uncoordinated dual write. Save an outbox record in the user transaction. A publisher sends it, retries transient failures, and records delivery. Make the Sales operation idempotent by event ID.

**Key concepts:** @PostMapping, @KafkaListener, @JmsListener, @SqsListener, @Bean Consumer, @Transactional, template/client APIs

> **Interview trap:** The correct outbound answer is often an API object, not an annotation. @SendTo is optional listener reply routing, not the universal way to publish.

```java
@KafkaListener(topics = "user.signed-up", groupId = "sales-enricher")
public void onUserSignedUp(UserSignedUp event) {
    signupApplicationService.handle(event);
}

@Service
class SignupApplicationService {
    @Transactional
    public void handle(UserSignedUp event) {
        if (!inboxRepository.tryInsert(event.eventId())) return;
        User user = userRepository.save(User.from(event));
        outboxRepository.save(SalesLeadRequested.from(user, event.eventId()));
    }
}
```

## When should a workflow be event-driven rather than synchronous?

I choose synchronous communication when the caller needs an immediate authoritative result and the dependency can meet the latency and availability requirement. I choose an event-driven workflow when producers and consumers should be decoupled in time, when multiple consumers react independently, when buffering absorbs load spikes, or when the business process is naturally asynchronous.

Event-driven does not mean simpler. It introduces at-least-once delivery, duplicates, ordering scope, eventual consistency, schema evolution, replay, and more operational state. I define the event owner, semantic meaning, key, version, retention, acknowledgement point, retry policy, and recovery path before implementation.

A useful hybrid is a synchronous command that commits local state and an outbox record, then returns. Asynchronous consumers update external systems and notifications without holding the request open.

**Likely follow-up questions:**

- When would asynchronous processing be a poor choice?
- How does a client learn that the asynchronous workflow completed?
- What state must be persisted before returning 202 Accepted?

> **Senior signal:** Explain the business latency requirement and the extra consistency and operational costs of messaging.

## How do you preserve ordering without destroying scalability?

I define the smallest required ordering scope. Billing-account events may need order per account, not globally. Kafka uses the same partition key for one account. SQS FIFO uses a message-group ID. RabbitMQ or Solace designs normally route related work to a queue or consumer model that preserves the required sequence.

Even with broker ordering, retries, dead-letter replay, producer concurrency, and multiple upstream systems can create stale or out-of-order business versions. I include aggregate version, sequence, or effective time and reject, buffer, or reconcile invalid transitions.

Global ordering creates a throughput bottleneck and a large failure domain. If events are independent, I allow parallelism. If strict order is essential, I explain the availability and latency trade-off.

**Likely follow-up questions:**

- Does Kafka guarantee order across partitions?
- How does an SQS FIFO message-group ID affect concurrency?
- What should a consumer do with version 12 if version 11 is missing?

> **Senior signal:** State the ordering scope and add application-level version validation. Broker order is not the whole answer.

## Which Spring annotations or APIs receive and send data for HTTP, Kafka, SQS, RabbitMQ, and Solace?

Receiving is usually annotation- or function-driven; sending is usually a template, client, or publisher API rather than an annotation. I answer the transport first, because there is no one generic push annotation.

HTTP inbound uses @RestController with @PostMapping or another mapping annotation. Kafka receives with @KafkaListener and sends with KafkaTemplate. SQS with Spring Cloud AWS receives with @SqsListener and sends with SqsTemplate or AWS SDK v2 SqsClient. RabbitMQ receives with @RabbitListener and sends with RabbitTemplate. Solace through JMS receives with @JmsListener and sends with JmsTemplate; through Spring Cloud Stream it receives through a Consumer or Function bean and sends with StreamBridge or an output binding.

For outbound HTTP, use RestClient, WebClient, an @HttpExchange interface, OpenFeign where adopted, or a vendor SDK. @WebClient does not exist.

```java
@PostMapping("/events") // HTTP
@KafkaListener(topics = "accounts") // Kafka
@SqsListener("account-events") // SQS via Spring Cloud AWS
@RabbitListener(queues = "accounts.q") // RabbitMQ
@JmsListener(destination = "ACCOUNTS.Q")// JMS / Solace JMS

// Send
kafkaTemplate.send("accounts", key, event);
sqsTemplate.send("account-events", event);
rabbitTemplate.convertAndSend("billing.x", "account.changed", event);
jmsTemplate.convertAndSend("ACCOUNT.CHANGED.TOPIC", event);
streamBridge.send("accountChanged-out-0", event);
restClient.post().uri("/sales/accounts").body(request).retrieve();
```

> **Don't say:** Do not invent a send annotation. Spring messaging sends are normally method calls on KafkaTemplate, SqsTemplate, RabbitTemplate, JmsTemplate, StreamBridge, or a broker SDK.

**Likely follow-up questions:**

- Which library provides @SqsListener?
- What annotation is used to send with Kafka?
- How would you receive multiple payload types from one Kafka topic?

> **Senior signal:** First name the exact API. Then explain transaction, acknowledgement, retry, and idempotency semantics.

## How do you evolve event schemas and choose choreography versus orchestration?

Events are contracts. I use a schema registry or equivalent governance for Avro, Protobuf, or JSON Schema, define compatibility rules, and make changes additive where possible. Consumers tolerate unknown fields, producers do not remove required fields until all consumers migrate, and semantic changes use a new field or event version rather than silently changing meaning.

Choreography lets services react to events without a central coordinator and is effective for simple, loosely coupled flows. As the workflow grows, implicit dependencies, debugging difficulty, and compensation logic can become hard to manage. Orchestration uses a stateful coordinator to issue commands and track each step, timeout, and compensation. It improves visibility for complex billing workflows but creates a coordinator that must be highly reliable.

Notifications are treated as a workflow step with an outbox, idempotent provider key, delivery status, bounded retry, and reconciliation. A successfully committed billing change should not be rolled back because an email provider is temporarily down.

**Likely follow-up questions:**

- What schema changes are backward compatible?
- When does choreography become an accidental distributed monolith?
- How do you guarantee a notification is not silently lost?

> **Senior signal:** Combine contract compatibility with workflow visibility and compensation. Avoid presenting choreography or orchestration as universally superior.

SECTION 08 \| QUESTIONS 78-85
