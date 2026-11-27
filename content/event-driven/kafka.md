---
title: Apache Kafka with Spring
order: 2
---

## Explain Kafka's core concepts: topic, partition, offset, broker, consumer group.

- **Broker**: a Kafka server. A **cluster** has several brokers.
- **Topic**: a named stream of records, e.g. `orders`.
- **Partition**: a topic is split into partitions. Each partition is an ordered, append-only log stored on a broker and **replicated** to others (replication factor, usually 3). Partitions are the unit of parallelism.
- **Offset**: the position of a record within a partition (0, 1, 2…). Consumers commit offsets to remember where they stopped.
- **Record**: key, value, headers and timestamp. The **key** decides the partition.
- **Producer**: writes records. **Consumer**: reads records.
- **Consumer group**: consumers sharing a `group.id`. Each partition is assigned to **exactly one** consumer in the group, so the group shares the work. Different groups each get all records.
- **Leader / ISR**: each partition has a leader replica handling reads and writes, and in-sync replicas ready to take over.

Records stay in Kafka for the retention period (e.g. 7 days) whether or not they were read, so consumers can rewind and replay.

## How do you configure a Kafka producer and consumer in Spring Boot?

Add `spring-kafka`. Spring Boot auto-configures `KafkaTemplate`, the consumer factory and the listener container factory from properties:

```yaml
spring:
  kafka:
    bootstrap-servers: localhost:9092
    producer:
      key-serializer: org.apache.kafka.common.serialization.StringSerializer
      value-serializer: org.springframework.kafka.support.serializer.JsonSerializer
      acks: all
      properties:
        enable.idempotence: true
        linger.ms: 5
    consumer:
      group-id: billing-service
      auto-offset-reset: earliest          # where to start when the group has no committed offset
      enable-auto-commit: false            # let Spring commit after processing
      key-deserializer: org.apache.kafka.common.serialization.StringDeserializer
      value-deserializer: org.springframework.kafka.support.serializer.ErrorHandlingDeserializer
      properties:
        spring.deserializer.value.delegate.class: org.springframework.kafka.support.serializer.JsonDeserializer
        spring.json.trusted.packages: "com.acme.events"
        max.poll.records: 100
    listener:
      ack-mode: record                     # commit after each record is processed
      concurrency: 3                       # 3 consumer threads
```

Producer:

```java
@Service
@RequiredArgsConstructor
class OrderEventPublisher {
    private final KafkaTemplate<String, OrderPlaced> kafkaTemplate;

    void publish(OrderPlaced event) {
        kafkaTemplate.send("orders", event.orderId(), event)      // key = orderId keeps one order's events in order
            .whenComplete((result, ex) -> {
                if (ex != null) log.error("Publish failed for {}", event.orderId(), ex);
                else log.debug("Sent to partition {} offset {}",
                        result.getRecordMetadata().partition(), result.getRecordMetadata().offset());
            });
    }
}
```

In Spring Kafka 3.x, `send()` returns a `CompletableFuture<SendResult<K, V>>` (earlier versions returned a `ListenableFuture`).

## Write a @KafkaListener and explain its main attributes.

```java
@Component
@Slf4j
class OrderListener {

    @KafkaListener(
        id = "order-listener",                 // container id: used to pause/resume or look it up
        topics = "orders",
        groupId = "billing-service",           // overrides spring.kafka.consumer.group-id
        concurrency = "3",                     // consumer threads for this listener
        containerFactory = "kafkaListenerContainerFactory")
    public void onOrder(@Payload OrderPlaced event,
                        @Header(KafkaHeaders.RECEIVED_KEY) String key,
                        @Header(KafkaHeaders.RECEIVED_PARTITION) int partition,
                        @Header(KafkaHeaders.OFFSET) long offset) {
        log.info("Order {} from partition {} offset {}", key, partition, offset);
        billing.createInvoice(event);
    }
}
```

Other useful attributes: `topicPattern = "orders\\..*"` (regex subscription), `topicPartitions` (manual assignment), `properties = {"max.poll.records=50"}`, `autoStartup = "false"`, `batch = "true"`, `errorHandler`, and `clientIdPrefix`. You can also receive the whole `ConsumerRecord<String, OrderPlaced>`, plus `Acknowledgment` for manual commits or `Consumer<?, ?>` for low-level access.

## How does Kafka assign partitions to consumers, and how many consumers can you run?

