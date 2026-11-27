---
title: Solace PubSub+
order: 4
---

## What is Solace PubSub+ and what are its key concepts?

Solace PubSub+ is an event broker, available as software, cloud service or hardware appliance, widely used in banking and enterprise integration. Several brokers can be linked into an **event mesh** across data centres and clouds.

- **Message VPN**: a virtual broker inside a broker, with its own clients, queues and security (like a vhost).
- **Topic**: a hierarchical string with `/` levels, e.g. `acme/orders/created/eu/42`. Topics don't have to be created in advance.
- **Queue**: a durable endpoint that stores **guaranteed** messages until consumers acknowledge them. Queues **subscribe to topics**, so publishers send to topics and consumers read from queues.
- **Direct messaging**: topic messages that are not persisted (at-most-once). Very low latency, used for market data or telemetry.
- **Guaranteed (persistent) messaging**: messages are spooled to queues and acknowledged (at-least-once).
- **DMQ (dead message queue)**: where messages go after too many redeliveries or when they expire.
- **Protocols**: Solace's SMF API (JCSMP for Java), JMS, MQTT, AMQP 1.0, REST and WebSocket, all interoperable on the same topics.

## How do Solace topic wildcards work?

- `*` matches **one level** (and can be used as a prefix within a level, e.g. `ord*`).
- `>` matches **one or more levels**, and only at the end.

| Subscription | Matches | Doesn't match |
|---|---|---|
| `acme/orders/*/eu` | `acme/orders/created/eu` | `acme/orders/created/us` |
| `acme/orders/>` | `acme/orders/created/eu/42`, `acme/orders/cancelled` | `acme/payments/x` |
| `acme/*/created/>` | `acme/orders/created/eu`, `acme/invoices/created/uk/1` | `acme/orders/cancelled/eu` |

A good topic taxonomy (`<domain>/<entity>/<verb>/<region>/<id>`) lets consumers subscribe exactly to what they need, and lets the broker filter instead of your code.

## What is the difference between exclusive and non-exclusive queues?

- **Exclusive queue**: many consumers can bind, but only **one is active** and receives all messages; the others are on standby and take over if it fails. This gives **strict ordering plus failover**.
- **Non-exclusive queue**: messages are **load-balanced** round-robin across all bound consumers. This gives higher throughput, but **no ordering** across messages.
- **Partitioned queue**: a non-exclusive queue split into partitions. Messages with the same key stay in order, while different keys are processed in parallel (next question).

## What is a Solace partitioned queue and how do you consume from it?

A partitioned queue (PubSub+ broker 10.4 and later) is a non-exclusive queue with a configured **partition count**. It gives Kafka-like **per-key ordering with horizontal scaling**:

1. The **publisher sets a partition key** on each message, using the `JMSXGroupID` message property (JMS) or the equivalent user property in other APIs.
2. The broker **hashes the key** to pick a partition, so all messages for `order-42` go to the same partition in order.
3. Each partition is delivered to **only one consumer flow at a time**, so per-key ordering is preserved.
4. When consumers join or leave, the broker **rebalances** partitions among them automatically (after a configurable rebalance delay). There's no client-side coordination code.

Publishing with a partition key over JMS:

```java
jmsTemplate.convertAndSend("acme/orders/created/eu", event, message -> {
    message.setStringProperty("JMSXGroupID", event.orderId());     // partition key
    return message;
});
```

With Spring Cloud Stream and the Solace binder, set the binder's partition-key header (`SolaceBinderHeaders.PARTITION_KEY`) on the outgoing message.

On the consumer side there is nothing special: bind several consumers (instances or threads) to the queue as usual, and the broker assigns partitions. Scale consumers up to the partition count; extra consumers stay idle. Pick enough partitions for future growth, because changing the count re-maps keys to partitions.

Compared with Kafka: in Kafka the **producer** picks the partition and the **consumer group** coordinates assignment. In Solace, publishers only provide a key and the **broker** does both partitioning and assignment.

## How do you connect Spring Boot to Solace?

There are three common options:

1. **Solace JMS starter** (`com.solace.spring.boot:solace-jms-spring-boot-starter`): standard Spring JMS with `JmsTemplate` and `@JmsListener`.
2. **Solace Java (JCSMP) starter** (`solace-java-spring-boot-starter`): the native API through a `SpringJCSMPFactory` bean. Most features, more code.
3. **Spring Cloud Stream Solace binder** (`com.solace.spring.cloud:spring-cloud-starter-stream-solace`): functional `Consumer`/`Function` beans, and the binder provisions queues and subscriptions for you.

JMS configuration:

```yaml
solace:
  jms:
    host: tcps://mr-broker.messaging.solace.cloud:55443
    msgVpn: acme-prod
    clientUsername: order-service
    clientPassword: ${SOLACE_PASSWORD}
```

