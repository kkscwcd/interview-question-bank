---
title: AWS SQS with Spring Cloud AWS
order: 5
---

## Compare SQS Standard and FIFO queues. When would you choose each?

A Standard queue is the default choice for maximum scale and loose ordering requirements. It provides at-least-once delivery, so a message may be delivered more than once, and ordering is best effort. The consumer must therefore tolerate duplicates and should not depend on global order.

A FIFO queue preserves order within each MessageGroupId and provides producer-side deduplication through a deduplication ID or content-based deduplication. Different message groups can be processed in parallel, while messages in one group are serialized. FIFO reduces, but does not eliminate, the need for idempotent business handling because failures can still create uncertain outcomes around downstream side effects.

Choose Standard for independent work items, notifications, and high-throughput fan-in where order is not a business invariant. Choose FIFO when operations for the same aggregate must be sequenced, such as account commands or inventory adjustments. Use the aggregate ID as the message group only when that grouping matches the required ordering boundary.

**Key concepts:** Standard, at-least-once, best-effort order, FIFO, MessageGroupId, deduplication

> **Interview trap:** "FIFO" does not mean one global serial queue unless every message uses the same group ID, which would severely limit parallelism.

## Which Spring annotations and APIs receive and publish SQS messages?

With Spring Cloud AWS, annotate a Spring-managed method with @SqsListener("queue-name") to receive messages. The framework creates and manages an SQS listener container. The method can receive a converted payload and, when needed, message headers or an acknowledgement object supported by the configured acknowledgement mode.

For publication, inject SqsTemplate and call send(queueName, payload) or use its fluent send options. There is no @SqsSender annotation in the standard integration. Keep the listener thin and delegate validation, idempotency, and domain work to an application service.

In an interview, distinguish the transport adapter from the business method: @SqsListener receives; SqsTemplate sends. Configuration properties, serializers/converters, IAM credentials, endpoint resolution, concurrency, and polling behavior are separate concerns.

**Key concepts:** @SqsListener, SqsTemplate, listener container, payload conversion

> **Interview trap:** @KafkaListener and KafkaTemplate cannot be substituted for SQS, and @WebClient is not an annotation.

```java
@Component
@RequiredArgsConstructor
class UserSignupQueueAdapter {
    private final SignupService signupService;
    private final SqsTemplate sqsTemplate;

    @SqsListener(
        value = "${app.queues.user-signup}",
        maxConcurrentMessages = "20",
        pollTimeoutSeconds = "20")
    void receive(UserSignedUp event) {
        signupService.handle(event);
    }

    void publishSalesSync(SalesLeadRequested command) {
        sqsTemplate.send("sales-lead-requested", command);
    }
}
```

## Explain SQS visibility timeout, acknowledgement, and deletion.

Receiving a message does not remove it from SQS. The service makes the message temporarily invisible for the queue's visibility timeout. After successful processing, the consumer deletes or acknowledges it through the framework. If it is not deleted before visibility expires, the message becomes visible and can be delivered again.

Set visibility longer than normal processing time plus a safety margin, or extend it for genuinely long work. Do not make it extremely large by default because a crashed consumer then delays recovery. A listener container may acknowledge on successful return, while manual acknowledgement lets application code decide when completion is safe. The exact acknowledgement mode should be explicit and tested.

The critical failure window is: downstream side effect succeeds, but delete fails or the process dies. The message is redelivered. Idempotency is therefore required even when the happy path appears exactly once.

**Key concepts:** receive, invisibility, visibility timeout, delete, acknowledgement, redelivery

> **Interview trap:** A visibility timeout is not a lock on the business entity and does not prevent another source from issuing concurrent work.

**In more depth:**

SQS Standard offers very high throughput with at-least-once delivery and best-effort ordering. FIFO provides ordered processing within a message group and deduplication support, but application idempotency is still required because business retries and integration paths can repeat effects.

Receiving a message makes it invisible for the visibility timeout. The consumer processes it and deletes it only after success. If processing fails or the timeout expires, it becomes visible again. The timeout must exceed normal processing time or be extended with a heartbeat; making it excessively long delays recovery.

I configure long polling, a redrive policy and DLQ, bounded concurrency, message-age metrics, and an idempotency key. For variable or long work, I persist a job and acknowledge quickly or extend visibility carefully rather than relying on one long-running handler.

```java
@SqsListener("${queues.account-events}")
public void onAccountEvent(AccountChanged event) {
    eventApplicationService.handleIdempotently(event);
    // With the listener container's acknowledgement mode, success allows delete/ack.
    // An exception leaves the message eligible for retry and eventual DLQ redrive.
}

// Direct AWS SDK v2 usage has no listener annotation:
ReceiveMessageResponse response = sqsClient.receiveMessage(r -> r
        .queueUrl(queueUrl)
        .waitTimeSeconds(20)
        .maxNumberOfMessages(10));
```

**Likely follow-up questions:**

- What happens if processing takes longer than visibility timeout?
- Does FIFO eliminate the need for idempotency?
- What does ApproximateAgeOfOldestMessage tell you?

> **Senior signal:** State receive -\> invisible -\> process -\> delete, plus timeout extension, DLQ, bounded concurrency, and idempotency.

## How do you make an SQS consumer idempotent and preserve ordering where required?

Give every logical event or command a stable message ID or idempotency key. Before applying a non-repeatable side effect, atomically record that key with the business change, for example in an inbox table with a unique constraint. A duplicate then becomes a successful no-op or returns the previously recorded result.

