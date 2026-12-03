---
title: Runtime Challenges & Troubleshooting
order: 9
---

## Consumer lag or queue depth keeps growing. How do you troubleshoot it?

**Symptom**: Kafka lag, queue depth or the age of the oldest message rises steadily, and end-to-end latency grows.

**Causes**:

- Processing per message is too slow: a slow database, HTTP calls, or a lock.
- The consumer is stuck **retrying** one message (blocking back-off) while everything behind it waits.
- Too few consumers. In Kafka, `concurrency` × instances is lower than the partition count, or more consumers than partitions leaves some idle.
- **Hot partition / hot key**: one partition lags while the others are fine.
- Frequent rebalances, so consumers spend their time rejoining instead of working.

**Fixes**:

- Check first whether the lag is on **all** partitions or queues (capacity problem) or **one** (hot key or stuck message).
- Look at listener error logs and redelivery counts before scaling, because scaling a consumer stuck on a poison message doesn't help.
- Speed up processing (batching, bulk inserts, caching, async I/O for independent work), then scale out up to the partition count. Add partitions or use a partitioned queue if needed.
- Alert on lag **trend** and age of oldest message, not just absolute depth, and well before retention (Kafka) or message retention (SQS) deletes unprocessed data.

## Why do we see duplicate messages after a restart, deployment or rebalance?

**Symptom**: the same event is processed twice, usually around deployments, scaling or crashes.

**Causes**:

- Offsets or acks are sent **after** processing (at-least-once). A crash between "processed" and "committed" leads to a redelivery. With Kafka's default `BATCH` ack mode, a whole poll's worth of records can be replayed.
- A Kafka **rebalance** revoked partitions before offsets were committed, or processing exceeded `max.poll.interval.ms`.
- RabbitMQ/JMS: unacked messages are **requeued** when the channel or connection closes.
- SQS: processing took longer than the **visibility timeout**, so another consumer received the message.
- Producer retries, outbox relays and manual replays publish the same event again.

**Fixes**:

- Make consumers **idempotent**: a dedupe table in the same transaction, upserts, version checks (see Idempotency, Retries & Reliability). This is the real fix; everything else only reduces frequency.
- Shrink the replay window: `AckMode.RECORD` or manual acks, and smaller `max.poll.records`.
- Use **graceful shutdown** so in-flight messages finish and offsets are committed before the pod stops.
- Use Kafka static membership and cooperative rebalancing to reduce revocations.

## Why are messages being lost?

**Symptom**: events the producer "sent" never reach the consumer, or are skipped.

**Causes and fixes**:

