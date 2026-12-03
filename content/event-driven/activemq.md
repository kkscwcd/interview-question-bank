---
title: ActiveMQ (Classic & Artemis) with Spring JMS
order: 4
---

## What is ActiveMQ, and what is the difference between ActiveMQ Classic and Artemis?

Apache ActiveMQ is an open-source, JMS-compliant message broker. There are two brokers under the ActiveMQ name:

| | ActiveMQ Classic | ActiveMQ Artemis |
|---|---|---|
| Origin | The original ActiveMQ 5.x line (6.x adds Jakarta JMS) | Built from the HornetQ code base; the **next-generation** broker |
| Architecture | Thread-per-connection heritage; KahaDB / JDBC storage | Non-blocking I/O, append-only **journal**, built for high throughput |
| Addressing model | JMS queues and topics, plus **virtual topics** | **Addresses** with **anycast** (queue) or **multicast** (topic) routing, and queues under each address |
| Protocols | OpenWire, AMQP, STOMP, MQTT | Core, AMQP 1.0, OpenWire, STOMP, MQTT |
| Flow control | Producer flow control, memory/store limits | **Paging** to disk when an address is full |
| Typical use | Existing installations, Amazon MQ for ActiveMQ | New deployments, Red Hat AMQ Broker, embedded brokers in tests |

Both speak JMS, so the Spring code (`JmsTemplate`, `@JmsListener`) is the same. Only the connection factory, the starter and broker-side settings differ.

## What is the difference between JMS queues and topics, and between durable and shared subscriptions?

- **Queue** (point-to-point): each message goes to **one** consumer. Several consumers compete for messages.
- **Topic** (publish/subscribe): each message goes to **every active subscriber**. A plain (non-durable) subscriber misses messages published while it is offline.
- **Durable subscription**: the broker keeps topic messages for a named subscription while the subscriber is offline. In JMS 1.1 it is identified by **client ID + subscription name**, so only one connection can use it at a time.
- **Shared subscription** (JMS 2.0): several consumers share one subscription and the messages are **load-balanced** between them, like a queue fed by a topic. No client ID is needed. A subscription can be **shared and durable**, which is the usual choice for scaling a topic consumer across instances.

```java
@Bean
DefaultJmsListenerContainerFactory topicFactory(DefaultJmsListenerContainerFactoryConfigurer configurer,
                                                ConnectionFactory connectionFactory) {
    var factory = new DefaultJmsListenerContainerFactory();
    configurer.configure(factory, connectionFactory);
    factory.setPubSubDomain(true);            // destinations are topics
    factory.setSubscriptionDurable(true);     // keep messages while offline
    factory.setSubscriptionShared(true);      // JMS 2.0: all instances share the subscription
    return factory;
}

@JmsListener(destination = "orders.events", subscription = "billing", containerFactory = "topicFactory")
public void onOrderEvent(OrderCreated event) { }
```

## How do you set up ActiveMQ Artemis or Classic in Spring Boot?

For **Artemis**, add `org.springframework.boot:spring-boot-starter-artemis`. For **Classic**, add `org.springframework.boot:spring-boot-starter-activemq` (supported again since Boot 3.1). Boot auto-configures the `ConnectionFactory`, `JmsTemplate`, `JmsMessagingTemplate` and the default listener container factory.

```yaml
spring:
  artemis:
    mode: native                     # connect to an external broker (embedded = in-process)
    broker-url: tcp://artemis:61616
    user: order-service
    password: ${ARTEMIS_PASSWORD}
    pool:
      enabled: true                  # pooled-jms (org.messaginghub:pooled-jms) connection pool
      max-connections: 10
  jms:
    pub-sub-domain: false            # default destination type: queues
    template:
      receive-timeout: 5s
```

```yaml
spring:
  activemq:
    broker-url: failover:(tcp://amq1:61616,tcp://amq2:61616)   # Classic failover transport
    user: order-service
    password: ${AMQ_PASSWORD}
    packages:
      trusted: com.acme.events       # only needed for ObjectMessage; prefer JSON
    pool:
      enabled: true
      max-connections: 10
```

