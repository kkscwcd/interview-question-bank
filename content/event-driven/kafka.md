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

**In more depth:**

A producer can specify a partition directly, provide a key for the partitioner, or send an unkeyed record. The common design is to key by the business aggregate that needs ordering, such as orderId or userId, so records for that key map to one partition. Unkeyed records can be distributed for throughput but should not be assumed to preserve entity order.

Kafka preserves append order within a partition. It does not provide global topic ordering across partitions. The consumer can still break order by handing records from one partition to an unordered executor, by using asynchronous callbacks, or by routing failed records to retry topics that later rejoin the stream.

Choose keys carefully to avoid hot partitions. A key with very low cardinality can concentrate traffic. Adding partitions increases capacity but may change future key-to-partition mapping under the default hash strategy, so consumers should rely on aggregate sequence or version when strict continuity matters.

**Key concepts:** record key, partitioner, per-partition ordering, hot partition, aggregate sequence

> **Interview trap:** The same key is ordered only when the producer uses a stable serialization and partitioning strategy for the topic.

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

**In more depth:**

An offset represents the next position a consumer group should read. Committing before processing risks loss; committing after processing gives at-least-once behavior because a crash after the side effect but before commit causes redelivery. Spring listener containers manage commits according to an AckMode, such as record-oriented, batch-oriented, time/count variants in supported versions, or manual modes.

RECORD commits after each successfully handled record for record listeners. BATCH commits offsets after all records returned by a poll are processed and is a common default. MANUAL lets the listener acknowledge and the container applies the commit semantics; MANUAL_IMMEDIATE can commit immediately when called on the consumer thread. Exact behavior should be verified for the Spring Kafka version and transaction configuration.

Manual acknowledgement is not automatically more reliable. It adds control and complexity. Prefer container-managed offsets with idempotent handlers unless a clear use case requires selective acknowledgement.

**Key concepts:** consumer offset, ContainerProperties.AckMode, Acknowledgment, at-least-once

> **Interview trap:** Kafka's legacy enable.auto.commit should not be confused with Spring container-managed commits.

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

**In more depth:**

@RetryableTopic configures a retry-topic topology around a @KafkaListener. On failure, the record is forwarded to one or more retry topics associated with delay intervals; retry consumers pause the relevant partition until the due time, and exhausted records can go to a DLT. The original consumer can continue with later records instead of sleeping through a long backoff.

This improves throughput isolation for slow retries but adds topics, consumers, storage, observability, and operational complexity. Moving a failed record to a retry topic breaks the original topic's ordering relative to later records. Non-blocking retries are not supported with batch listeners and cannot be combined with container transactions in the standard Spring Kafka model.

Use it when delayed retries are acceptable and per-key order is not strict, or design a key-isolated retry flow. For brief transient failures, a small blocking retry in DefaultErrorHandler may be simpler.

**Key concepts:** @RetryableTopic, retry topics, DLT, delayed retry, ordering trade-off

> **Interview trap:** Do not add blocking client retries plus listener retries plus retry topics without calculating the total attempts and elapsed time.

## How do you handle "poison pill" messages that can't be deserialized?

Without protection, a record that can't be deserialized fails on every `poll()`, and the consumer is stuck forever. Wrap the real deserializer in **`ErrorHandlingDeserializer`** (shown in the configuration above). The failure is then passed to the error handler as a `DeserializationException`, which is not retryable by default, and the `DeadLetterPublishingRecoverer` sends the raw bytes to the DLT so the consumer moves on.

**In more depth:**

A deserialization error occurs before a normal typed listener can process the value, so repeatedly seeking to the same offset can block the partition. Configure ErrorHandlingDeserializer around the real key and value deserializers. It catches the failure, makes exception information available in headers, and allows container error handling or recovery logic to route the original record.

Classify deserialization and conversion errors as non-retryable unless an external schema dependency can genuinely recover. Publish the raw bytes, topic, partition, offset, key if available, exception category, and relevant headers to a secured quarantine or DLT. Be careful not to leak sensitive payload data into logs.

Fix the producer or schema, then replay through a controlled tool after validating the payload. Skipping the offset without preserving the record may restore flow but loses business data.

**Key concepts:** ErrorHandlingDeserializer, DeserializationException, DLT/quarantine, raw record metadata

> **Interview trap:** Catching JSON exceptions inside a typed @KafkaListener is too late when deserialization failed before method invocation.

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

**In more depth:**