- **Auto-commit or ack before processing**: Kafka `enable.auto.commit=true` commits in the background regardless of success; RabbitMQ `acknowledge-mode: none`; a JMS listener container with `AUTO_ACKNOWLEDGE` (Spring's `DefaultMessageListenerContainer` acks **before** the listener runs). Fix: commit or ack after processing; use transacted JMS sessions.
- **Async handoff**: the listener passes the message to a thread pool and returns, so the ack happens before the work. Fix: process synchronously, or ack only when the async work completes.
- **Weak producer durability**: Kafka `acks=0/1` (the leader dies before replicating); not checking the `send()` future. Fix: `acks=all`, idempotence, `min.insync.replicas=2`, and handle send failures.
- **Unconfirmed publishes**: RabbitMQ without publisher confirms, or unroutable messages without `mandatory` are silently dropped. Fix: publisher confirms and returns, durable or quorum queues, persistent messages.
- **Dual write**: the database commits but the publish fails. Fix: transactional outbox.
- **Retention**: Kafka retention or SQS message retention expires while consumers lag; a DLQ shorter-lived than the source queue. Fix: alert on lag and age of oldest message.

## A poison message keeps failing in an infinite loop. What causes it and how do you stop it?

**Symptom**: the same message fails over and over, logs fill with one stack trace, and the partition or queue makes no progress.

**Causes**:

- **Deserialization failure** in Kafka: the record fails on every `poll()` before your listener even runs.
- RabbitMQ requeues rejected messages by default (`default-requeue-rejected: true`), or code calls `basicNack(..., requeue = true)` for a permanent error.
- No redelivery limit: no DLX, no quorum `x-delivery-limit`, no SQS redrive policy, no JMS maximum redelivery.
- Retrying a **non-retryable** error such as a validation failure or a missing reference.

**Fixes**:

- Kafka: `ErrorHandlingDeserializer` plus `DefaultErrorHandler` with `DeadLetterPublishingRecoverer`, and mark validation exceptions as not retryable.
- RabbitMQ: `spring.rabbitmq.listener.simple.default-requeue-rejected: false`, a dead-letter exchange, and `AmqpRejectAndDontRequeueException` for permanent errors. Quorum queues also cap redeliveries with a delivery limit (20 by default since RabbitMQ 4.0).
- SQS: a redrive policy with a sensible `maxReceiveCount`. JMS: a redelivery policy and DLQ. Solace: queue max redelivery count and a DMQ.
- Classify exceptions: retry transient ones with back-off; dead-letter permanent ones immediately.

## What causes Kafka rebalance storms and how do you fix them?

**Symptom**: logs full of "partitions revoked/assigned", consumers repeatedly leaving and rejoining, lag spikes and duplicates, often during deployments or under load.

**Causes**:

- Processing one poll's records takes longer than **`max.poll.interval.ms`** (default 5 minutes), so the consumer is evicted and rejoins, causing another rebalance.
- Missed heartbeats (long GC pauses, CPU throttling in Kubernetes) exceed **`session.timeout.ms`**.
- Rolling deployments: each restarting pod triggers two rebalances (leave and join).
- The eager assignor stops **all** consumers on every rebalance.

**Fixes**:

- Lower `max.poll.records`, speed up processing, or raise `max.poll.interval.ms` to match real batch processing time.
- **Static membership**: set a stable `group.instance.id` per pod (e.g. the StatefulSet pod name) so a restart within `session.timeout.ms` doesn't trigger a rebalance.
- **Cooperative rebalancing**: `partition.assignment.strategy=org.apache.kafka.clients.consumer.CooperativeStickyAssignor`, so only moved partitions are revoked. On Kafka 4.0+ clusters and clients, the new consumer group protocol (`group.protocol=consumer`) moves assignment to the broker and avoids stop-the-world rebalances.
- Avoid long pauses: tune the JVM and CPU limits, and don't do blocking retries of minutes inside the poll loop. Use `@RetryableTopic` or pause the container instead.

## Why are events processed out of order after retries?

**Symptom**: an "OrderCancelled" is applied before "OrderCreated", or an older update overwrites a newer one.

**Causes**:

- **Non-blocking retries** (Kafka retry topics, RabbitMQ TTL/delay queues, SQS visibility-timeout redelivery): the failed message comes back after newer ones.
- Several consumers on one queue (RabbitMQ, JMS, non-exclusive Solace queue) or a high prefetch with requeues.
- SQS **Standard** queues give no ordering at all.
- The listener hands records to a thread pool, losing per-partition order.
- The producer used no key, or a different key, for related events.

**Fixes**:

- Choose an ordering lane per entity: Kafka key, SQS FIFO message group ID, JMS `JMSXGroupID`, Solace partition key, or a single active consumer.
- Use **blocking** retries for flows that need strict order, and accept that the lane stalls while retrying.
- Put a **version or sequence number** in events and ignore stale ones (see Idempotency, Retries & Reliability).

## The DLQ is filling up silently. How do you prevent that?

**Symptom**: weeks later someone notices thousands of messages in a DLQ, and some have already expired.

**Causes**:

- No alerting on DLQ depth, and no owner or runbook for it.
- A downstream outage sends **everything** to the DLQ because retries are short and there is no circuit breaker.
- DLQ retention is shorter than the time to notice: Kafka DLT retention expires; for SQS Standard queues the DLQ keeps the message's **original enqueue timestamp**, so set the DLQ retention period longer than the source queue's.

**Fixes**:

- Alert on **any** arrival or a small threshold (DLQ depth > 0, DLT end-offset growth), and on DLQ message age.
- Store diagnostic headers (original destination, exception, attempt count) and build a **replay** tool or procedure. Replays create duplicates, so keep consumers idempotent.
- During a downstream outage, **pause** consumers or open a circuit breaker instead of dead-lettering the whole stream.

## RabbitMQ: why are unacked messages piling up, or why are publishers blocked?

**Unacked messages piling up**

- **Symptom**: `messages_unacknowledged` is high, some consumers are idle, and memory usage grows.
- **Causes**: prefetch too high for slow work (one consumer hoards messages); manual ack mode where some code path never calls `basicAck`/`basicNack`; a consumer stuck on a slow call.
- **Fixes**: lower `spring.rabbitmq.listener.simple.prefetch` (1–10 for slow tasks); make sure every path acks or nacks (`try/finally`); add timeouts to downstream calls. RabbitMQ also enforces a delivery acknowledgement timeout (`consumer_timeout`, 30 minutes by default) and closes the channel of a consumer that holds a message longer.

**Publishers blocked**

- **Symptom**: `RabbitTemplate.send` hangs, and the management UI shows connections as **blocked**/blocking.
- **Causes**: the broker hit its **memory high watermark** or **disk free limit** and blocks all publishing connections until it recovers, usually because consumers are slow or down and queues grow.
- **Fixes**: fix the consumers first; set queue length limits (`x-max-length`, with `overflow: reject-publish` or dead-lettering); give publishers a **separate connection** from consumers (`rabbitTemplate.setUsePublisherConnection(true)`) so blocked publishing doesn't stop consumers from acking; alert on memory and disk alarms.

## SQS: why do messages reappear or get processed twice, and why is my FIFO queue slow?

**Messages reappearing**

- **Symptom**: the same message is processed by two consumers, or `ApproximateReceiveCount` grows, and messages end up in the DLQ even though processing "worked".
- **Cause**: processing (plus waiting in the listener's buffer) took longer than the **visibility timeout**, so the message became visible again before it was deleted. Or the listener threw and never acknowledged.
- **Fixes**: set the visibility timeout above the worst-case processing time (`messageVisibilitySeconds` on `@SqsListener`, or the queue attribute); extend it for long work through the `Visibility` listener argument (`changeTo(...)`); don't prefetch more than you can process; keep consumers idempotent.

**FIFO throughput limits**

- **Symptom**: a FIFO queue tops out at a few hundred messages per second, or one customer's messages hold up everyone.
- **Causes**: FIFO queues have per-API-action throughput quotas (much lower without batching or high-throughput mode); while messages of a **message group** are in flight, the next ones in that group aren't delivered, so few or hot groups serialize the work.
- **Fixes**: use batching and **high-throughput FIFO**; choose a fine-grained message group ID (per order or account, not one global value); use a Standard queue plus idempotency when strict ordering isn't required.

## ActiveMQ / Artemis: why does throughput collapse with paging or slow consumers?

**Symptom**: send latency jumps, producers block, the broker logs "paging" (Artemis) or producer flow control (Classic), and disk usage climbs.

**Causes**:

- Consumers are slower than producers, so an address fills up. Artemis then **pages** messages to disk (`address-full-policy` `PAGE`), or `BLOCK`s producers; Classic applies **producer flow control** when memory or store limits are reached.
- A large prefetch (`queuePrefetch` in Classic, `consumerWindowSize` in Artemis) lets one slow consumer hoard messages while others are idle.
- Durable topic subscriptions with nobody consuming accumulate messages forever.
- Selectors on deep queues force the broker to scan many messages.

**Fixes**:

- Add consumers or speed them up; reduce prefetch for slow consumers.
- Set `max-size-bytes` and the address-full policy deliberately per address; Artemis can also detect slow consumers (`slow-consumer-threshold`, `slow-consumer-policy`).
- Remove abandoned durable subscriptions, and set message expiry with an expiry address for data that loses value.
- Monitor queue depth (`MessageCount`), `ConsumerCount`, paging status and disk usage.

## Solace: what happens when a queue's spool fills up or consumers can't keep up?

**Symptom**: publishers get errors or NACKs on guaranteed messages, queue discard counters rise, or the queue sits near its spool quota.

**Causes**:

- Consumers are down, slow, or unbound, so the queue reaches its **spool quota** (or the Message VPN quota). New guaranteed messages are then rejected or discarded.
- An exclusive queue limits processing to one active consumer.
- Publishers ignore the publish failure, so messages are silently lost.
- Redelivery loops keep messages on the queue until the max redelivery count moves them to the DMQ.

**Fixes**:

- Alert on queue spool usage (% of quota), bind count dropping to zero, and discard counters.
- Scale consumers on a **non-exclusive** or **partitioned** queue; tune the queue's max delivered unacked messages per flow for slow processing.
- Make publishers handle rejection (a JMS `send` throws; Spring Cloud Stream reports a send failure), retry with back-off, or apply backpressure upstream.
- Set message TTL with a DMQ for time-sensitive data, and size quotas for the longest expected consumer outage.

## How do connection drops, reconnects and shutdowns cause lost or duplicated in-flight messages?

**Symptom**: errors during broker failover or deployments, gaps in processing, or a burst of redeliveries after every restart.

**Causes**:

- The pod is killed (Kubernetes `SIGKILL` after the grace period) while messages are being processed.
- The listener acked before finishing, or handed work to an executor that dies with the JVM, so the work is **lost**.
- Unacked messages are requeued on disconnect, so the work is **repeated**.
- Clients configured without reconnect or failover give up after the first broker outage.

**Fixes**:

- Ack only after processing; then a shutdown produces at worst a duplicate, never a loss.
- Graceful shutdown: Spring stops listener containers in a lifecycle phase and lets the current message or batch finish. Set `spring.lifecycle.timeout-per-shutdown-phase` and make Kubernetes `terminationGracePeriodSeconds` longer than it. Stop consuming before closing database pools.
- Configure reconnects: Kafka and RabbitMQ clients recover automatically (Spring containers retry the connection); JMS uses the container's recovery interval plus broker failover (`failover:(...)` in Classic, HA and reconnect attempts in Artemis); Solace APIs reconnect with configurable retries.
- Use durable queues and persistent messages so nothing in the broker is lost during the outage.

## A schema change broke the consumers. What went wrong and how do you avoid it?

**Symptom**: after a producer deployment, consumers throw deserialization errors, the DLQ fills, or fields are silently `null`.

**Causes**:

- A field was renamed, removed or changed type.
- Spring Kafka's JSON type headers (`__TypeId__`) carry the producer's **class name**, and the consumer doesn't have that class (a different package after a refactor).
- The consumer fails on unknown properties (a custom `ObjectMapper` with `FAIL_ON_UNKNOWN_PROPERTIES` enabled).
- A schema registry with no, or the wrong, compatibility mode.

**Fixes**:

- Only make backward-compatible changes; version events (`OrderCreated.v2`) for breaking ones and run both until consumers migrate.
- Don't couple to class names: on the producer, `spring.json.add.type.headers=false`; on the consumer, `spring.json.value.default.type`, or logical names via `spring.json.type.mapping`.
- Use Avro/Protobuf with a schema registry set to `BACKWARD` (or `FULL`) compatibility, and contract tests in CI.
- Wrap deserializers (`ErrorHandlingDeserializer`) so a bad message goes to the DLT instead of blocking the partition.

## Why do listeners exhaust thread pools or database connection pools?

**Symptom**: `SQLTransientConnectionException: Connection is not available, request timed out`, listeners blocked waiting, `RejectedExecutionException`, or memory growing with queued tasks.

**Causes**:

- Total listener concurrency (instances × concurrency × listeners) is higher than the DB pool size (HikariCP default: 10), so threads wait for connections.
- Long transactions that hold a connection while calling remote services.
- `@Async` or a custom executor inside the listener with an unbounded queue: messages are acked quickly but work piles up in memory (and is lost on crash).
- Virtual threads remove the thread limit, but not the database's connection limit.

**Fixes**:

- Size the DB pool for listener concurrency plus web traffic, or reduce concurrency.
- Keep transactions short: do remote calls outside them, and write in batches.
- Use bounded executors with backpressure (caller-runs or pausing the container), or keep processing on the listener thread.
- Monitor pool usage (`hikaricp.connections.pending`, active connections) next to consumer lag.

## What should you monitor for messaging systems in production?

| Broker | Key metrics |
|---|---|
| Kafka | Consumer group **lag** per partition (`records-lag-max`, Burrow or an exporter), rebalance rate, commit failures, DLT end offsets, under-replicated partitions |
| RabbitMQ | `messages_ready`, `messages_unacknowledged`, consumer count, redelivery rate, DLQ depth, memory/disk alarms, blocked connections |
| ActiveMQ / Artemis | Queue depth (`MessageCount`), `ConsumerCount`, delivering/in-flight count, DLQ and expiry queue depth, paging status, disk usage |
| AWS SQS (CloudWatch) | `ApproximateNumberOfMessagesVisible`, `ApproximateNumberOfMessagesNotVisible`, **`ApproximateAgeOfOldestMessage`**, DLQ visible messages |
| Solace | Queue spool usage vs quota, messages spooled, bind count, redelivered and discarded messages, DMQ depth |

On the application side:

- Listener processing time, throughput and error rate (Micrometer observations for listeners and templates), plus retry and DLQ-publish counters.
- Trace context propagated through message headers, and correlation or event IDs in logs.
- Alerts on **trends** (lag growing for 10 minutes, oldest message older than the SLA, consumer count = 0, DLQ > 0), not just on broker up/down.
