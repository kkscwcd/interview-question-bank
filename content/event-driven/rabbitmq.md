---
title: RabbitMQ with Spring AMQP
order: 3
---

## Explain RabbitMQ's core concepts: exchange, queue, binding, routing key.

- **Producer** publishes a message to an **exchange** (never directly to a queue), with a **routing key**.
- **Exchange** routes messages to queues according to its type and bindings.
- **Binding** connects an exchange to a queue, often with a binding key or pattern.
- **Queue** stores messages until a **consumer** receives and acknowledges them.
- **Virtual host (vhost)** isolates groups of exchanges, queues and permissions.
- **Connection / channel**: one TCP connection carries many lightweight channels.

Exchange types:

| Type | Routing |
|---|---|
| **Direct** | Routing key must equal the binding key (`order.created`) |
| **Topic** | Pattern match on dot-separated words: `*` = exactly one word, `#` = zero or more (`order.*.eu`, `order.#`) |
| **Fanout** | Copies to every bound queue, ignoring the key (broadcast) |
| **Headers** | Matches on message header values instead of the routing key |

The **default exchange** (empty name) routes to the queue whose name equals the routing key.

## How do you configure RabbitMQ with Spring Boot and declare exchanges, queues and bindings?

Add `spring-boot-starter-amqp`:

```yaml
spring:
  rabbitmq:
    host: localhost
    port: 5672
    username: app
    password: ${RABBIT_PASSWORD}
    virtual-host: /orders
    listener:
      simple:
        acknowledge-mode: auto        # ack after the listener returns normally
        prefetch: 20                  # unacked messages per consumer
        concurrency: 3
        max-concurrency: 10
        retry:
          enabled: true
          max-attempts: 3
          initial-interval: 1s
          multiplier: 2
```

Declare the topology as beans. `RabbitAdmin` (auto-configured) creates them on the broker at startup:

```java
@Configuration
class RabbitConfig {
    static final String EXCHANGE = "orders.exchange";
    static final String QUEUE = "billing.order-created";

    @Bean TopicExchange ordersExchange() { return new TopicExchange(EXCHANGE); }

    @Bean Queue billingQueue() {
        return QueueBuilder.durable(QUEUE)
                .quorum()                                       // replicated, recommended for durability
                .deadLetterExchange("orders.dlx")
                .deadLetterRoutingKey("billing.order-created.dlq")
                .build();
    }

    @Bean Binding billingBinding(Queue billingQueue, TopicExchange ordersExchange) {
        return BindingBuilder.bind(billingQueue).to(ordersExchange).with("order.created.#");
    }

    @Bean MessageConverter jsonConverter() {
        return new Jackson2JsonMessageConverter();             // send/receive objects as JSON
    }
}
```

## How do you publish and consume messages with RabbitTemplate and @RabbitListener?

```java
@Service
@RequiredArgsConstructor
class OrderPublisher {
    private final RabbitTemplate rabbitTemplate;

    void orderCreated(OrderCreated event) {
        rabbitTemplate.convertAndSend("orders.exchange", "order.created.eu", event, message -> {
            message.getMessageProperties().setMessageId(event.eventId());   // used for idempotency
            return message;
        });
    }
}

@Component
@Slf4j
class BillingListener {

    @RabbitListener(queues = "billing.order-created", concurrency = "3-10")
    public void onOrderCreated(OrderCreated event,
                               @Header(AmqpHeaders.MESSAGE_ID) String messageId) {
        log.info("Billing order {} (message {})", event.orderId(), messageId);
        billing.createInvoice(event);
    }
}
```

You can also declare the queue, exchange and binding right on the listener:

```java
@RabbitListener(bindings = @QueueBinding(
        value = @Queue(name = "shipping.order-created", durable = "true"),
        exchange = @Exchange(name = "orders.exchange", type = ExchangeTypes.TOPIC),
        key = "order.created.#"))
public void ship(OrderCreated event) { }
```

`@RabbitListener` can also be put on a class, with `@RabbitHandler` on methods to dispatch by payload type. Returning a value from the listener sends a reply (request/reply) when the message has a `replyTo` property or the method has `@SendTo`.