Producer idempotence assigns producer identity and sequence information so broker-side retries do not append duplicate copies for the same producer session and partition. Modern Kafka clients enable idempotence by default when compatible settings are used. It requires strong acknowledgement and limits unsafe in-flight behavior internally.

This protects against duplicates caused by producer retries, not against an application calling send() twice with two business events, restarting after losing local state, or repeating an upstream command. It also does not make a database update and Kafka publish atomic. Use an event ID, transactional outbox, and idempotent consumers for those boundaries.

Configure a delivery timeout, request timeout, retry behavior, and error handling coherently. A send future can fail after the outcome is uncertain; blindly creating a new event ID on retry can create a business duplicate. Preserve the logical event ID and make downstream effects repeat-safe.

**Key concepts:** enable.idempotence, producer ID, sequence number, retry deduplication, logical event ID

> **Interview trap:** Idempotent producer is not the same as an idempotent business operation or Kafka transaction.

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

**In more depth:**

A transactional producer can atomically publish records to multiple Kafka partitions and commit consumed offsets as part of the same Kafka transaction. Consumers configured with isolation.level=read_committed do not expose aborted transactional records. In Spring Kafka, a transaction-aware listener container can start the Kafka transaction before invoking the listener; KafkaTemplate sends participate, and offsets are sent to the transaction before commit.

This provides exactly-once semantics for a Kafka read-process-write pipeline within Kafka. The processing code may execute more than once after failures, but only one committed output and offset result becomes visible. It does not atomically include an unrelated relational database merely because both operations are in one Java method.

For Kafka plus database, choose a clear strategy: database transaction plus outbox/CDC, Kafka-first with an idempotent database consumer, or a deliberately chained best-effort design with reconciliation. Explain failure windows rather than saying @Transactional solves distributed transactions.

**Key concepts:** transactional producer, read_committed, KafkaTransactionManager, container transaction, EOS

> **Interview trap:** A local JDBC transaction manager and Kafka transaction manager do not create a universal two-phase commit by default.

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

**In more depth:**

Use @KafkaListener for imperative message handling, integration with services or databases, and custom acknowledgement or retry flows. Use Kafka Streams for continuous transformations and stateful stream processing: filtering, joins, aggregations, windows, tables, repartitioning, and local state stores backed by changelog topics.

Kafka Streams manages partition-parallel tasks, state restoration, rebalancing, and Kafka-native exactly-once processing modes. It works best when input and output are Kafka and the computation can be expressed as a topology. It is not a general workflow engine, and remote side effects inside stream operators complicate retries and determinism.

Select based on the problem, not familiarity. A projection that joins two event streams and maintains rolling totals is a Streams use case. A listener that validates a command and calls a domain service may be simpler. Test topology logic with the Streams test utilities and plan state-store disk and restoration time.

**Key concepts:** Kafka Streams DSL, KStream, KTable, state store, window, topology

> **Interview trap:** Calling a slow REST API inside a Streams processor can block stream threads and undermine the processing model.

## Explain Kafka's architecture and the role of KRaft.

Kafka stores records in named topics divided into ordered partitions. Each partition has a leader replica that serves reads and writes and follower replicas that copy the log. Brokers host partitions; producers write records; consumers read by offset. Consumer groups coordinate partition ownership so one member in a group processes a partition at a time.

KRaft is Kafka's built-in metadata quorum based on Raft and replaces the former external ZooKeeper dependency in modern Kafka. Dedicated or combined controller nodes maintain cluster metadata, elect an active controller, and require a majority of controllers for availability. Production controller quorums commonly use three or five controllers according to failure tolerance.

A senior explanation connects architecture to design: partitions determine parallelism and ordering, replication determines durability and availability, retention makes Kafka a replayable log rather than a traditional delete-on-read queue, and controller health affects metadata operations. Capacity planning includes partition count, record rate and size, retention, replication, disk throughput, network, consumer lag, and recovery time.

**Key concepts:** broker, topic, partition, leader/follower, offset, consumer group, KRaft controller quorum

> **Interview trap:** Do not describe Kafka as a simple queue. Records remain according to retention even after consumers read them.

## Explain replication factor, ISR, leader election, and the risk of unclean leader election.

A partition's replication factor is the number of replicas assigned across brokers. One replica is leader; followers fetch from it. The in-sync replica set, or ISR, contains replicas sufficiently caught up to be eligible under normal leader election. Kafka advances the high watermark based on replicated progress, which determines what consumers can safely read.