Within a consumer group, each partition goes to **one** consumer, and one consumer can own several partitions. So the useful parallelism equals the **number of partitions**:

- Topic with 6 partitions and 3 consumers (or `concurrency = 3`): each consumer gets 2 partitions.
- 6 partitions and 6 consumers: 1 partition each.
- 6 partitions and 8 consumers: 2 consumers sit **idle**.

`concurrency` in Spring is per application instance. With 2 instances and `concurrency = 3` you have 6 consumers. When consumers join or leave, the group **rebalances**. Use the `CooperativeStickyAssignor` (`partition.assignment.strategy`) so rebalances move only the partitions that need to move instead of stopping everything.

## How do you consume from specific partitions or start at a specific offset?

Use `topicPartitions` for **manual assignment**. The consumer then isn't part of group rebalancing for those partitions:

```java
@KafkaListener(id = "audit-replay", groupId = "audit",
    topicPartitions = {
        @TopicPartition(topic = "orders", partitions = {"0", "1"}),
        @TopicPartition(topic = "payments",
            partitionOffsets = @PartitionOffset(partition = "0", initialOffset = "100"))
    })
public void replay(ConsumerRecord<String, String> record) { }
```

To rewind dynamically (e.g. reprocess from a timestamp), extend `AbstractConsumerSeekAware` and call `seekToBeginning`, `seekToTimestamp` or `seek(topic, partition, offset)` in `onPartitionsAssigned`. For operational resets, use the CLI: `kafka-consumer-groups.sh --reset-offsets --to-datetime ... --execute` while the group is stopped.

## How do you guarantee ordering in Kafka?

Kafka only guarantees order **within a partition**. To keep related events in order:

1. Use a meaningful **key** (e.g. `orderId`, `accountId`). The default partitioner hashes the key (murmur2), so the same key always lands on the same partition.
2. On the producer, keep `enable.idempotence=true` (the default since Kafka 3.0). Retries then can't reorder or duplicate records, even with up to 5 in-flight requests.
3. On the consumer, process a partition's records **sequentially**. Don't hand them to a thread pool unless you keep per-key ordering yourself.
4. Don't change the number of partitions on a keyed topic casually: adding partitions changes which partition a key maps to.

Records with different keys in different partitions have no ordering relative to each other.

## What acknowledgment (commit) modes are available in Spring Kafka?

