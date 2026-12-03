---
title: Solace PubSub+
order: 6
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

**In more depth:**

Three common approaches are Spring JMS with the Solace JMS provider, Spring Cloud Stream with the Solace binder, and the native Solace Java API (JCSMP). JMS offers standard Jakarta Messaging concepts and works well when the application already uses Spring's JMS abstractions. JCSMP exposes Solace-native capabilities and detailed control. Spring Cloud Stream provides a broker abstraction, functional Supplier/Function/Consumer programming, binding configuration, error channels, metrics, and multi-binder support.

Choose based on required features, portability, team skill, and operational model. Do not mix all three in one flow without a reason. Cloud Stream is not "annotation-free magic"; it maps function bindings and consumer groups to broker resources. The Solace binder commonly maps producer bindings to topics and consumer groups to queues subscribed to destination topics.

Keep domain logic independent of the client API. Put transport mapping in adapters so a future binder, JMS, or native-client change does not rewrite the use case.

**Key concepts:** Solace JMS, Spring JMS, JCSMP, Spring Cloud Stream Solace binder, functional bindings

> **Interview trap:** Abstraction can hide broker-specific behavior. Still understand queues, subscriptions, acknowledgements, and redelivery.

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

## Explain Solace topics, queues, subscriptions, and topic-to-queue mapping.

A Solace topic is a hierarchical routing address, commonly using slash-separated levels and wildcards. Publishers send to topics without knowing consumers. A queue is a durable endpoint that can spool Guaranteed messages and deliver them to one or more bound consumers. Topic subscriptions attached to a queue determine which published topic messages are attracted into that queue.

This topic-to-queue mapping combines publish-subscribe fan-out with competing consumers. Each business capability can own a durable queue subscribed to the same event topics, so each capability receives a copy. Multiple consumers on one non-exclusive queue share that queue's messages for scale. An exclusive queue allows one active consumer at a time according to endpoint configuration.

Use meaningful topic taxonomies such as domain/event/version or geography/domain/entity/action, but avoid encoding sensitive data. Queue names represent consumer ownership and lifecycle, not the event itself.

**Key concepts:** hierarchical topic, wildcard subscription, durable queue, exclusive/non-exclusive, topic-to-queue mapping

> **Interview trap:** Publishing a Guaranteed message to a topic does not guarantee a later subscriber can recover it unless a durable endpoint was already attracting and spooling it.

**In more depth:**

In Solace, publishers commonly publish to topics. A durable queue can have topic subscriptions and receives matching guaranteed messages for consumption. This separates routing by topic from durable storage and competing-consumer delivery through the queue.

For Spring JMS, I receive with @JmsListener and publish with JmsTemplate. With Spring Cloud Stream, I define functional Consumer or Function beans and can publish dynamically with StreamBridge. The exact acknowledgement mode depends on the client and container configuration, but the design principle remains: acknowledge after the required local work succeeds, and make the handler idempotent for redelivery.

I configure redelivery and a dead-message queue, monitor queue depth, oldest message age, redeliveries, rejected messages, and consumer connectivity, and preserve correlation and event IDs through the integration.

```java
@JmsListener(destination = "SAP.ACCOUNT.EVENTS.Q")
public void receive(AccountChanged event) {
    applicationService.handleIdempotently(event);
}

public void publish(AccountSyncRequested event) {
    jmsTemplate.convertAndSend("SALES.ACCOUNT.SYNC.TOPIC", event);
}

// Spring Cloud Stream functional style
@Bean
Consumer<Message<AccountChanged>> accountChangedConsumer(AccountService service) {
    return message -> service.handleIdempotently(message.getPayload());
}
```

**Likely follow-up questions:**

- What is the difference between a topic and a queue in Solace?
- How can multiple applications receive the same published topic event?
- When would you use JMS versus Spring Cloud Stream?

> **Senior signal:** Use your real Solace experience confidently and map it to generic messaging principles without pretending all brokers are identical.

## Which annotations and APIs receive and publish Solace messages in Spring?

With Spring JMS, use @JmsListener(destination = "...") on a Spring bean method to receive through a configured listener container, and use JmsTemplate.convertAndSend() or send() to publish. The destination may be resolved through JNDI or application configuration depending on the deployment.

With Spring Cloud Stream, the preferred modern model is a @Bean of type Consumer\<T\> to receive, Function\<I,O\> to transform and publish through an output binding, or Supplier\<T\> to produce. Use StreamBridge.send(bindingName, payload) for imperative publication to a binding or dynamic destination. There is no Solace-specific @SolaceListener in this standard path.

With JCSMP, create a session and flow receiver or direct-message receiver and register native callbacks; publishing uses the producer API. Select one model and state it clearly in an interview.

**Key concepts:** @JmsListener, JmsTemplate, @Bean Consumer, Function, StreamBridge, JCSMP producer/consumer

> **Interview trap:** @KafkaListener and KafkaTemplate are Kafka-specific and are not used for Solace merely because both are event brokers.

```java
// Spring JMS option
@JmsListener(destination = "Q.USER.SIGNUP")
public void receive(UserSignedUp event) {
    signupService.handle(event);
}

// Spring Cloud Stream option
@Bean
Consumer<Message<UserSignedUp>> userSignedUp(SignupService service) {
    return message -> service.handle(message.getPayload());
}
```

## Compare Solace Direct and Guaranteed messaging, including acknowledgements.