If the leader fails, the controller elects another eligible replica. With unclean leader election disabled, Kafka prefers unavailability over electing a stale replica that can lose acknowledged data. Enabling unclean election can restore availability when no safe replica remains, but it explicitly accepts possible data loss. Newer Kafka releases also have eligible-leader-replica improvements; interview answers should still explain the consistency-versus-availability trade-off.

Spread replicas across failure domains, monitor under-replicated or offline partitions, and size recovery bandwidth. A replication factor of three is common but not automatically sufficient; durability also depends on producer acknowledgements, minimum ISR, disk configuration, and operational discipline.

**Key concepts:** replication factor, leader, follower, ISR, high watermark, leader election

> **Interview trap:** Replication does not protect against an application publishing incorrect data or deleting a topic. Backups and governance are separate concerns.

## How do acks and min.insync.replicas interact?

acks=0 does not wait for broker acknowledgement and can lose records without the producer knowing. acks=1 waits for the leader only; a leader failure before followers copy the record can lose an acknowledged write. acks=all waits for all replicas currently required by the ISR rules and provides the strongest producer acknowledgement.

min.insync.replicas defines the minimum number of in-sync replicas required for a successful acks=all write. A common durability posture is replication factor three, minimum ISR two, and acks=all. If ISR falls below the minimum, the broker rejects new writes rather than accepting a write with insufficient redundancy. That favors consistency and durability over write availability.

The setting is not "number of followers plus leader" configured at the producer. It is a broker or topic constraint combined with the producer's acknowledgement mode. Monitor ISR shrink events and producer errors; do not silently fall back to weaker acknowledgements during an incident.

**Key concepts:** acks=all, min.insync.replicas, replication factor, NotEnoughReplicasException

> **Interview trap:** acks=all alone is not a fixed replica count; its durability depends on ISR and the minimum-ISR policy.

## How do you tune a Kafka producer for throughput versus latency?

Throughput improves when more records share each request. Increase batch.size, allow a small linger.ms, and use compression such as lz4 or zstd based on CPU and network trade-offs. Ensure buffer.memory and delivery.timeout.ms support the expected burst. Larger batches and compression reduce request and network overhead but can increase memory use and tail latency.

Partition count and key distribution must provide enough parallelism. A single hot partition limits producer and consumer throughput regardless of instance count. Measure record size, compression ratio, request rate, broker produce latency, batch fill ratio, and error rate before changing settings.

Do not optimize by weakening durability unless the business explicitly accepts it. Keep acks=all and idempotence for critical events, then tune batching. Kafka 4.x changed some producer defaults, including nonzero linger, so quote behavior from the actual client version instead of memorizing old defaults.

**Key concepts:** batch.size, linger.ms, compression.type, buffer.memory, delivery.timeout.ms

> **Interview trap:** Very large batches can increase latency and memory pressure, and a batch is per partition rather than global.

## How do Kafka consumer groups provide scaling and failover?

Each consumer group is an independent logical subscription. Within a group, partitions are assigned so a partition is processed by at most one group member at a time. If a topic has twelve partitions, a group can use up to twelve active consumers for that topic; additional consumers are idle for those partitions. A second group receives its own copy of the topic's records and maintains independent offsets.

When members join, leave, or fail, the group reassigns partitions. This provides failover but causes movement and potentially a processing pause depending on the protocol and assignor. Consumers should be stateless or store recoverable state, commit offsets only after the intended processing boundary, and handle duplicate delivery.

Scale by measuring lag and processing time, not by adding instances blindly. If all partitions are occupied, more consumers do not help until partitions are added or processing becomes faster. Partition increases also affect ordering and operational overhead.

**Key concepts:** group.id, partition assignment, independent offsets, active versus idle consumers, rebalance

> **Interview trap:** Consumer concurrency greater than partition count does not create more partition-level parallelism.

## What exactly does @KafkaListener do, and what can its method receive?

@KafkaListener marks a Spring bean method or class as an endpoint managed by a Kafka listener container. The container polls Kafka, converts records when configured, invokes the method, applies acknowledgement and error-handling rules, and participates in metrics, transactions, and lifecycle management.

The method can receive a converted payload, ConsumerRecord\<K,V\>, selected headers through @Header, Acknowledgment for compatible manual ack modes, and in advanced cases the consumer object. A batch listener can receive lists or ConsumerRecords. Use topics, topicPattern, or explicit partition assignments; configure groupId, containerFactory, concurrency, and properties deliberately.