For FIFO, use a stable deduplication ID for producer retries and a MessageGroupId matching the ordering scope, such as customer ID. Do not generate a new deduplication ID for the same logical retry. Still keep the consumer idempotent because producer deduplication is not a distributed transaction with your database or external Sales API.

If processing spans systems, store an operation state machine such as RECEIVED, SALES_CREATED, and COMPLETED. Retries resume from a safe state instead of repeating every call. Use optimistic locking or conditional writes when two distinct messages can update the same aggregate concurrently.

**Key concepts:** idempotency key, inbox table, unique constraint, FIFO deduplication ID, message group

> **Interview trap:** Using the SQS receipt handle as the idempotency key is wrong; it changes on every receive.

## How should SQS retries, dead-letter queues, and replay be designed?

SQS redelivery is the retry mechanism when a message is not successfully deleted. Attach a dead-letter queue through a redrive policy and choose maxReceiveCount from the expected transient-failure window, processing cost, and recovery objectives. A poison message should not cycle indefinitely in the source queue.

Classify failures. Retry timeouts, throttling, and temporary dependencies with bounded backoff. Send malformed schema, impossible validation, or unsupported-version failures to quarantine quickly. Preserve the original payload, attributes, event ID, trace ID, receive count, and failure classification. Alert on DLQ depth and age, not only application exceptions.

Replay must be an auditable operation: fix the cause, select messages, prevent duplicate side effects, redrive at a controlled rate, and observe results. Do not use a DLQ as permanent storage. For FIFO workloads, consider how redrive affects ordering and whether later messages in the same group are safe to process.

**Key concepts:** redrive policy, maxReceiveCount, DLQ, failure classification, controlled replay

> **Interview trap:** Large framework-level retries plus many SQS receives can multiply attempts and increase outage duration and cost.

## How do long polling, batching, concurrency, and backpressure affect SQS performance and cost?

Use long polling so a receive request waits for messages instead of returning frequent empty responses. SQS long polling supports waits up to twenty seconds; a listener container can expose a poll-timeout setting. Batch receives and batch deletes reduce API calls, but the effective batch size, payload size, and processing duration must stay within resource limits.

Scale with listener-container concurrency and application replicas, bounded by downstream capacity. SQS does not have Kafka's fixed partition-to-consumer ratio for Standard queues, but FIFO group IDs define practical parallelism. Set bounded executors and connection pools, and use a circuit breaker or pause strategy when a dependency is unhealthy so the service does not create a retry storm.

Measure messages visible, messages not visible, age of oldest message, receive/delete rates, empty receives, processing latency, errors, and DLQ movement. Tune from end-to-end capacity rather than only increasing maxConcurrentMessages.

**Key concepts:** long polling, batch receive/delete, concurrency, FIFO group parallelism, backpressure

> **Interview trap:** High receive concurrency with a small database pool moves the bottleneck and can cause visibility expirations and duplicate work.

## How do you handle SQS payload size, security, encryption, and network access?

Keep queue messages small and treat them as contracts, not object dumps. The current native SQS message limit is 1 MiB. For larger payloads, store the body in S3 and send a pointer with checksum, ownership, retention, and authorization metadata; the AWS extended client pattern can automate parts of this. The consumer must handle missing or expired objects safely.

Use IAM roles and least-privilege queue policies rather than static access keys. Encrypt transport with TLS and enable server-side encryption when required. Restrict who can send, receive, delete, purge, change attributes, or redrive. In private workloads, use controlled network paths such as VPC endpoints and restrict queue policies appropriately.

Never put secrets or unnecessary personal data in message bodies, attributes, logs, or DLQs. Apply retention and deletion policies to both the queue and any offloaded S3 object. Audit administrative actions such as purge and redrive.

**Key concepts:** 1 MiB, S3 payload offload, IAM role, least privilege, TLS, server-side encryption, VPC endpoint

> **Interview trap:** Encrypting the queue does not stop an overprivileged principal from reading plaintext through the authorized API.

## Design a reliable user-signup-to-Sales integration using SQS.

The signup service validates the request and commits the user plus an outbox record in one database transaction. An outbox publisher sends UserSignedUp or SalesLeadRequested to SQS with a stable event ID. The Sales integration service receives it through @SqsListener, inserts the event ID into an inbox table, maps the canonical event to the Sales API contract, and calls the Sales system with its own idempotency key.

After a successful Sales response, the service commits the mapping and marks the inbox record complete; only then should the listener return successfully so the framework deletes the SQS message. Transient errors cause redelivery with bounded policy; invalid events go to a DLQ. If ordering per user matters, use a FIFO queue with user ID as MessageGroupId; otherwise a Standard queue is usually adequate.

Secure the queue with IAM roles and encryption, validate schema/version, propagate trace and correlation IDs, redact personal data from logs, and monitor queue age, duplicate rate, Sales latency, retries, and DLQ depth. Provide reconciliation for the rare case where the Sales call succeeds but local completion recording fails.

**Key concepts:** transactional outbox, @SqsListener, SqsTemplate, inbox, external idempotency key, DLQ, reconciliation

> **Interview trap:** Publishing directly after a database commit without an outbox can lose the event if the process fails between the commit and SQS send.

```java
@SqsListener("${app.queues.sales-lead-requested}")
public void receive(SalesLeadRequested command) {
    inboxService.executeOnce(command.eventId(), () -> {
            SalesLeadResponse result = salesClient.createLead(
                command.toRequest(), command.eventId());
            leadMappingRepository.save(
                new LeadMapping(command.userId(), result.leadId()));
    });
}
```