For tests, Artemis can run **embedded** (`spring.artemis.mode: embedded` with `org.apache.activemq:artemis-jakarta-server` on the classpath), or you can use a Testcontainers broker.

## How do you consume messages with @JmsListener? Do you need @EnableJms?

In Spring Boot, `@EnableJms` is **optional**: the auto-configuration enables `@JmsListener` processing. You only add it in a plain Spring application.

```java
@Component
@Slf4j
class OrderListener {

    @JmsListener(id = "order-listener", destination = "orders", concurrency = "3-10")
    public void onOrder(OrderCreated event,
                        @Header(JmsHeaders.MESSAGE_ID) String messageId,
                        @Header(JmsHeaders.REDELIVERED) boolean redelivered) {
        log.info("Order {} (message {}, redelivered {})", event.orderId(), messageId, redelivered);
        billing.createInvoice(event);
    }
}
```

- `concurrency = "3-10"` starts 3 consumers and scales up to 10 under load (`DefaultMessageListenerContainer`). A single number (`"5"`) means a fixed count. On a topic without a shared subscription, use `"1"`, otherwise each consumer gets a copy.
- Other attributes: `containerFactory`, `subscription` (durable/shared name), `selector`.
- The method can take the converted payload, `@Header`/`@Headers`, the raw `jakarta.jms.Message`, a `Session`, or a Spring `Message<T>`.
- If the method throws, the outcome depends on the session's acknowledge mode (next question).
- Start, stop or inspect listeners at runtime through `JmsListenerEndpointRegistry`.

## How do you customise the listener container factory, and how do JMS acknowledge modes behave in Spring?

Define your own `DefaultJmsListenerContainerFactory`, using Boot's configurer so `spring.jms.*` settings and the message converter still apply:

```java
@Bean
DefaultJmsListenerContainerFactory clientAckFactory(DefaultJmsListenerContainerFactoryConfigurer configurer,
                                                    ConnectionFactory connectionFactory) {
    var factory = new DefaultJmsListenerContainerFactory();
    configurer.configure(factory, connectionFactory);
    factory.setSessionTransacted(false);
    factory.setSessionAcknowledgeMode(Session.CLIENT_ACKNOWLEDGE);
    factory.setConcurrency("3-10");
    factory.setErrorHandler(ex -> log.error("JMS listener failed", ex));
    return factory;
}
```

How each mode behaves with Spring's `DefaultMessageListenerContainer`:

| Setting | Acknowledged | On listener exception |
|---|---|---|
| `AUTO_ACKNOWLEDGE` (JMS default) | **Before** the listener runs (on receive) | **Message lost**: no redelivery |
| `CLIENT_ACKNOWLEDGE` | After the listener returns successfully | Best-effort redelivery |
| `DUPS_OK_ACKNOWLEDGE` | Lazily, during processing | No redelivery; duplicates possible after a crash |
| `sessionTransacted = true` | Session commit after the listener returns | **Rollback and guaranteed redelivery** |

Prefer **transacted sessions** for at-least-once processing. Boot's auto-configured factory already uses transacted sessions when no JTA transaction manager is present, but a hand-built factory doesn't unless you set it. With `sessionTransacted = true` the acknowledge mode is ignored.

A transacted JMS session doesn't cover your database. A database commit followed by a failed JMS commit leads to a redelivery, so the listener must be idempotent (see Idempotency, Retries & Reliability).

## How do you send messages with JmsTemplate, convert JSON and use selectors?

```java
@Service
@RequiredArgsConstructor
class OrderPublisher {
    private final JmsTemplate jmsTemplate;

    void publish(OrderCreated event) {
        jmsTemplate.convertAndSend("orders", event, message -> {
            message.setStringProperty("region", event.region());        // usable in selectors
            message.setStringProperty("JMSXGroupID", event.orderId());  // message group (ordering)
            return message;
        });
    }

    void publishRaw(String json) {
        jmsTemplate.send("audit", session -> session.createTextMessage(json));
    }
}
```

