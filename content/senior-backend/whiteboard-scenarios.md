---
title: Whiteboard Scenarios
order: 4
---

## Capstone: Design and defend a production user-signup pipeline that sends data to a Sales system.

Begin with the entry point. An HTTP signup request reaches @PostMapping; validate the DTO with @Valid, authenticate and authorize through the SecurityFilterChain, and call a public application-service method. The service uses @Transactional to create the user and an outbox record with a stable eventId, aggregate ID, event type/version, occurred time, correlation/trace identifiers, tenant, and minimal required data. Return 201 after the local transaction commits; do not keep the user waiting for Sales unless the business contract requires synchronous completion.

A publisher reads committed outbox rows and sends through the selected adapter: KafkaTemplate, JmsTemplate or StreamBridge for Solace, or SqsTemplate for SQS. The Sales integration service receives through @KafkaListener, @JmsListener or a Cloud Stream Consumer bean, or @SqsListener. There is no generic @WebClient receive/send annotation. If Sales exposes HTTP, call it through RestClient for synchronous code, WebClient for a reactive pipeline, or a declarative interface annotated with @HttpExchange/@PostExchange and created by HttpServiceProxyFactory.

The consumer validates event type/version, reserves the event ID in an inbox table, maps to the Sales contract, and calls Sales with the same idempotency key. Store the Sales lead ID and mark the inbox complete in a clear local transaction. Acknowledge or commit the broker position only after the intended durable boundary. If the remote call succeeds but local recording fails, redelivery must retrieve or recreate the same Sales result through the idempotency key or reconciliation.

Choose delivery and ordering deliberately. Kafka provides ordered records per partition and consumer-group scaling; key by user or account only when that ordering is required. Solace Guaranteed messaging uses durable queues and acknowledgements. SQS Standard is at-least-once with best-effort order; FIFO orders per message group. In every case, design idempotent handlers and assume duplicate execution.

Classify failures and bound retries. Retry transient network, throttling, or 5xx outcomes within a total deadline and with jitter. Quarantine malformed or unsupported events. Configure Kafka DLT handling, Solace DMQ/error queues, or SQS DLQ/redrive; preserve diagnostic headers and provide secured, rate-controlled replay. Do not stack large retries in the HTTP client, framework, listener, and broker.

Secure each hop with TLS, OAuth2 client credentials or mTLS for HTTP, broker ACLs for Kafka/Solace, and IAM for SQS. Minimize personal data, encrypt where required, and redact logs and DLQs. Observe signup success, outbox age, publish failures, consumer lag or queue age, processing latency, duplicate suppression, Sales response codes, retry count, and dead-letter depth. Define SLOs, alerts, dashboards, runbooks, reconciliation, schema ownership, deployment compatibility, and capacity limits.

A senior answer ends with trade-offs: the outbox adds eventual consistency and operational components but removes the database-to-broker dual-write loss window; the exact broker depends on ordering, replay, routing, throughput, team operations, and cloud constraints; and no annotation replaces explicit delivery semantics, transaction boundaries, idempotency, security, and observability.

**Key concepts:** @PostMapping, @Valid, @Transactional, outbox, transport-specific receive/send API, inbox, idempotency, DLQ, security, observability

> **Interview trap:** The strongest answer is not a list of annotations. It explains what each annotation starts, where its guarantee ends, and how failures are recovered.

## Scenario: User signup must reach the Sales platform

Answer using: contract → state and transaction → failure behaviour → observability → testing → rollout.

- Receive through @PostMapping or a broker listener and validate the contract.
- In one transaction, save the user/account and an outbox record with operation ID.
- A worker calls Sales with an idempotency key and records external request ID and status.
- Retry transient failures with backoff; route terminal failures to manual review.
- Expose workflow status, metrics, tracing, and reconciliation.

## Scenario: The same SQS message arrives twice after a pod restart

Answer using: contract → state and transaction → failure behaviour → observability → testing → rollout.

- Treat Standard SQS as at-least-once.
- Insert event ID into an inbox table with a unique constraint in the business transaction.
- A duplicate becomes a successful no-op; delete the message after successful handling.
- Test commit followed by crash before delete and verify only one business effect.

## Scenario: Two requests update one billing account simultaneously

Answer using: contract → state and transaction → failure behaviour → observability → testing → rollout.

- Use @Version and require the caller expected version or If-Match ETag.
- Let one transaction commit and convert the stale update to 409 or 412.
- Retry only a recalculable idempotent operation in a new transaction.
- Track conflict rate; high conflict may require a different workflow or locking strategy.

## Scenario: Add a required external_status column to a 500-million-row table

Answer using: contract → state and transaction → failure behaviour → observability → testing → rollout.

- Expand with a nullable column and compatible index strategy.
- Deploy code that writes both old and new representation or supplies the new value.
- Backfill by primary-key ranges with small commits, throttling, checkpoints, and metrics.
- Validate counts and nulls, switch reads, then enforce NOT NULL and remove old logic later.

## Scenario: External billing call times out after the request was sent

Answer using: contract → state and transaction → failure behaviour → observability → testing → rollout.

- Classify the outcome as unknown, not failed.
- Query the vendor by idempotency key or operation ID before retrying.
- Persist workflow state and vendor request IDs; never hold the database transaction open.
- Escalate or reconcile if the vendor cannot provide idempotent lookup.

## Scenario: GraphQL endpoint becomes slow after adding nested account fields

Answer using: contract → state and transaction → failure behaviour → observability → testing → rollout.

- Trace resolver count and inspect database and downstream calls.
- Use child data fetchers only for requested fields and batch them with DataLoader.
- Add pagination and query cost or depth limits.
- Load-test representative queries and monitor latency by operation name.

## Scenario: Kafka consumer lag grows rapidly

Answer using: contract → state and transaction → failure behaviour → observability → testing → rollout.

- Compare input rate, processing latency, partition count, active consumers, rebalances, and dependency latency.
- Protect the dependency and optimize the slow stage before blindly adding consumers.
- Scale only up to useful partition parallelism; add partitions after reviewing key distribution and ordering.
- Alert on lag age and business completion time, not only record count.

## Scenario: Datadog gate blocks a canary deployment

Answer using: contract → state and transaction → failure behaviour → observability → testing → rollout.

- Keep the canary isolated and stop promotion.
- Inspect the exact monitor, trace, logs, deployment tag, and stable-version comparison.
- Rollback automatically for a clear regression; investigate NO DATA separately.
- Record evidence and fix the application or the gate only after proving which is wrong.

## Scenario: Mongo projection disagrees with the MySQL source of truth

Answer using: contract → state and transaction → failure behaviour → observability → testing → rollout.

- Confirm ownership: MySQL is authoritative and Mongo is a projection.
- Use source version and event ID to identify missing or out-of-order updates.
- Replay from the outbox or rebuild the projection idempotently.
- Run reconciliation and add lag or checkpoint monitors to detect recurrence.

## Scenario: Kubernetes terminates a pod while it is processing messages

Answer using: contract → state and transaction → failure behaviour → observability → testing → rollout.

- Mark the pod unready and stop fetching new messages.
- Allow bounded completion within the termination grace period.
- Acknowledge only completed work; unfinished work remains visible or is redelivered.
- Close executors and connections in order and test SIGTERM under load.