With `enable.auto.commit=false` (Spring's default), the listener container commits offsets according to `AckMode`:

| AckMode | Commits |
|---|---|
| `BATCH` (default) | After all records from one `poll()` are processed |
| `RECORD` | After each record is processed |
| `TIME` / `COUNT` / `COUNT_TIME` | After a time period and/or number of records |
| `MANUAL` | When you call `Acknowledgment.acknowledge()`; committed with the next batch |
| `MANUAL_IMMEDIATE` | Immediately when you call `acknowledge()` |

```java
@Bean
ConcurrentKafkaListenerContainerFactory<String, OrderPlaced> manualAckFactory(ConsumerFactory<String, OrderPlaced> cf) {
    var factory = new ConcurrentKafkaListenerContainerFactory<String, OrderPlaced>();
    factory.setConsumerFactory(cf);
    factory.getContainerProperties().setAckMode(ContainerProperties.AckMode.MANUAL_IMMEDIATE);
    return factory;
}

@KafkaListener(topics = "orders", containerFactory = "manualAckFactory")
public void onOrder(OrderPlaced event, Acknowledgment ack) {
    process(event);
    ack.acknowledge();             // commit only after successful processing
}
```

Committing after processing gives **at-least-once** delivery, so make the processing idempotent.

## How do you handle errors and retries in a Kafka consumer?

Spring Kafka's **`DefaultErrorHandler`** retries a failed record in place (re-seeking it) with a back-off, then calls a recoverer, typically **`DeadLetterPublishingRecoverer`**, which sends the record to `<topic>.DLT`:

```java
@Bean
DefaultErrorHandler errorHandler(KafkaTemplate<Object, Object> template) {
    var recoverer = new DeadLetterPublishingRecoverer(template);       // -> orders.DLT, same partition
    var backOff = new ExponentialBackOffWithMaxRetries(3);
    backOff.setInitialInterval(1_000);
    backOff.setMultiplier(2.0);
    var handler = new DefaultErrorHandler(recoverer, backOff);
    handler.addNotRetryableExceptions(ValidationException.class, DeserializationException.class);
    return handler;
}
```

Spring Boot automatically sets a single `CommonErrorHandler` bean on the auto-configured container factory. Don't retry errors that will never succeed (bad data, validation); send them straight to the DLT.

Note that blocking retries hold up the whole partition while they wait. For long retry delays, use non-blocking retry topics (next question).

## What are non-blocking retries (@RetryableTopic)?

Instead of retrying in place, the failed record is forwarded to retry topics with increasing delays, so the main topic keeps flowing:

```java
@RetryableTopic(
    attempts = "4",                                       // 1 try + 3 retries
    backoff = @Backoff(delay = 2_000, multiplier = 3.0),  // 2 s, 6 s, 18 s
    exclude = { ValidationException.class },
    dltStrategy = DltStrategy.FAIL_ON_ERROR)
@KafkaListener(topics = "payments", groupId = "payment-service")
public void onPayment(PaymentRequested event) {
    gateway.charge(event);
}

@DltHandler
public void onDeadLetter(PaymentRequested event, @Header(KafkaHeaders.DLT_EXCEPTION_MESSAGE) String error) {
    alerting.notify("Payment " + event.id() + " failed permanently: " + error);
}
```

Spring creates topics such as `payments-retry-0`, `payments-retry-1` and `payments-dlt`. The trade-off: a retried record can be processed **after** newer records with the same key, so **ordering is lost** for retried messages. Use blocking retries when strict per-key order matters.

## How do you handle "poison pill" messages that can't be deserialized?

Without protection, a record that can't be deserialized fails on every `poll()`, and the consumer is stuck forever. Wrap the real deserializer in **`ErrorHandlingDeserializer`** (shown in the configuration above). The failure is then passed to the error handler as a `DeserializationException`, which is not retryable by default, and the `DeadLetterPublishingRecoverer` sends the raw bytes to the DLT so the consumer moves on.

## How do you consume records in batches?

```java
@KafkaListener(topics = "clicks", groupId = "analytics", batch = "true",
               properties = "max.poll.records=500")
public void onClicks(List<ConsumerRecord<String, ClickEvent>> records) {
    clickRepository.saveAll(records.stream().map(ConsumerRecord::value).toList());
}
```

Batch listeners suit bulk inserts. For error handling, throw a **`BatchListenerFailedException(message, index)`** so Spring commits the records before the failed one and retries from there, instead of reprocessing the whole batch.

## What are the important consumer settings related to rebalancing and timeouts?

- `max.poll.records`: records returned per poll. Lower it if processing is slow.
- `max.poll.interval.ms` (default 5 min): maximum time between polls. If processing a batch takes longer, the consumer is kicked out of the group and its partitions are rebalanced, which causes duplicates. Process faster, reduce `max.poll.records` or increase this value.
- `session.timeout.ms` / `heartbeat.interval.ms`: how quickly a dead consumer is detected.
- `group.instance.id`: **static membership**. A restarting instance gets its partitions back without a full rebalance.
- `auto.offset.reset`: `earliest` or `latest` when the group has no committed offset.

Implement `ConsumerAwareRebalanceListener` if you need to flush or commit state when partitions are revoked.

## How do you make a Kafka producer reliable and idempotent?

- `acks=all`: the leader waits for all in-sync replicas before acknowledging.
- `enable.idempotence=true` (default in Kafka 3.0+): the broker de-duplicates retries using a producer ID and sequence numbers, so a retry never writes a duplicate or reorders records.
- On the topic/broker side: `replication.factor=3` and `min.insync.replicas=2`, so a write survives one broker failure.
- Keep `retries` at its high default and bound total time with `delivery.timeout.ms`.
- Handle the send result (callback or `CompletableFuture`). Fire-and-forget hides failures.

The idempotent producer prevents duplicates caused by **producer retries only**. If your application calls `send()` twice for the same business event, consumers still need their own idempotency.

## How do Kafka transactions and exactly-once semantics work in Spring?

Set `spring.kafka.producer.transaction-id-prefix=order-tx-`. Spring then creates transactional producers, and you can send atomically:

```java
@Transactional("kafkaTransactionManager")      // or kafkaTemplate.executeInTransaction(...)
public void publishAll(List<OrderPlaced> events) {
    events.forEach(e -> kafkaTemplate.send("orders", e.orderId(), e));   // all or nothing
}
```

For a **consume → process → produce** flow, the listener container runs each record in a Kafka transaction and sends the consumer offsets in the same transaction, so the output records and the offset commit succeed or fail together. Consumers must use `isolation.level=read_committed` to skip records from aborted transactions.

This is exactly-once **inside Kafka**. A database write in the same flow is a separate transaction; use the outbox pattern or idempotent writes to cover it.

## How do you pause, resume or stop a Kafka listener at runtime?

Look up the container by its `id` in the `KafkaListenerEndpointRegistry`:

```java
@Service
@RequiredArgsConstructor
class ListenerControl {
    private final KafkaListenerEndpointRegistry registry;

    void pauseOrders()  { registry.getListenerContainer("order-listener").pause(); }
    void resumeOrders() { registry.getListenerContainer("order-listener").resume(); }
}
```

`pause()` keeps the consumer in the group (no rebalance) but stops fetching records. This is useful when a downstream system is down. `stop()` leaves the group. Use `autoStartup = "false"` to start a listener only when you choose.

## What annotations, classes and methods are used most with Spring Kafka?

| Item | Purpose |
|---|---|
| `@KafkaListener` | Declares a consumer method (topics, groupId, concurrency, containerFactory, batch) |
| `@TopicPartition`, `@PartitionOffset` | Manual partition assignment and starting offsets |
| `@Payload`, `@Header`, `KafkaHeaders.*` | Bind the value and metadata (`RECEIVED_KEY`, `RECEIVED_PARTITION`, `OFFSET`, `RECEIVED_TOPIC`) |
| `@RetryableTopic`, `@DltHandler` | Non-blocking retries and dead-letter handling |
| `@SendTo("replies")` | Forward the listener's return value to another topic |
| `@EnableKafka` | Enables listener processing (auto-configured in Spring Boot) |
| `KafkaTemplate.send(topic, key, value)` | Produce records; `executeInTransaction` for transactions |
| `ConcurrentKafkaListenerContainerFactory` | Builds listener containers: concurrency, ack mode, error handler, batch |
| `Acknowledgment.acknowledge()` / `nack(Duration)` | Manual commit / re-deliver after a delay |
| `DefaultErrorHandler`, `DeadLetterPublishingRecoverer` | Blocking retries and DLT publishing |
| `ErrorHandlingDeserializer`, `JsonSerializer`/`JsonDeserializer` | Safe deserialization and JSON support |
| `KafkaListenerEndpointRegistry` | Pause, resume, start and stop listeners |
| `NewTopic` / `TopicBuilder` bean | Create topics at startup (partitions, replicas) |
| `KafkaAdmin` | Topic administration |

```java
@Bean
NewTopic ordersTopic() {
    return TopicBuilder.name("orders").partitions(6).replicas(3)
            .config(TopicConfig.RETENTION_MS_CONFIG, String.valueOf(Duration.ofDays(7).toMillis()))
            .build();
}
```

## What is consumer lag and how do you monitor it?

Lag is the difference between the latest offset in a partition and the consumer group's committed offset: how many records are waiting. Rising lag means consumers can't keep up (too slow, too few partitions/consumers, or stuck on errors).

Monitor it with `kafka-consumer-groups.sh --describe --group billing-service`, Burrow, Kafka UI tools, or Micrometer metrics (`kafka.consumer.fetch.manager.records.lag.max`) in Prometheus/Grafana, and alert on sustained growth. Fixes: optimize processing, add partitions and consumers, use batch processing, or scale out instances (up to the partition count).

## What is a compacted topic and when would you use it?

With `cleanup.policy=compact`, Kafka keeps at least the **latest record for each key** instead of deleting by age. Sending a record with a null value (a **tombstone**) eventually removes the key. Compacted topics act like a durable key-value changelog: current customer profiles, product prices, or configuration. New consumers can rebuild the latest state by reading the topic from the beginning. Kafka Streams state stores use them internally.

## What is Kafka Streams and how does it differ from a plain consumer?

Kafka Streams is a Java library for stateful stream processing on top of Kafka: filtering, mapping, joins, windowed aggregations ("orders per minute") and tables (`KTable`), with local state stores backed by compacted changelog topics and exactly-once processing. A plain `@KafkaListener` processes one record at a time with no built-in state or windowing. Spring Boot supports Streams with `@EnableKafkaStreams` and a `StreamsBuilder` bean, or the Spring Cloud Stream Kafka Streams binder.
