---
title: Billing Correctness & Data Consistency
order: 2
---

## How do you define the source of truth and state machine for a billing account?

I assign ownership for each field and transition. One service is authoritative for the billing-account lifecycle, while external platforms may be authoritative for a subset such as invoice or subscription status. Replicated copies are projections, not competing masters.

I model legal transitions explicitly, for example PENDING -\> ACTIVE -\> SUSPENDED -\> CLOSED, with rules for who can trigger them and what side effects follow. Each command checks current state and expected version. Events describe completed facts and include account ID, version, timestamp, actor or source, and schema version.

When sources disagree, a documented precedence and reconciliation workflow decides whether to repair the projection, compensate a local change, or escalate. Last writer wins is usually not an acceptable financial conflict policy.

**Likely follow-up questions:**

- Can two services both own different fields in the same logical account?
- How do you handle an illegal out-of-order transition?
- Why is last writer wins risky for billing state?

> **Senior signal:** Ownership must be field- and transition-specific. Replication without authority rules creates silent divergence.

## What special rules apply to money, currency, rounding, and financial events?

Money is represented with decimal precision and an explicit currency. Rounding mode and scale are business rules applied at a defined boundary, not incidental formatting. I avoid floating point, preserve original values needed for audit, and separate monetary amount from tax, discount, or exchange-rate calculations.

A financial command carries a unique operation ID. A ledger entry is append-only or corrected through compensating entries rather than silent mutation. Events include enough identity and version information to reject duplicates and stale updates, while sensitive payment details are tokenized or excluded.

I test boundary values, negative amounts, zero, large precision, currency mismatch, rounding accumulation, timezone cutoffs, and retry behavior. Reconciliation verifies totals and individual records.

**Likely follow-up questions:**

- Where should rounding occur in a multi-step calculation?
- Why use compensating ledger entries instead of updating history?
- How do you test cumulative rounding error?

> **Senior signal:** Treat money as a domain concept with audit and operation identity, not merely a BigDecimal field.

## How do you maintain consistency between a local database and an external billing platform?

I avoid a database transaction that remains open during the external call. The local transaction records the intended state change and an outbox or workflow step. A worker calls the platform with a stable idempotency key, stores the external request ID and response, and advances the local state machine.

A timeout after sending is an ambiguous outcome. Before retrying, the worker queries the external system by idempotency key or operation ID when supported. If the platform does not provide idempotency, I create a local operation record, serialize operations for the same account where needed, and reconcile carefully.

The workflow has retryable and terminal states, compensation rules, age-based alerts, and an operator repair path. Reconciliation compares the local source of truth with external snapshots and records every correction.

**Likely follow-up questions:**

- What happens if the remote call succeeds but the response is lost?
- Would you roll back the local account change because the remote system is unavailable?
- How do you prevent two workers from sending the same external operation?

> **Senior signal:** Use persisted workflow state and idempotency. Never promise atomic commit across your database and an unrelated SaaS API.

## How do reconciliation, audit logging, and compliance controls work together?

Audit logging records who or what changed a business object, when, from which source, the correlation and operation IDs, and the meaningful before-and-after state. It is append-only, access controlled, retained according to policy, and separate from noisy diagnostic logs.

Reconciliation independently compares authoritative records with projections or external systems at a defined cutoff. Results are classified as missing, extra, mismatched, or in-flight. Each discrepancy has an owner, remediation action, and evidence trail. Aggregate controls compare counts and monetary totals, while record-level controls locate the exact accounts.

Compliance also requires data minimization, masking, access reviews, retention and deletion policy, encryption, and tested recovery. A complete audit trail is useful only if it can be queried, protected, and connected to a production change.

**Likely follow-up questions:**

- What is the difference between an audit event and an application log?
- How do you avoid false reconciliation alerts from in-flight updates?
- Who is allowed to repair a mismatch?

> **Senior signal:** Reconciliation is an independent control, not the same code path that performed the original write.

## How do you implement optimistic concurrency and idempotency in DynamoDB with AWS SDK v2?

DynamoDB conditional expressions make the write itself enforce the invariant. For an idempotent create, I use attribute_not_exists on the key. For an update, I include the expected version in the condition and increment the version atomically. A ConditionalCheckFailedException represents a duplicate or concurrency conflict, not an infrastructure retry by default.