- `send(destination, MessageCreator)` gives full control over the JMS message. `convertAndSend(destination, payload, postProcessor)` uses the message converter and lets you add properties.
- `JmsTemplate` sends to **queues** by default. Use `setPubSubDomain(true)` (or a second template) for topics.
- For JSON, register **the Jackson JSON message converter** as a bean; Boot applies it to `JmsTemplate` and the listener factory. In Boot 3 that is `MappingJackson2MessageConverter`. Boot 4 (Spring Framework 7, Jackson 3) adds a Jackson 3 based converter and deprecates the Jackson 2 one.

```java
@Bean
MessageConverter jacksonJmsMessageConverter() {
    var converter = new MappingJackson2MessageConverter();
    converter.setTargetType(MessageType.TEXT);                         // TextMessage with JSON
    converter.setTypeIdPropertyName("_type");                          // header naming the payload type
    converter.setTypeIdMappings(Map.of("orderCreated", OrderCreated.class)); // logical names, not class names
    return converter;
}
```

**Selectors** filter messages on headers and properties (SQL-92 syntax) on the broker:

```java
@JmsListener(destination = "orders", selector = "region = 'EU'")
public void onEuOrder(OrderCreated event) { }
```

Selectors on deep queues are expensive, and messages that match no consumer stay on the queue forever. Separate destinations are often the better choice.

## How do redelivery and dead letter queues work in ActiveMQ Classic and Artemis?

**ActiveMQ Classic** handles redelivery on the **client** by default through a `RedeliveryPolicy`: 6 redeliveries starting after 1 second. After that, the message goes to the shared **`ActiveMQ.DLQ`** queue.

```java
@Bean
ActiveMQConnectionFactoryCustomizer redeliveryPolicy() {
    return factory -> {
        RedeliveryPolicy policy = factory.getRedeliveryPolicy();
        policy.setMaximumRedeliveries(5);
        policy.setInitialRedeliveryDelay(1_000);
        policy.setUseExponentialBackOff(true);
        policy.setBackOffMultiplier(2);
        policy.setMaximumRedeliveryDelay(60_000);
    };
}
```

Use an **individual dead-letter strategy** in `activemq.xml` so each queue gets its own DLQ (`DLQ.orders`) instead of everything going to one queue. Non-persistent messages are not dead-lettered by default.

```xml
<policyEntry queue=">">
  <deadLetterStrategy>
    <individualDeadLetterStrategy queuePrefix="DLQ." useQueueForQueueMessages="true"/>
  </deadLetterStrategy>
</policyEntry>
```

**Artemis** handles redelivery on the **broker**, configured per address pattern with `address-settings` in `broker.xml`. The default is 10 delivery attempts, then the message goes to the `dead-letter-address`:

```xml
<address-settings>
  <address-setting match="orders.#">
    <dead-letter-address>DLQ</dead-letter-address>
    <auto-create-dead-letter-resources>true</auto-create-dead-letter-resources> <!-- DLQ.<queue> per queue -->
    <max-delivery-attempts>5</max-delivery-attempts>
    <redelivery-delay>1000</redelivery-delay>
    <redelivery-delay-multiplier>2.0</redelivery-delay-multiplier>
    <max-redelivery-delay>60000</max-redelivery-delay>
    <expiry-address>ExpiryQueue</expiry-address>
  </address-setting>
</address-settings>
```

In both brokers, the listener can read the `JMSRedelivered` header and the `JMSXDeliveryCount` property (from the raw `jakarta.jms.Message`). Use them for logging, or to park obviously bad messages straight away instead of burning through every attempt.

## How do you keep messages in order with ActiveMQ (message groups)?

A queue is FIFO, but with several consumers (`concurrency > 1`) messages are processed in parallel and out of order. **Message groups** fix this per key:

- The producer sets the `JMSXGroupID` property (e.g. the order ID).
- The broker delivers all messages of one group to the **same consumer** while it is alive, so they are processed in order. Different groups are spread across consumers.
- If that consumer closes, the group moves to another consumer.