```java
@Configuration
@EnableJms
class SolaceJmsConfig {
    @Bean
    DefaultJmsListenerContainerFactory queueListenerFactory(ConnectionFactory connectionFactory) {
        var factory = new DefaultJmsListenerContainerFactory();
        factory.setConnectionFactory(connectionFactory);
        factory.setSessionTransacted(true);          // redeliver if the listener throws
        factory.setConcurrency("3-10");              // consumers on a non-exclusive/partitioned queue
        return factory;
    }
}

@Component
@Slf4j
class OrderJmsListener {
    @JmsListener(destination = "q.billing.orders", containerFactory = "queueListenerFactory")
    public void onOrder(OrderCreated event,
                        @Header(JmsHeaders.MESSAGE_ID) String messageId,
                        @Header(name = "JMSXGroupID", required = false) String partitionKey) {
        log.info("Order {} (key {})", event.orderId(), partitionKey);
        billing.createInvoice(event);
    }
}
```

Publish to a topic with `jmsTemplate.setPubSubDomain(true)` and `jmsTemplate.convertAndSend("acme/orders/created/eu", event)`. The queue `q.billing.orders` would subscribe to `acme/orders/created/>` on the broker.

## How do you consume Solace messages with Spring Cloud Stream?

```java
@Configuration
class BillingFunctions {
    @Bean
    Consumer<Message<OrderCreated>> billOrder(BillingService billing) {
        return message -> {
            Destination topic = message.getHeaders().get(SolaceHeaders.DESTINATION, Destination.class);
            log.debug("Received on {}", topic);
            billing.createInvoice(message.getPayload());
        };
    }
}
```

```yaml
spring:
  cloud:
    function:
      definition: billOrder
    stream:
      bindings:
        billOrder-in-0:
          destination: acme/orders/created/>     # topic subscription added to the queue
          group: billing                          # durable queue: scst/wk/billing/plain/<destination>
          consumer:
            max-attempts: 3                       # local retries before rejecting
            concurrency: 3
      solace:
        bindings:
          billOrder-in-0:
            consumer:
              queue-name-expression: "'q.billing.orders'"   # use your own queue name
              auto-bind-error-queue: true                    # failed messages go to an error queue
              error-queue-max-delivery-attempts: 3
      binders:
        solace-broker:
          type: solace
          environment:
            solace:
              java:
                host: tcps://mr-broker.messaging.solace.cloud:55443
                msgVpn: acme-prod
                clientUsername: order-service
                clientPassword: ${SOLACE_PASSWORD}
```

- With a **`group`**, the binder creates a **durable queue** (shared by all instances, so they load-balance) and subscribes it to the destination topic.
- **Without a group**, each instance gets a temporary anonymous queue that disappears when it disconnects (pub/sub, no durability).
- Publish with `StreamBridge.send("acme/orders/created/eu", event)`, or set the `BinderHeaders.TARGET_DESTINATION` header to pick the topic per message.

## How do acknowledgments, redelivery and DMQs work in Solace?

- Guaranteed messages stay on the queue until the consumer **acknowledges** them. JCSMP uses client-ack mode with `message.ackMessage()`; Spring JMS acks after the listener returns (or commits the transacted session); the Spring Cloud Stream binder acks after the function returns.
- If the consumer fails (exception, `NACK`, disconnect), the broker **redelivers** the message, setting the redelivered flag.
- Each queue has a **max redelivery count** and an optional **message TTL**. When exceeded, messages that are **DMQ-eligible** move to the queue's **dead message queue** (the default is `#DEAD_MSG_QUEUE`); others are discarded.
- In Spring Cloud Stream, you can take control of the ack manually:

```java
@Bean
Consumer<Message<PaymentRequested>> charge(PaymentGateway gateway) {
    return message -> {
        AcknowledgmentCallback ack = StaticMessageHeaderAccessor.getAcknowledgmentCallback(message);
        ack.noAutoAck();
        try {
            gateway.charge(message.getPayload());
            AckUtils.accept(ack);
        } catch (TemporaryFailure ex) {
            AckUtils.requeue(ack);          // redeliver later
        } catch (Exception ex) {
            AckUtils.reject(ack);           // to the error queue / DMQ
        }
    };
}
```

## How is ordering guaranteed with Solace?

- Messages on one queue are delivered in the order they were spooled.
- With an **exclusive queue**, a single active consumer receives everything in order.
- With a **partitioned queue**, order is kept **per partition key** while scaling out.
- A **non-exclusive** queue with several consumers doesn't preserve order.
- Redelivery can reorder messages relative to newer ones in the same flow. Keep consumers idempotent and use version numbers if strict state ordering matters.

## What is the difference between Solace queues and topic endpoints?

Both store guaranteed messages. A **queue** can have **many topic subscriptions** and many consumers, and is the usual choice. A **topic endpoint** has a single subscription, set by the consumer when it binds, and exists mainly to implement **JMS durable topic subscribers**. Prefer queues with topic subscriptions in new designs.

## What features does Solace provide for reliability and operations?

- **Message replay**: replay messages from a replay log to a queue from a point in time, e.g. after a consumer bug.
- **High availability** pairs and **disaster recovery** replication between sites.
- **Message VPN bridges** and the **dynamic message routing** event mesh to route events between brokers and clouds.
- **Delayed redelivery** with back-off on queues.
- **Event Portal** to design, catalogue and govern topics and schemas.
- Rich access control (client usernames, ACL profiles on topics) and TLS/OAuth authentication.