Keep the listener thin. Validate and translate the integration event, then call an application service. Do not store mutable per-message state in listener fields because one bean may be invoked concurrently. Set an explicit listener ID for lifecycle control and observability.

**Key concepts:** @KafkaListener, ConsumerRecord, @Header, Acknowledgment, containerFactory

> **Interview trap:** The annotation creates an endpoint only on a Spring-managed bean. A manually constructed class is not registered.

```java
@KafkaListener(
    id = "user-signup-consumer",
    topics = "user.signed-up",
    groupId = "crm-sync",
    concurrency = "${app.kafka.signup-concurrency:3}")
public void consume(UserSignedUp event,
    @Header(KafkaHeaders.RECEIVED_KEY) String key) {
    signupService.handle(event, key);
}
```

## How should @KafkaListener concurrency be configured, and what thread-safety issues arise?

For a concurrent container, the concurrency value creates multiple child consumer containers and consumer threads. Useful concurrency is bounded by assigned partitions. Across replicas, total consumer instances in the group should be compared with topic partitions and with the application's downstream capacity.

A singleton listener bean can be called by several consumer threads. Keep it stateless, use thread-safe collaborators, and avoid mutable fields such as a reusable non-thread-safe formatter or accumulation list. JPA entity managers are transaction-bound and should be obtained through Spring-managed repositories rather than cached in fields.

More concurrency can overload the database or downstream service, increase connection-pool contention, and amplify retries. Size it from measured service time and capacity. Preserve per-partition ordering by processing synchronously on the consumer thread or by using a partition-aware ordered handoff; an arbitrary executor can reorder records.

**Key concepts:** listener concurrency, ConcurrentMessageListenerContainer, partitions, stateless listener

> **Interview trap:** Multiplying pod count by listener concurrency may create far more consumers and downstream calls than expected.

## How do you publish with KafkaTemplate, handle results, and choose keys and headers?

KafkaTemplate is Spring Kafka's primary programmatic producer abstraction. Call send(topic, key, value) or send a ProducerRecord/Spring Message when explicit partition, timestamp, or headers are needed. The result is asynchronous; observe the returned CompletableFuture, propagate failure to the owning workflow, or let a transactional boundary decide commit.

Choose the key from ordering and distribution requirements. Include event identity, type/version, correlation and causation IDs, and trace context through a governed envelope or headers. Avoid Java-class-specific type metadata as the only cross-language contract.

A successful send result means Kafka acknowledged according to producer settings, not that a consumer completed the business operation. For critical publication from a database use case, use an outbox. Add metrics for send latency, errors, record size, and producer buffer pressure.

**Key concepts:** KafkaTemplate, ProducerRecord, Message, key, headers, CompletableFuture

> **Interview trap:** Fire-and-forget without observing the send future can hide serialization, authorization, timeout, and broker errors.

```java
CompletableFuture<SendResult<String, UserSignedUp>> future =
kafkaTemplate.send("user.signed-up", event.userId().toString(), event);

future.whenComplete((result, error) -> {
        if (error != null) {
            publicationFailureRecorder.record(event.eventId(), error);
        }
});
```

## When should you use @SendTo for Kafka request-reply, and when should you avoid request-reply over Kafka?

A listener method can return a value and use @SendTo so Spring publishes the result to a configured reply topic. With ReplyingKafkaTemplate, a caller can send a request carrying correlation and reply metadata and wait asynchronously for a matching response. This is useful for specific integration protocols where broker-based request-reply is intentional.

It does not turn Kafka into HTTP. You must define timeout, correlation ID, reply topic strategy, consumer group behavior, duplicate replies, late replies, and failure messages. Waiting synchronously for a reply couples availability and can waste the benefits of asynchronous architecture.

For a normal event flow, explicitly publish a new event with KafkaTemplate or return a value from a Spring Cloud Stream function. Use request-reply only when the caller truly requires a response and the operational trade-offs are accepted.

**Key concepts:** @SendTo, ReplyingKafkaTemplate, reply topic, correlation ID

> **Interview trap:** @SendTo is not the general annotation for every Kafka publish. KafkaTemplate is the normal explicit producer API.

## How do class-level @KafkaListener and @KafkaHandler route multiple payload types?