Caveats: a few hot groups lead to uneven load; redelivery with a delay can still reorder messages; and in Classic, client-side redelivery blocks the session during the delay. For strict ordering of everything, use a single consumer (`concurrency = "1"`) or an exclusive consumer/queue.

## What are virtual topics in Classic and multicast addresses in Artemis?

Both solve the same problem: **every service gets each event (topic semantics), but each service can scale out with competing consumers and keep messages while offline (queue semantics)**.

**Classic virtual topics**: producers send to a topic named `VirtualTopic.Orders`. Each service consumes from a queue named `Consumer.<Service>.VirtualTopic.Orders` (e.g. `Consumer.Billing.VirtualTopic.Orders`). The broker copies each topic message into every such queue, and consumers on one queue share the work.

**Artemis** builds this into the address model. An address with **multicast** routing copies each message to every queue under it. Several consumers on the same queue then compete for messages, so each queue behaves like a load-balanced work queue:

```xml
<addresses>
  <address name="orders.events">
    <multicast>
      <queue name="billing"/>
      <queue name="shipping"/>
    </multicast>
  </address>
</addresses>
```

Consumers attach to a specific queue with its **fully qualified queue name**, `orders.events::billing`. A JMS shared durable subscription on the topic `orders.events` gives the same result: Artemis creates a multicast queue for the subscription. An address with **anycast** routing is a plain point-to-point queue.

## How do you implement request-reply with JMS?

The requester sends a message with a `JMSReplyTo` destination (often a temporary queue) and waits for the answer. The replier sends its result to that destination, copying the correlation ID.

```java
// Replier: a non-void return value is sent to JMSReplyTo,
// or to @SendTo when the request has no JMSReplyTo
@JmsListener(destination = "price.requests")
@SendTo("price.replies")
public PriceQuote quote(PriceRequest request) {
    return pricing.quote(request);
}

// Requester: creates a temporary reply queue, sets JMSReplyTo and waits (spring.jms.template.receive-timeout)
PriceQuote quote = jmsMessagingTemplate.convertSendAndReceive("price.requests", request, PriceQuote.class);
```

`convertSendAndReceive` returns `null` on timeout, so handle that case. For high volume, use a fixed reply queue and match replies by `JMSCorrelationID` instead of creating a temporary queue per request. If you need request-reply a lot, consider whether a synchronous API is simpler.

## What is prefetch (consumer window) and why does it matter?

The broker pushes messages to a consumer **ahead of time** so it never waits for the network:

- **Classic**: `prefetchPolicy`, 1000 messages per queue consumer by default. Set it on the broker URL: `tcp://amq:61616?jms.prefetchPolicy.queuePrefetch=10`.
- **Artemis**: `consumerWindowSize` in bytes, 1 MiB by default. Use `tcp://artemis:61616?consumerWindowSize=0` to disable buffering for slow consumers.

A large prefetch gives high throughput for fast, small messages. But with slow consumers, one consumer can **hoard** hundreds of messages while other consumers sit idle, and those messages look "stuck" (in flight but not processed). Use a small prefetch (1–10) for slow or uneven work, and a large one for fast streams. Also avoid caching idle consumers in a `CachingConnectionFactory`, because a cached consumer can hold prefetched messages that nobody processes.

## When would you choose ActiveMQ over Kafka or RabbitMQ?

Choose **ActiveMQ (preferably Artemis)** when:

- the application is built on **JMS / Jakarta Messaging** (application servers, legacy integration, Apache Camel routes), or you need JMS features such as XA transactions, selectors and durable subscriptions;
- you want a broker that can be **embedded** in a Java application or test;
- you need several protocols (AMQP, MQTT, STOMP, OpenWire) on one broker;
- you run on **Amazon MQ** and want a managed JMS broker.

Choose **RabbitMQ** for flexible routing (exchanges), a large non-Java ecosystem and quorum queues. Choose **Kafka** for high-volume event streaming, long retention, replay and per-partition ordering at scale.

ActiveMQ, like RabbitMQ, deletes a message once it is acknowledged, so it isn't a replayable event log. It also scales by adding consumers on a queue rather than by partitioning, so very high throughput needs careful broker clustering.