## What acknowledgment modes does Spring AMQP support? How do you ack manually?

| `acknowledge-mode` | Behaviour |
|---|---|
| `AUTO` (default) | Spring acks when the listener returns normally; on an exception it rejects (requeue by default) |
| `MANUAL` | You call `basicAck` / `basicNack` yourself |
| `NONE` | Broker auto-acks on delivery (at-most-once; messages lost if the consumer crashes) |

```java
@RabbitListener(queues = "payments", ackMode = "MANUAL")
public void onPayment(PaymentRequested event, Channel channel,
                      @Header(AmqpHeaders.DELIVERY_TAG) long tag) throws IOException {
    try {
        gateway.charge(event);
        channel.basicAck(tag, false);                 // false = only this message
    } catch (TemporaryGatewayException ex) {
        channel.basicNack(tag, false, true);          // requeue = true: try again
    } catch (Exception ex) {
        channel.basicNack(tag, false, false);         // requeue = false: goes to the DLX if configured
    }
}
```

Be careful with requeue = true on errors that will never succeed: the message loops forever. Throwing **`AmqpRejectAndDontRequeueException`** in `AUTO` mode rejects without requeueing.

## How do you handle retries and dead-letter queues in RabbitMQ?

1. **Stateless retry** in the listener container (`spring.rabbitmq.listener.simple.retry.*`): Spring retries the call in memory with back-off. After the last attempt, the default recoverer **rejects without requeue**.
2. A **dead-letter exchange (DLX)** on the queue (`x-dead-letter-exchange`, `x-dead-letter-routing-key`) receives rejected and expired messages, which are routed to a DLQ for inspection or replay.

```java
@Bean DirectExchange deadLetterExchange() { return new DirectExchange("orders.dlx"); }

@Bean Queue billingDlq() { return QueueBuilder.durable("billing.order-created.dlq").build(); }

@Bean Binding dlqBinding() {
    return BindingBuilder.bind(billingDlq()).to(deadLetterExchange()).with("billing.order-created.dlq");
}
```

For **delayed retries** without blocking a consumer thread, send failed messages to a "wait" queue with a message TTL whose DLX points back to the main queue, or use the delayed-message exchange plugin. Use `RepublishMessageRecoverer` to send failures to an error exchange with the stack trace in headers.

## What is prefetch, and how do concurrency settings work?

**Prefetch** (`basic.qos`) is the maximum number of **unacknowledged** messages the broker pushes to one consumer at a time.

- Low prefetch (1–10): fair distribution of slow, uneven tasks.
- Higher prefetch (50–250): better throughput for fast, small messages.

**Concurrency** sets how many consumers (threads) a listener container runs: `concurrency: 3` and `max-concurrency: 10` start 3 and scale up to 10 under load (`SimpleMessageListenerContainer`). Several consumers on one queue work as **competing consumers**, which means messages may be processed out of order.

## How do you guarantee message ordering in RabbitMQ?

A queue delivers messages in FIFO order, but ordering is lost when several consumers share the queue, a high prefetch is used with requeues, or retries redeliver later. Options:

- **One consumer** per queue (`concurrency = 1`), or a **single active consumer** queue (`x-single-active-consumer: true`): several consumers stand by, but only one receives messages, so you get ordering plus failover.
- **Partition by key**: route by key to several queues (the **consistent hash exchange** plugin, or a routing key that includes a shard number) with one active consumer each. Each key stays in order while you scale out.
- **RabbitMQ Streams / super streams**: partitioned, Kafka-like logs with single active consumer per partition (via `spring-rabbit-stream`).

## How do publisher confirms and returns work?

They make publishing reliable:

- **Publisher confirms**: the broker acknowledges that it has taken responsibility for the message (persisted to disk/replicated for durable queues).
- **Returns**: if a message is `mandatory` and can't be routed to any queue, the broker sends it back instead of dropping it.

```yaml
spring:
  rabbitmq:
    publisher-confirm-type: correlated
    publisher-returns: true
    template:
      mandatory: true
```