Place @KafkaListener on a class and annotate overloaded handler methods with @KafkaHandler. Spring resolves the handler based primarily on the converted payload type, and a default handler can catch unmatched payloads. This can be convenient when one topic intentionally contains several event types and the deserializer or message converter can determine the target class.

In cross-language or long-lived event platforms, an explicit event envelope with eventType and schema version is often easier to govern than Java type headers. Another option is one listener receiving a generic envelope and dispatching through a registry of domain handlers. That gives explicit unknown-type behavior and clearer metrics.

Do not overload one topic with unrelated events merely to demonstrate @KafkaHandler. Topic design, retention, authorization, throughput, and consumer ownership should drive the choice.

**Key concepts:** class-level @KafkaListener, @KafkaHandler, payload conversion, default handler

> **Interview trap:** Method dispatch cannot work reliably if every record is deserialized only as an untyped map without a stable type discriminator.

```java
@KafkaListener(topics = "user-events", groupId = "user-projection")
class UserEventListener {
    @KafkaHandler
    void handle(UserRegistered event) { /* ... */ }

    @KafkaHandler
    void handle(UserEmailChanged event) { /* ... */ }

    @KafkaHandler(isDefault = true)
    void handleUnknown(Object event) { /* quarantine or alert */ }
}
```

## How should Kafka serialization, deserialization, and Spring message conversion be designed?

Kafka serializers convert keys and values to bytes; deserializers perform the reverse before listener invocation. Keep the wire contract independent of internal entity classes. Use stable schemas and deterministic key serialization. JSON is approachable but needs explicit type and compatibility governance; Avro and Protobuf provide stronger schema tooling.

Spring Kafka can use JSON serializers, converters, and type headers, but trusting arbitrary inbound type names is unsafe and tightly couples producers and consumers to Java packages. Configure trusted packages narrowly or, preferably, map known event types explicitly. A consumer upgrade must be able to read records already retained in the topic.

Separate deserialization failures from business failures. If a raw record cannot become the target object, the normal listener method may never run. Use an error-handling deserializer or byte-oriented listener path so the framework can capture the failure and route it safely.

**Key concepts:** Serializer, Deserializer, JsonSerializer, JsonDeserializer, message converter, trusted types

> **Interview trap:** Renaming a Java package can break consumers when class-name type headers are treated as the contract.

## How does a schema registry help with Kafka schema evolution?

A schema registry stores schemas under governed subjects or artifacts, assigns identifiers, and enforces compatibility rules when producers register a new version. Records commonly carry a compact schema identifier, allowing consumers to retrieve or cache the writer schema and decode historical data.

Choose a compatibility mode that matches deployment order. Backward, forward, and full compatibility have precise meanings that vary slightly by product terminology, so explain them with producer and consumer versions rather than only naming the mode. Test schema evolution in CI and deploy consumers that tolerate the new data before producers require them where appropriate.

Safe changes often include adding an optional field with a default. Breaking changes include changing field meaning, narrowing a type, removing required data, or reusing an enum value semantically. A new business fact may deserve a new event type rather than another version of an overloaded schema.

**Key concepts:** schema registry, schema ID, compatibility rule, writer/reader schema, CI contract check

> **Interview trap:** A registry prevents certain structural incompatibilities; it cannot detect a semantically breaking change with the same field type.

## How do DefaultErrorHandler and DeadLetterPublishingRecoverer work?

DefaultErrorHandler handles listener exceptions for record or batch containers according to an exception classifier and BackOff. It can retry by seeking or retaining records according to configuration, then invoke a recoverer when attempts are exhausted. DeadLetterPublishingRecoverer is a common recoverer that publishes the failed record to a dead-letter topic, with destination resolution and diagnostic headers.

Mark non-transient exceptions as not retryable: malformed payload, unsupported event type, and many validation failures should not consume a retry budget. Transient database or network failures may receive short blocking retries. With Kafka transactions, after-rollback processing is used for related recovery behavior; understand the chosen container mode.

Design the DLT contract, retention, access controls, alerting, replay procedure, and offset-commit behavior. Verify whether a recovered record's offset is committed so it does not loop forever.

**Key concepts:** DefaultErrorHandler, FixedBackOff or exponential backoff, exception classification, DeadLetterPublishingRecoverer

> **Interview trap:** The default recoverer can merely log. A production DLT requires explicit publication and operations.

