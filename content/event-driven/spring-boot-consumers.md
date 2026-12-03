---
title: Consuming in Spring Boot: Comparison
order: 7
---

## How does consuming messages compare across Kafka, RabbitMQ, ActiveMQ, AWS SQS and Solace in Spring Boot?

| | Kafka | RabbitMQ | ActiveMQ (Artemis/Classic) | AWS SQS | Solace |
|---|---|---|---|---|---|
| Dependency | `spring-kafka` (Boot 4: `spring-boot-starter-kafka`) | `spring-boot-starter-amqp` | `spring-boot-starter-artemis` / `spring-boot-starter-activemq` | `io.awspring.cloud:spring-cloud-aws-starter-sqs` | `com.solace.spring.boot:solace-jms-spring-boot-starter` |
| Listener annotation | `@KafkaListener` | `@RabbitListener` | `@JmsListener` | `@SqsListener` | `@JmsListener` |
| Sender | `KafkaTemplate` | `RabbitTemplate` | `JmsTemplate` | `SqsTemplate` | `JmsTemplate` |
| Ack / commit model | Commit **offsets** per partition (`AckMode`, `Acknowledgment`) | Per-message ack: `AUTO`, `MANUAL` (`basicAck`/`basicNack`), `NONE` | JMS session: transacted, `CLIENT_ACKNOWLEDGE`, `AUTO_ACKNOWLEDGE`… | **Delete** the message (`ON_SUCCESS`, `ALWAYS`, `MANUAL` with `Acknowledgement`); otherwise it reappears after the visibility timeout | Guaranteed-message ack (JMS session ack or transaction) |
| Ordering unit | **Partition** (record key) | **Queue** with one (or single active) consumer | Queue with one consumer, or **message group** (`JMSXGroupID`) | **FIFO queue message group ID**; Standard queues have no ordering | **Exclusive queue**, or partition key on a **partitioned queue** |
| Retry / DLQ | `DefaultErrorHandler` + `DeadLetterPublishingRecoverer` (`.DLT`), `@RetryableTopic` | Listener retry, then reject to a **dead-letter exchange**; quorum `x-delivery-limit` | Broker redelivery policy, then `ActiveMQ.DLQ` (Classic) or `dead-letter-address` (Artemis) | Redelivered after visibility timeout; **redrive policy** (`maxReceiveCount`) moves it to a DLQ | Queue max redelivery count, then **DMQ** |
| Scaling unit | Consumers in a group, **at most one per partition** | Consumers per queue (`concurrency`, `prefetch`) | Consumers per queue (`concurrency = "3-10"`) | Instances × `maxConcurrentMessages`; FIFO limited by the number of message groups | Consumers on a non-exclusive queue, or up to the partition count of a partitioned queue |

Common to all of them: delivery is **at-least-once** in practice, so consumers must be idempotent, and each has a "stuck or poison message" escape route (DLT, DLQ, DMQ) that you must monitor.

## What is a minimal Kafka consumer in Spring Boot with manual commits?

```xml
<dependency>
    <groupId>org.springframework.kafka</groupId>
    <artifactId>spring-kafka</artifactId>   <!-- Boot 4: org.springframework.boot:spring-boot-starter-kafka -->
</dependency>
```

```yaml
spring:
  kafka:
    bootstrap-servers: localhost:9092
    consumer:
      group-id: billing-service
      auto-offset-reset: earliest
      key-deserializer: org.apache.kafka.common.serialization.StringDeserializer
      value-deserializer: org.springframework.kafka.support.serializer.ErrorHandlingDeserializer
      properties:
        spring.deserializer.value.delegate.class: org.springframework.kafka.support.serializer.JsonDeserializer
        spring.json.trusted.packages: com.acme.events
    listener:
      ack-mode: manual_immediate
      concurrency: 3                     # threads per instance; useful up to the partition count
```

```java
@Component
@RequiredArgsConstructor
class OrderListener {
    private final BillingService billing;

    @KafkaListener(topics = "orders", groupId = "billing-service")
    public void onOrder(ConsumerRecord<String, OrderCreated> record, Acknowledgment ack) {
        billing.createInvoice(record.value());   // throw to let the error handler retry / DLT
        ack.acknowledge();                       // commit the offset only after success
    }
}
```

Spring Kafka 4 (Boot 4) deprecates the Jackson 2 based `JsonDeserializer` in favour of a Jackson 3 based one; the pattern of wrapping it in `ErrorHandlingDeserializer` stays the same.

## What is a minimal RabbitMQ consumer in Spring Boot with manual acks?

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-amqp</artifactId>
</dependency>
```

```yaml
spring:
  rabbitmq:
    host: localhost
    username: billing
    password: ${RABBIT_PASSWORD}
    listener:
      simple:
        acknowledge-mode: manual
        prefetch: 20
        concurrency: 3
        max-concurrency: 10
```

```java
@Component
@RequiredArgsConstructor
class OrderListener {
    private final BillingService billing;