The Enhanced Client maps Java objects and supports extensions, but I still understand the generated condition and consistency behavior. Transactions can atomically change multiple items within DynamoDB limits, but they do not include MySQL or an external API.

Partition-key design must distribute load. A single hot billing account or tenant key can throttle even when total table capacity is available. I monitor throttles, consumed capacity, latency, and conditional failures separately.

```java
Map<String, AttributeValue> values = Map.of(
    ":expected", AttributeValue.fromN(Long.toString(expectedVersion)),
    ":next", AttributeValue.fromN(Long.toString(expectedVersion + 1)),
    ":status", AttributeValue.fromS(newStatus));

sqsSafeDynamoClient.updateItem(UpdateItemRequest.builder()
        .tableName("billing-account")
        .key(Map.of("accountId", AttributeValue.fromS(accountId)))
        .updateExpression("SET #s = :status, #v = :next")
        .conditionExpression("#v = :expected")
        .expressionAttributeNames(Map.of("#s", "status", "#v", "version"))
        .expressionAttributeValues(values)
        .build());
```

**Likely follow-up questions:**

- What does a ConditionalCheckFailedException mean?
- When do you need a strongly consistent read?
- How do you avoid a hot partition?

> **Senior signal:** Describe conditional write, version increment, conflict classification, and key distribution.

## How do optimistic locking and transactions work in MongoDB with Spring Data?

A Spring Data MongoDB document can use @Version. The version participates in the update condition, and a stale write raises an optimistic-locking failure. This is useful for whole-document aggregate updates, but application design should avoid replacing unrelated fields from an old snapshot.

Single-document updates are atomic. Multi-document transactions are available on supported replica-set or sharded deployments, but they add cost and should not replace a model that keeps strongly consistent data together. I use atomic update operators and conditional predicates where possible.

Indexes are declared and verified deliberately, write concern matches durability requirements, and document growth and unbounded arrays are avoided. A Mongo transaction still cannot atomically include MySQL, Kafka, or a third-party API.

```java
@Document("billing_account_projection")
class BillingAccountDocument {
    @Id
    private String id;

    @Version
    private Long version;

    @Indexed
    private String tenantId;

    private String status;
    private Instant updatedAt;
}
```

**Likely follow-up questions:**

- What is atomic without a MongoDB transaction?
- Why can replacing a whole stale document lose unrelated changes?
- When should data be embedded rather than referenced?

> **Senior signal:** Use document atomicity and conditional updates first; do not treat multi-document transactions as a default design.

## How do you design consistency across MySQL, DynamoDB, MongoDB, and message brokers?

I avoid pretending polyglot persistence is one transaction. One datastore owns each invariant. Other stores are projections, caches, search views, or workflow state with explicit freshness and recovery rules.

The source transaction emits an outbox event. Consumers update projections idempotently and record checkpoints or inbox entries. Each projection exposes last-updated or source-version metadata so stale data can be detected. Reconciliation and replay rebuild projections when needed.

For a multi-step business process, a saga tracks state and compensation. Compensation is a new business action, not a technical rollback of history. The design documents which reads require authoritative data and which can tolerate eventual consistency.

**Likely follow-up questions:**

- Which datastore owns the account status?
- How do you rebuild a corrupted MongoDB projection?
- What does compensation mean for a financial transaction?

> **Senior signal:** Assign one owner per invariant and make projection lag, replay, and reconciliation explicit.

## How do you integrate safely with Zuora or another billing SDK or REST platform?

I place an anti-corruption adapter between the domain and vendor contract. The adapter maps our commands and results, normalizes errors, handles authentication and pagination, records vendor request IDs, and prevents SDK models from leaking into the service core.

I verify the platform's idempotency, rate limits, timeout semantics, webhook signature validation, retry behavior, and API version policy. Webhooks are authenticated, deduplicated, ordered by account or version where necessary, and reconciled because webhooks can be delayed or missing.

Contract tests use a sandbox or mock server, while a small set of controlled live-environment tests verifies credentials and real protocol behavior. Feature flags and canary deployment limit blast radius. Vendor outages move operations into a persisted retry or manual-review state rather than losing them.

**Likely follow-up questions:**

- How do you verify a webhook signature?
- What if the SDK retries internally and your code also retries?
- How do you test a vendor API without creating real charges?

> **Senior signal:** Use an adapter, understand vendor idempotency and rate limits, validate webhooks, and provide reconciliation and operational repair.

SECTION 09 \| QUESTIONS 86-92