```java
@Bean
DefaultErrorHandler kafkaErrorHandler(KafkaTemplate<Object, Object> template) {
    DeadLetterPublishingRecoverer recoverer =
    new DeadLetterPublishingRecoverer(template);
    DefaultErrorHandler handler =
    new DefaultErrorHandler(recoverer, new FixedBackOff(1_000L, 2L));
    handler.addNotRetryableExceptions(
        IllegalArgumentException.class,
        UnsupportedEventVersionException.class);
    return handler;
}
```

## What happens during a consumer rebalance, and how do cooperative assignment and static membership help?

A rebalance changes partition ownership when group membership or subscribed topics change. Consumers revoke and receive assignments, and processing can pause. Frequent rebalances increase latency and can duplicate work around offset boundaries. Causes include deployments, crashes, slow polling, unstable networks, or excessive autoscaling.

The cooperative sticky assignor moves only partitions that need reassignment over incremental rounds rather than revoking everything at once, reducing disruption. Static membership with group.instance.id can avoid rebalances for short restarts by preserving a member identity, but every live instance must have a unique stable ID and stale members can delay reassignment until timeout.

Use graceful shutdown, readiness that stops traffic before termination, appropriate session and poll settings, stable instance identity where practical, and rebalance listeners when state must be flushed. Do not perform long blocking work in revoke callbacks.

**Key concepts:** rebalance, CooperativeStickyAssignor, group.instance.id, graceful shutdown, revoke/assign callbacks

> **Interview trap:** Cooperative rebalancing reduces partition movement; it does not remove the need for idempotent processing.

## How do you diagnose and reduce high Kafka consumer lag?

Lag is the difference between the log end offset and the group's committed or current position. Start by determining whether lag is growing, stable, or recovering and whether it is isolated to particular partitions. Compare input record rate with processing rate, then inspect processing latency, error and retry rates, pauses, rebalances, garbage collection, CPU, downstream latency, database pool saturation, and record-size changes.

If unassigned capacity exists, add consumers up to the partition count. If every partition has a consumer, optimize the handler, batch safe operations, increase partitions with design review, or reduce upstream pressure. A single hot key may require key redesign rather than more partitions. Increasing max.poll.records can improve throughput only if the batch can finish within max.poll.interval.ms and memory limits.

Alert on lag age as well as record count because ten large or slow records may matter more than thousands of tiny ones. Establish an SLO for how quickly events must be processed.

**Key concepts:** log end offset, committed/current offset, lag rate, partition skew, downstream saturation

> **Interview trap:** Resetting offsets hides lag by discarding or replaying data; it is not a performance fix.

## How do you prevent long-running Kafka processing from triggering max.poll.interval.ms rebalances?

max.poll.interval.ms bounds the delay between consumer poll() calls. If processing the records returned by a poll takes longer, the group can consider the consumer failed and reassign partitions. Reduce max.poll.records, speed up or batch the work, increase the interval based on a defensible worst case, or redesign long jobs as asynchronous work with explicit completion tracking.

Do not hand records to an unlimited executor and commit immediately. That can lose work and reorder offsets. Spring Kafka's asynchronous acknowledgement and pause features support advanced patterns, but they need bounded in-flight work and careful ordering. Listener containers can pause while continuing to poll, avoiding a rebalance while temporarily stopping record delivery.

For multi-minute or multi-hour business tasks, publish a task to a dedicated work system or persist job state rather than occupying a Kafka consumer callback. The listener should validate, durably hand off, and acknowledge at the right boundary.

**Key concepts:** max.poll.interval.ms, max.poll.records, container pause/resume, bounded in-flight processing

> **Interview trap:** Raising the poll interval to a very large value delays detection and recovery from truly stuck consumers.

## When should you use a Kafka batch listener, and how do you handle partial failure?

A batch listener receives multiple records from one poll and can improve throughput for database batch writes, vectorized transformations, or downstream bulk APIs. Configure a batch-enabled listener container and receive a list of payloads, messages, records, or ConsumerRecords. Ensure the operation is bounded by memory and poll interval.

Partial failure is difficult because offsets are ordered per partition. Spring Kafka supports BatchListenerFailedException to identify the failed record so the error handler can recover or replay appropriately. If the listener throws a generic exception, the framework may retry the whole in-memory batch, and a redelivered poll is not guaranteed to have exactly the same shape. Every successfully repeated item must therefore be idempotent.

Non-blocking @RetryableTopic is not supported for batch listeners. Decide whether throughput gain outweighs recovery complexity. For independent expensive items, a record listener with controlled concurrency can be clearer.