```java
CorrelationData cd = new CorrelationData(event.eventId());
rabbitTemplate.convertAndSend("orders.exchange", "order.created.eu", event, cd);
CorrelationData.Confirm confirm = cd.getFuture().get(5, TimeUnit.SECONDS);
if (!confirm.isAck()) {
    throw new IllegalStateException("Broker rejected message: " + confirm.getReason());
}

rabbitTemplate.setReturnsCallback(returned ->
        log.error("Unroutable message {} to {}", returned.getMessage(), returned.getRoutingKey()));
```

Also publish with **persistent** delivery mode (the Spring default) to **durable** or quorum queues, so messages survive a broker restart.

## What is the difference between classic, quorum queues and streams?

- **Classic queues**: the original queue type. Non-replicated (classic mirroring was removed in RabbitMQ 4.0).
- **Quorum queues**: replicated across nodes using Raft consensus. Data-safe and the recommended choice for durable work queues. They support poison-message handling with a delivery limit (`x-delivery-limit`).
- **Streams**: append-only logs that keep messages after consumption. Support replay from an offset and very high throughput, like Kafka partitions; **super streams** add partitioning.

## Kafka or RabbitMQ: how do you choose?

Choose **RabbitMQ** for task/work queues, complex routing (topic/headers exchanges), request/reply, per-message acknowledgment and delayed retries, and lower message volumes with low latency.

Choose **Kafka** for high-throughput event streaming, keeping events for replay or for new consumers to read history, event sourcing, stream processing and analytics pipelines, and strict per-key ordering at scale.

Many organisations use both: Kafka as the event backbone and RabbitMQ for task distribution inside a domain.

## What annotations, classes and methods are used most with Spring AMQP?

| Item | Purpose |
|---|---|
| `@RabbitListener` | Consumer method or class (queues, bindings, concurrency, ackMode, containerFactory) |
| `@RabbitHandler` | Method-per-payload-type inside a class-level `@RabbitListener` |
| `@QueueBinding`, `@Queue`, `@Exchange` | Declare topology inline on a listener |
| `@Payload`, `@Header`, `AmqpHeaders.*` | Bind body and metadata (`DELIVERY_TAG`, `MESSAGE_ID`, `RECEIVED_ROUTING_KEY`) |
| `@SendTo` | Send the return value as a reply |
| `RabbitTemplate.convertAndSend()` / `convertSendAndReceive()` | Publish / request-reply |
| `Queue`, `QueueBuilder`, `TopicExchange`, `DirectExchange`, `FanoutExchange`, `BindingBuilder` | Topology beans |
| `Jackson2JsonMessageConverter` | JSON conversion |
| `SimpleRabbitListenerContainerFactory` | Container settings: prefetch, concurrency, ack mode, retry advice |
| `Channel.basicAck` / `basicNack` / `basicReject` | Manual acknowledgment |
| `AmqpRejectAndDontRequeueException` | Reject without requeue (to the DLX) |
| `RabbitListenerEndpointRegistry` | Start/stop listener containers at runtime |

## Explain RabbitMQ exchanges, queues, acknowledgements, publisher confirms, and prefetch.

Producers publish to an exchange, which routes messages to queues through bindings. Direct, topic, fanout, and headers exchanges support different routing rules. Consumers receive from queues and acknowledge only after successful processing. Negative acknowledgement can requeue or reject, but unlimited requeue creates a hot loop.

Publisher confirms tell the producer whether the broker accepted the publication; they are different from consumer acknowledgements. Durable queues and persistent messages improve survivability, subject to broker configuration. Prefetch limits the number of unacknowledged messages per consumer and is a key backpressure control.

I use dead-letter exchanges or queues for exhausted retries, track unacked count and message age, and keep consumers idempotent because redelivery can occur after connection failure.

**Likely follow-up questions:**

- What is the difference between publisher confirm and consumer ack?
- How does prefetch affect throughput and fairness?
- Why is requeue=true dangerous for a poison message?

> **Senior signal:** Cover both publisher and consumer guarantees. They protect different sides of the workflow.