    @RabbitListener(queues = "billing.order-created")
    public void onOrder(OrderCreated event, Channel channel,
                        @Header(AmqpHeaders.DELIVERY_TAG) long tag) throws IOException {
        try {
            billing.createInvoice(event);
            channel.basicAck(tag, false);
        } catch (Exception ex) {
            channel.basicNack(tag, false, false);   // no requeue: goes to the queue's DLX
        }
    }
}
```

Register a `Jackson2JsonMessageConverter` (or the Jackson 3 based converter on Boot 4) bean to receive JSON as objects. Configure the dead-letter exchange on the queue; without one, a nack without requeue discards the message.

## What is a minimal ActiveMQ Artemis consumer in Spring Boot?

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-artemis</artifactId>   <!-- Classic: spring-boot-starter-activemq -->
</dependency>
```

```yaml
spring:
  artemis:
    mode: native
    broker-url: tcp://localhost:61616
    user: billing
    password: ${ARTEMIS_PASSWORD}
```

```java
@Component
@RequiredArgsConstructor
class OrderListener {
    private final BillingService billing;

    // Boot's default factory uses a transacted session:
    // return normally = commit (ack); throw = rollback and redelivery, then DLQ
    @JmsListener(destination = "orders", concurrency = "3-10")
    public void onOrder(OrderCreated event, @Header(JmsHeaders.MESSAGE_ID) String messageId) {
        billing.createInvoice(event);
    }
}
```

Plain JMS has no per-message "ack now" call in a Spring listener: success or an exception decides the outcome. Register the Jackson JSON message converter as a bean to receive objects instead of `TextMessage`.

## What is a minimal AWS SQS consumer in Spring Boot with manual acknowledgement?

```xml
<dependency>
    <groupId>io.awspring.cloud</groupId>
    <artifactId>spring-cloud-aws-starter-sqs</artifactId>   <!-- version from spring-cloud-aws-dependencies BOM -->
</dependency>
```

```yaml
spring:
  cloud:
    aws:
      region:
        static: eu-west-1        # credentials come from the default AWS provider chain
      sqs:
        listener:
          max-messages-per-poll: 10
```

```java
@Component
@RequiredArgsConstructor
class SignupListener {
    private final SalesService sales;

    @SqsListener(value = "signup-events", acknowledgementMode = "MANUAL",
                 maxConcurrentMessages = "10", pollTimeoutSeconds = "20")
    public void onSignup(SignupEvent event, Acknowledgement ack) {
        sales.createLead(event);
        ack.acknowledge();       // deletes the message; if never called it reappears
    }                            // after the visibility timeout and counts toward maxReceiveCount
}
```

The default mode, `ON_SUCCESS`, deletes the message when the method returns normally, which is enough for most listeners.

## What is a minimal Solace consumer in Spring Boot using JMS?

```xml
<dependency>
    <groupId>com.solace.spring.boot</groupId>
    <artifactId>solace-jms-spring-boot-starter</artifactId>   <!-- version from solace-spring-boot-bom -->
</dependency>
```

```yaml
solace:
  jms:
    host: tcps://broker.messaging.solace.cloud:55443
    msgVpn: acme-prod
    clientUsername: billing-service
    clientPassword: ${SOLACE_PASSWORD}
```

```java
@Component
@RequiredArgsConstructor
class OrderListener {
    private final BillingService billing;

    // q.billing.orders is a durable queue subscribed to acme/orders/created/>
    @JmsListener(destination = "q.billing.orders", concurrency = "3")
    public void onOrder(OrderCreated event,
                        @Header(name = "JMSXGroupID", required = false) String partitionKey) {
        billing.createInvoice(event);    // return = ack; exception = redelivery, then DMQ
    }
}
```

Consumers read from **queues**, while publishers send to **topics**. Use several consumers only on a non-exclusive or partitioned queue; on an exclusive queue only one consumer is active.

## How do you write a broker-agnostic consumer with Spring Cloud Stream?

Declare a `Consumer<Message<T>>` bean and bind it in configuration. The binder dependency decides the broker: `spring-cloud-stream-binder-kafka`, `spring-cloud-stream-binder-rabbit`, or the Solace binder `spring-cloud-starter-stream-solace`.

```java
@Configuration
class BillingFunctions {

    @Bean
    Consumer<Message<OrderCreated>> billOrder(BillingService billing) {
        return message -> {
            log.debug("Headers: {}", message.getHeaders());   // broker metadata, trace headers
            billing.createInvoice(message.getPayload());       // throw to trigger retry / DLQ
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
          destination: orders            # Kafka topic, Rabbit exchange or Solace topic
          group: billing                 # durable, load-balanced consumer group / queue
          consumer:
            concurrency: 3
            max-attempts: 3              # in-memory retries before the binder gives up
            back-off-initial-interval: 1000
      kafka:
        bindings:
          billOrder-in-0:
            consumer:
              enable-dlq: true           # Kafka binder: failed records to a DLQ topic
      # rabbit:
      #   bindings:
      #     billOrder-in-0:
      #       consumer:
      #         auto-bind-dlq: true      # Rabbit binder equivalent
```

Pros: the same business code on any broker, and retries/DLQ by configuration. Cons: broker-specific features (Kafka seek, Rabbit manual nack, Solace partitioned queues) need binder-specific settings or headers, and debugging goes through one more abstraction layer. A good fit for simple event handlers; use the native listener when you need full control.