**Key concepts:** batch listener, setBatchListener(true), BatchListenerFailedException, idempotent batch write

> **Interview trap:** A database batch is not automatically one Kafka atomic unit unless transactions and offsets are configured for that scope.

## Explain Kafka retention, log compaction, and tombstone records.

Delete retention removes old log segments based on time or size; consumption does not delete records. Log compaction retains the latest record for each non-null key, eventually removing older values. A topic can use delete, compact, or both policies. Compaction is asynchronous and does not guarantee that only one version exists at every instant.

A null value with a key is a tombstone. In a compacted topic it represents deletion of that key; the tombstone is retained for a configured period so consumers rebuilding state can observe the deletion, then it may be removed. Consumers and serializers must intentionally support null payloads.

Compacted topics suit changelogs, reference data, and rebuilding a latest-state table. They do not replace a fully audited history if every intermediate event must be retained. Use stable keys, adequate segment and compaction settings, and monitor disk and cleaner health.

**Key concepts:** cleanup.policy=delete, compact, tombstone, key, retention

> **Interview trap:** Compaction is by exact serialized key and is eventual, not an immediate database-style update.

## How do you production-harden Kafka for security, observability, and capacity?

Encrypt client-broker traffic with TLS and authenticate with a supported SASL mechanism or mutual TLS. Apply least-privilege ACLs for topic read/write, group use, transactional IDs, and cluster operations. Separate application identities, rotate credentials, protect schema registry and admin endpoints, and avoid secrets in application properties or logs.

Monitor broker and client metrics: request latency and errors, under-replicated/offline partitions, ISR changes, controller quorum, disk usage and I/O, network, produce/fetch throughput, consumer lag and rebalance rate, JVM health, DLT volume, and end-to-end event age. Propagate trace and correlation context, but do not create unbounded high-cardinality metrics.

Capacity-plan from peak bytes per second, record size, partition count, retention, replication factor, compression, and recovery headroom. Test broker loss, credential failure, slow consumers, poison records, and replay. Create topics with explicit partition, replication, retention, and minimum-ISR settings rather than relying on unsafe defaults.

**Key concepts:** TLS, SASL, ACL, controller quorum, lag, ISR metrics, retention capacity, chaos testing

> **Interview trap:** Broker availability is only one part of reliability. Schema registry, DNS, identity provider, network, and downstream databases can be critical dependencies.

## Explain Kafka partitions, consumer groups, replication, and producer acknowledgements.

A topic is divided into partitions. Records within one partition are ordered, and the producer selects a partition commonly from the key. Within a consumer group, each partition is assigned to at most one consumer at a time, so useful consumer parallelism is limited by partition count.

Each partition has a leader and replicas. Producers write to the leader. With acks=all and an appropriate min.insync.replicas, the leader acknowledges only after the required in-sync replicas have the record. This improves durability but can reject writes when insufficient replicas are available.

I choose the key from the ordering and distribution requirement, monitor skew, consumer lag, under-replicated partitions, produce errors, and end-to-end processing latency. Adding consumers beyond partitions does not increase throughput for that group.

**Likely follow-up questions:**

- What happens when consumers outnumber partitions?
- How do acks=all and min.insync.replicas interact?
- What causes a hot partition?

> **Senior signal:** Connect the key to ordering, partition distribution, parallelism, and durability settings.

## How do Kafka transactions, idempotent producers, rebalancing, and consumer lag affect design?

An idempotent producer prevents duplicates caused by producer retries within its supported session semantics. Kafka transactions can atomically publish records to multiple Kafka partitions and commit consumed offsets with produced records. Consumers using read_committed do not see aborted transactional records. This is powerful for Kafka-to-Kafka processing but does not include an unrelated database or REST API.

A rebalance changes partition ownership. Processing must stop or complete safely for revoked partitions, offsets must reflect completed work, and long processing must not exceed poll constraints. Cooperative assignment can reduce disruption, but the listener still needs correct revocation behavior.

Lag is a symptom. I compare input rate, processing time, partition count, consumer concurrency, downstream latency, pauses, and failures. The fix may be optimization or dependency protection, not simply more consumers.

**Likely follow-up questions:**

- What does isolation.level=read_committed do?
- Why can a long listener cause a rebalance?
- When does adding partitions create compatibility or ordering concerns?

> **Senior signal:** Scope Kafka exactly-once to Kafka, and explain lag through capacity rather than a single metric.