Direct messaging is optimized for low latency and high throughput without broker spooling for later delivery. It is appropriate when occasional loss during disconnection or congestion is acceptable and fresh data replaces old data, such as some telemetry or market-display updates.

Guaranteed messaging spools accepted messages to durable endpoints and uses acknowledgements. Producers receive acknowledgement that the broker accepted and spooled the message. Consumers provide an application acknowledgement after successful processing so the broker can remove it from the endpoint. If a client disconnects or a flow closes before acknowledgement, the message can be redelivered, so handlers must be idempotent.

Transport acknowledgements and application acknowledgements are different: transport flow control confirms API delivery mechanics, while application acknowledgement represents processing completion. Choose auto or client acknowledgement deliberately; auto acknowledgement can occur when the callback returns, so exceptions and transaction integration matter.

**Key concepts:** Direct messaging, Guaranteed messaging, spool, producer ACK, application ACK, redelivery

> **Interview trap:** Guaranteed delivery does not mean exactly-once business effects. Acknowledge-after-side-effect still has a duplicate failure window.

## How do durable and temporary endpoints, selectors, and wildcard subscriptions affect Solace design?

A durable queue survives client disconnects and is appropriate for production consumers that must catch up. An anonymous Spring Cloud Stream consumer group typically maps to a temporary queue and is suitable for non-durable, live-only subscriptions. Named consumer groups map to durable queues in the usual binder model.

Topic subscriptions can use Solace wildcard syntax to attract a family of events. Design subscriptions narrowly enough to enforce ownership and avoid accidental high-volume fan-in. JMS selectors filter using message properties after routing to the endpoint and can be useful, but heavy or complex filtering can increase operational complexity. Prefer topic taxonomy for primary routing and selectors for bounded secondary criteria.

Provisioning strategy matters. Auto-provisioning is convenient in development; controlled pre-provisioning is often preferred in production for quotas, permissions, dead-message settings, access type, and change management.

**Key concepts:** durable queue, temporary queue, consumer group, wildcard topic subscription, JMS selector

> **Interview trap:** A broad wildcard can silently subscribe a service to new event families introduced later.

## How do you handle retries, redelivery, and dead messages with Solace?

A failed Guaranteed message can be negatively acknowledged or left unacknowledged according to the API and container behavior, causing redelivery. Configure a bounded maximum redelivery count on the endpoint and a dead-message queue or binder error queue so a poison message does not block or churn forever. Preserve original destination, message ID, correlation data, delivery count, and exception classification for diagnosis.

With Spring Cloud Stream, distinguish framework retry attempts from broker redelivery and binder error-queue handling. Configure them as one intentional policy rather than stacking large retry counts at every layer. With JMS, listener-container transaction and acknowledgement mode determine whether an exception rolls back or causes redelivery.

Transient errors may deserve short in-process retries; malformed or unsupported payloads should go directly to quarantine. Alert on DMQ/error-queue depth and age, provide a secured replay process, and make the consumer idempotent.

**Key concepts:** negative acknowledgement, redelivery count, DMQ, binder error queue, JMS transaction/ack mode

> **Interview trap:** Replaying dead messages without fixing the cause or preserving idempotency can recreate the incident.

## How do request-reply, transactions, and ordering work in Solace applications?

Solace supports request-reply through JMS and native APIs by placing a reply destination and correlation identifier on a request. It is useful for messaging-native integrations but creates synchronous coupling, timeout handling, late replies, and temporary endpoint management. Use an asynchronous event or command flow when the caller does not truly need an immediate reply.

JMS transacted sessions can atomically group sends and receives within the messaging session, and Solace supports transacted producer options in relevant APIs and binder configurations. This does not automatically include a relational database transaction. Use outbox or reconciliation for database plus broker consistency.

Guaranteed messages are delivered in publish order through the relevant ordered path, but multiple publishers, non-exclusive consumers, parallel processing, retries, and selector/routing choices affect observed business order. Use an entity key or sequence and serialize where order is a requirement.

**Key concepts:** reply-to, correlation ID, transacted session, messaging transaction, sequence

> **Interview trap:** A JMS transaction and a JDBC transaction are separate unless a true coordinated transaction manager and supported resources are deliberately configured.

## How do you scale, secure, and monitor a Solace-based service?

Scale consumption with multiple flows on a non-exclusive queue, while ensuring the listener and downstream systems can handle parallelism. A single exclusive queue intentionally limits active consumption. Monitor queue depth and oldest-message age, ingress and egress rates, redelivery and discard counts, spool utilization, rejected messages, client connections, flow state, and publisher acknowledgements.

Secure connections with TLS and an appropriate authentication method such as basic credentials, client certificates, or OAuth where supported. Apply least-privilege client-profile, ACL, queue ownership, topic publish/subscribe, and consume permissions. Rotate credentials and protect the management plane separately from data-plane clients.

Design high availability according to the broker deployment and test disconnect/reconnect, failover, spool pressure, slow consumers, queue shutdown, and permission failure. Publisher acknowledgement must be observed; a successful API call is not enough if the broker rejects or discards the message.

**Key concepts:** non-exclusive queue scaling, TLS, authentication, ACL, spool metrics, redelivery, publisher confirmation

> **Interview trap:** Adding consumers cannot overcome an exclusive endpoint, one slow downstream dependency, or a single serialized business key.
