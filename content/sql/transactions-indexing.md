---
title: Transactions, Indexing & Performance
order: 4
---

## Explain transaction isolation and MVCC for MySQL or PostgreSQL.

Isolation controls which concurrent changes a transaction can observe and which anomalies are prevented. Read committed prevents dirty reads but allows a later statement to see newly committed data. Repeatable read provides a stable snapshot for repeated reads, though exact locking and phantom behavior differs by database. Serializable gives the strongest behavior but can reduce concurrency and requires retries for serialization failures.

MVCC lets readers see a snapshot without blocking ordinary writers by keeping row versions. It does not mean all races disappear. Read-modify-write still needs optimistic versioning, a locking statement, an atomic SQL update, or serializable logic.

I choose isolation for the invariant rather than globally selecting the strongest level. I keep transactions short, avoid user or network waits, and retry recognized deadlock or serialization failures at a well-defined boundary.

**Likely follow-up questions:**

- What anomalies are possible at read committed?
- How does MySQL repeatable read differ from PostgreSQL repeatable read?
- Why can MVCC still allow a lost update?

> **Senior signal:** A good answer acknowledges vendor differences and explains the exact invariant that needs protection.

## Why is keyset pagination better than large OFFSET pagination?

OFFSET pagination asks the database to locate and discard all preceding rows, so performance degrades as the offset grows. Concurrent inserts and deletes can also cause duplicates or skipped rows between pages.

Keyset pagination uses the last seen sort values in a WHERE condition, for example created_at \< ? or the lexicographic pair (created_at, id). With a matching composite index, the database can seek directly to the next rows. The ordering must be stable and unique, so I add the primary key as a tie-breaker.

OFFSET remains convenient for small admin lists or random page access. Keyset is better for feeds, batch processing, reconciliation, and large operational tables.

```sql
SELECT id, account_id, created_at, status
FROM account_event
WHERE (created_at, id) < (:last_created_at, :last_id)
ORDER BY created_at DESC, id DESC
LIMIT :page_size;

-- Supporting index
CREATE INDEX idx_event_created_id
  ON account_event (created_at DESC, id DESC);
```

**Likely follow-up questions:**

- Why must the ordering include a unique tie-breaker?
- Can keyset pagination jump directly to page 500?
- What happens when a sort column is nullable?

> **Senior signal:** Connect the predicate to a matching composite index and stable ordering.

**In more depth:**

OFFSET/FETCH is simple and supports jumping to an arbitrary page, but the database may still scan or sort all skipped rows. As the offset grows, latency and work often increase. Concurrent inserts or deletes can also create duplicates or gaps between pages.

Keyset pagination uses the last seen ordered key as the next-page boundary. With a matching index it performs stable range scans and scales better for deep navigation, but it requires a deterministic unique ordering and does not naturally jump to page 500. Encode all order columns, including direction and tie-breaker, in the cursor.

```sql
SELECT order_id, created_at, total_amount
FROM orders
WHERE (created_at, order_id) < (?, ?)
ORDER BY created_at DESC, order_id DESC
FETCH FIRST 50 ROWS ONLY;
```

> **Senior signal:** Explain cursor stability, nullable sort columns, changing filters, authorization, and opaque signed cursor design.

> **Common trap:** Using created_at alone as a cursor when many rows share the same timestamp.

## How do you design indexes and read an execution plan?

I design an index from the query: equality predicates first, then range or ordering columns, while considering selectivity and the leftmost-prefix behavior. A composite index should support the actual WHERE, JOIN, and ORDER BY pattern; several single-column indexes are not always equivalent.

I use EXPLAIN and, where safe, EXPLAIN ANALYZE to inspect access method, estimated versus actual rows, join order, sort or temporary work, and index usage. Bad estimates can indicate stale statistics or correlated columns. I measure total query latency and rows examined, not just whether an index appears in the plan.

Every index has a write, storage, cache, and maintenance cost. I remove redundant indexes carefully and verify production-like data distributions because a plan on a tiny development table is misleading.

**Likely follow-up questions:**

- Why may an index not be used for a low-selectivity column?
- What is a covering index?
- How does column order affect a composite index?

> **Senior signal:** Start from the query and data distribution. Do not recommend indexing every filter column.

**In more depth:**

Start from the operators that produce rows and follow data flow through scans, joins, sorts, aggregates, and limits. Compare estimated rows with actual rows when an execution-capable explain is safe. Large estimate errors can cause poor join order or algorithm choices. Inspect loops, rows removed by filters, memory, spills, buffer reads, temporary I/O, and time spent at each node.

The highest estimated cost is not always the runtime bottleneck, and inclusive timing can double-count child work. Parameter values, cache state, concurrency, statistics, and prepared-plan behavior affect results. Capture the query, schema, indexes, statistics, bind values or distributions, and database version for reproducible diagnosis.

> **Senior signal:** Locate the first major cardinality error or unexpected data expansion, then fix the model, predicate, statistics, or index that causes it.

> **Common trap:** Reading only the final cost number or running EXPLAIN ANALYZE on a destructive statement without protection.

## How do database deadlocks happen, and how do you handle them?

A deadlock occurs when transactions hold resources and wait on each other in a cycle. A common cause is updating the same account rows in different orders. The database detects the cycle and aborts one transaction.

I prevent deadlocks by accessing rows in a consistent order, keeping transactions short, using appropriate indexes so fewer rows are locked, avoiding remote calls inside transactions, and reducing unnecessary lock scope. I collect database deadlock details and application traces to identify the statements and order.

The aborted transaction can be retried if the entire use case is idempotent and the retry starts a new transaction. The retry is bounded and uses jitter. A deadlock is not fixed by simply increasing a timeout.

**Likely follow-up questions:**

- What is the difference between deadlock and lock timeout?
- Which transaction should be retried?
- How can a missing index increase deadlock risk?

> **Senior signal:** Include consistent ordering, short transactions, plan quality, database evidence, and safe full-transaction retry.

## What production differences matter among MySQL, Aurora MySQL, and PostgreSQL, and how do you size the connection pool?

Aurora MySQL is MySQL-compatible but has managed cluster endpoints, failover behavior, distributed storage, reader replicas, and operational characteristics that must be tested. Applications should use the correct writer or reader endpoint, tolerate connection breaks during failover, avoid assuming read-after-write from a lagging reader, and validate supported engine features and DDL behavior.

PostgreSQL and MySQL differ in default isolation, SQL syntax, locking details, index types, JSON capabilities, and execution plans. I never claim a query is portable without testing the target engine.

The connection pool is a scarce-capacity control. I size it from database capacity, service replica count, transaction duration, and expected concurrency. One hundred pods with fifty connections each can overwhelm the database even if each service looks reasonable. I set acquisition timeout, leak detection or diagnostics, max lifetime below infrastructure limits, and monitor active, idle, wait, and timeout metrics.

**Likely follow-up questions:**

- Can an Aurora reader immediately return a write made to the writer?
- What happens to pooled connections during failover?
- Why is a larger pool sometimes slower?

> **Senior signal:** Discuss topology, consistency, failover, vendor behavior, and fleet-wide connection math.

## How do you execute a zero- or low-downtime schema migration?

I use an expand-migrate-contract sequence. First, expand with a backward-compatible change such as a nullable column, new table, or new index. Deploy code that can read old and new forms and, where necessary, dual-write. Backfill existing data in small restartable batches with throttling and metrics. Validate counts, nulls, constraints, and business reconciliation. Then switch reads, enforce the new constraint, stop old writes, and remove old structures in a later release.

I review lock behavior and table size before DDL, use the database's online capabilities where supported, and avoid adding a populated non-null column with a risky full-table rewrite in one production step. Every migration has prechecks, expected duration, monitoring, abort criteria, and rollback or forward-fix plan.

Flyway or Liquibase versions the migration, but the tool does not make unsafe SQL safe. Entity code and schema are deployed in a compatible order across rolling instances.

```sql
-- Release 1: expand
ALTER TABLE billing_account ADD COLUMN external_status VARCHAR(32) NULL;
CREATE INDEX idx_billing_account_external_status
  ON billing_account (external_status);

-- Backfill in bounded key ranges from an application or migration job
UPDATE billing_account
SET external_status = CASE WHEN active = 1 THEN 'ACTIVE' ELSE 'INACTIVE' END
WHERE id > :last_id
  AND id <= :next_id
  AND external_status IS NULL;

-- Later release after validation and compatible rollout
ALTER TABLE billing_account
  MODIFY external_status VARCHAR(32) NOT NULL;
```

**Likely follow-up questions:**

- Why should destructive cleanup be in a later release?
- How do you backfill without creating replication lag or lock pressure?
- What should happen if old and new application versions run together?

> **Senior signal:** Say expand, compatible code, restartable backfill, validation, contract, and rollback. This exact sequence is expected in senior interviews.

SECTION 07 \| QUESTIONS 63-77

## Explain ACID using a money-transfer example.

Atomicity means debit and credit commit together or neither becomes visible. Consistency means declared constraints and business invariants hold before and after the transaction. Isolation defines which intermediate or concurrent effects other transactions can observe. Durability means a committed outcome survives the failures covered by the database's configured persistence guarantees.

ACID does not automatically enforce every business rule. The transaction must issue correct statements, lock or validate the relevant data, and use constraints. Durability also depends on replication, fsync, storage, and acknowledgement configuration; a commit response is interpreted according to the chosen database and topology guarantees.

> **Senior signal:** Name the exact invariant - for example, total balance conservation and no account below its limit - and show how the database serializes or validates competing transfers.

> **Common trap:** Defining consistency as all replicas immediately having the same value or assuming a transaction makes incorrect business logic correct.

## What anomalies do transaction isolation levels address?

The SQL model commonly discusses dirty reads, non-repeatable reads, phantom reads, and serialization anomalies. Read Uncommitted offers the weakest guarantees, though some databases implement it as Read Committed. Read Committed typically gives each statement a committed snapshot. Repeatable Read gives a stable transaction view in many engines, but exact phantom and write-skew behavior varies. Serializable aims to produce an outcome equivalent to some serial execution and may block or abort transactions.

Higher isolation is not free. It can increase locking, version retention, conflict detection, retries, and latency. Select the lowest level that preserves the specific invariant, then handle deadlock or serialization retries with bounded backoff and idempotent operations.

> **Senior signal:** Describe a concrete anomaly such as write skew and explain whether the target database prevents it at each level.

> **Common trap:** Memorizing a generic isolation table and assuming every database implements each row identically.

## What is MVCC, and why can reads and writes proceed concurrently?

Multi-Version Concurrency Control stores or reconstructs multiple row versions so a statement or transaction can read a consistent snapshot while other transactions create newer versions. Readers usually do not block ordinary writers, and writers do not overwrite data still needed by active snapshots. Visibility is determined from transaction metadata and the snapshot rules.

Old versions must eventually be reclaimed, so long-running transactions can delay cleanup, increase storage, and degrade index or table efficiency. MVCC does not eliminate write-write conflicts, explicit locks, or serialization anomalies. Monitor transaction age, vacuum or purge health, version-store pressure, and replica lag according to the engine.

> **Senior signal:** Explain snapshot creation, row-version cleanup, and why a long idle transaction can become an operational incident.

> **Common trap:** Saying MVCC means no locks or that every query always sees the latest committed row.

## How do row locks, table locks, predicate locks, and database deadlocks arise?

Databases acquire locks or equivalent conflict markers to protect rows, keys, tables, schemas, and predicates. SELECT FOR UPDATE commonly locks selected rows for an upcoming change. Foreign-key checks, index changes, DDL, and range protection can create less obvious lock dependencies. A deadlock occurs when transactions wait in a cycle; the database detects it and aborts a victim.

Prevent deadlocks with a consistent access order, short transactions, appropriate indexes so fewer rows are touched, and no user interaction or remote calls while locks are held. Treat deadlock errors as expected transient failures and retry the entire transaction only when the operation is safe and bounded.

```sql
-- Lock accounts in deterministic order before changing balances.
SELECT account_id, balance
FROM account
WHERE account_id IN (?, ?)
ORDER BY account_id
  FOR UPDATE;
```

> **Senior signal:** Use lock-wait graphs, blocked-session views, transaction text, and access order to diagnose the full cycle.

> **Common trap:** Retrying only the failed statement instead of the whole rolled-back transaction, or assuming row locks cannot deadlock.

## Optimistic versus pessimistic locking: when do you use each?

Optimistic locking reads a version and updates only if that version is unchanged. It works well when conflicts are rare and transactions should not hold locks during user think time or remote work. On conflict, the application reloads, rejects, merges, or retries according to business semantics.

Pessimistic locking acquires a database lock before modification. It is appropriate when conflicts are frequent, the critical section is short, and the database transaction can hold all required resources. It reduces retries but increases blocking and deadlock risk.

```sql
UPDATE customer
SET credit_limit = ?, version = version + 1
WHERE customer_id = ?
  AND version = ?;

-- Affected row count of 0 means the version changed or row disappeared.
```

> **Senior signal:** Define conflict frequency, retry cost, lock duration, user experience, and whether automatic merge would violate an invariant.

> **Common trap:** Retrying an optimistic conflict indefinitely or holding a pessimistic lock across an HTTP call.

## How does a B-tree index work, and what are its read and write trade-offs?

A B-tree-style index stores ordered keys in balanced pages and maps them to rows or row identifiers. It supports equality, range predicates, ordered scans, prefix matching under suitable collation rules, and sometimes index-only access. Tree height is small, so lookup is logarithmic in index entries with page and cache effects dominating in practice.

Indexes consume storage and memory, slow inserts, updates, and deletes, and add maintenance work such as page splits, vacuuming, or reorganization. Indexing every column can reduce write throughput and confuse planning. Design indexes from important query shapes, selectivity, ordering, join keys, and workload frequency.

> **Senior signal:** Discuss clustered versus secondary layout, cache residency, leaf-page scans, and the write amplification of additional indexes.

> **Common trap:** Claiming an index always makes a query faster or ignoring the cost paid by every write.

## How do composite indexes and the leftmost-prefix principle affect query design?

A composite index is ordered lexicographically by its key columns. Predicates on leading columns usually provide the strongest ability to seek a narrow range; after an unconstrained range column, later columns may help filtering or covering but often cannot further narrow the initial range in the same way. Modern optimizers may use skip scans or other strategies, so inspect the actual plan.

Choose column order from equality predicates, range predicates, ordering, selectivity, and common query families - not simply most selective first. One index on (tenant_id, status, created_at) is not automatically equivalent to separate indexes or every permutation.

```sql
CREATE INDEX ix_orders_tenant_status_created
  ON orders (tenant_id, status, created_at DESC, order_id DESC);

SELECT order_id, created_at
FROM orders
WHERE tenant_id = ?
  AND status = ?
  AND created_at < ?
ORDER BY created_at DESC, order_id DESC
FETCH FIRST 50 ROWS ONLY;
```

> **Senior signal:** Map each key column to equality, range, order, join, or covering purpose and verify write cost and plan stability.

> **Common trap:** Creating one very wide index for every possible predicate or applying leftmost-prefix rules as an absolute across all engines.

## What are covering, included-column, partial, filtered, and expression indexes?

A covering index contains all columns needed for a query so the engine may avoid fetching the base row, subject to visibility and storage rules. Some databases distinguish key columns from included non-key columns. A partial or filtered index stores only rows matching a predicate. An expression or function-based index stores a computed value such as lower(email).

These features are database-specific and improve targeted workloads at the cost of additional storage, writes, and operational complexity. Query predicates must match the indexed expression or filter closely enough for the optimizer to prove applicability. Keep business uniqueness in a true constraint where possible.

```sql
-- Syntax and support vary by database.
CREATE INDEX ix_active_customer_email
  ON customer (LOWER(email))
WHERE status = 'ACTIVE';
```

> **Senior signal:** Explain why the index is selective, how the query matches it, and how data outside the filter is validated.

> **Common trap:** Assuming a function on a column can use the ordinary column index or that included columns are free.

## Why might the optimizer choose a full scan even when an index exists?

A full scan may be cheaper when a predicate returns a large portion of the table, the table is small, data is well cached, the index is poorly clustered, or random row lookups would cost more than sequential reading. Other causes include stale statistics, implicit casts, functions on indexed columns, leading wildcard patterns, incompatible collation, missing leading composite keys, parameter-sensitive plans, and inaccurate cardinality estimates.

Do not force an index before understanding the estimate and actual row counts. Refresh statistics, correct data types and predicates, simplify expressions, create an appropriate index, or restructure the query. Hints are a last resort with a plan for data growth and version changes.

> **Senior signal:** Compare estimated versus actual cardinality and identify whether the problem is access path, join order, memory, or stale statistics.

> **Common trap:** Treating a sequential scan as inherently bad or adding an index without measuring selectivity and lookup cost.

## How do prepared statements prevent SQL injection, and what can still go wrong?

Prepared statements separate SQL structure from parameter values, so user input is bound as data rather than parsed as executable SQL. They are the primary defense for values and also improve type handling. Stored procedures are safe only when they avoid dynamic string concatenation or correctly parameterize it.

Placeholders cannot usually represent identifiers or arbitrary ORDER BY fragments. For dynamic columns, directions, or table choices, map a trusted application enum to a small allow-listed SQL fragment. Least-privilege database accounts, validation, logging controls, and secret handling provide additional defense.

```java
// Java/JDBC
String sql = "SELECT customer_id, name FROM customer WHERE email = ?";
try (PreparedStatement ps = connection.prepareStatement(sql)) {
    ps.setString(1, email);
    try (ResultSet rs = ps.executeQuery()) {
        // map rows
    }
}
```

> **Senior signal:** Separate value parameters from SQL identifiers and discuss least privilege, error leakage, and safe dynamic-query builders.

> **Common trap:** Escaping quotes manually or concatenating a user-provided sort column into SQL.

## How do connection pools, JDBC batching, fetch size, and the N+1 problem affect backend performance?

A connection pool amortizes connection setup and limits concurrent database work. Pool size should reflect database capacity, query latency, application instances, and transaction duration; a larger pool can increase queueing and lock contention. Always close connections promptly so they return to the pool, set acquisition and statement timeouts, and monitor active, idle, wait, and leak metrics.

Batching reduces round trips for repeated statements, but transaction size, generated keys, error handling, and driver behavior matter. Fetch size controls how rows are transferred and can prevent loading huge results at once. N+1 occurs when one query loads parents and then one query per parent loads children; solve it with an appropriate join, batch fetch, projection, or second query, while avoiding Cartesian explosion.

> **Senior signal:** Balance application concurrency with database service time and prove query count, row count, payload, and pool wait under load.

> **Common trap:** Setting pool size equal to request threads or replacing N+1 with one enormous join that duplicates megabytes of parent data.

## Partitioning, replication, and sharding: what problem does each solve?

Partitioning divides one logical table inside a database by range, list, hash, or another rule. It can improve pruning, lifecycle operations, and maintenance but does not automatically speed every query. Replication copies data to other nodes for availability, read scaling, or recovery, introducing lag and failover semantics. Sharding distributes different data subsets across independent database nodes and changes transaction, query, and operational complexity.

Choose a partition or shard key from access locality, growth, tenant isolation, and hotspot risk. Design global uniqueness, cross-shard queries, rebalancing, backups, schema changes, and failure handling before adopting distribution. Read replicas require an explicit consistency policy for read-after-write behavior.

> **Senior signal:** Explain the operational problem being solved and the new consistency, routing, migration, and observability obligations.

> **Common trap:** Using sharding as the first response to a slow query or sending correctness-sensitive reads to a lagging replica.

## Design an idempotent order-creation transaction that must also publish an event.

Accept a stable idempotency key scoped to the caller and operation. Inside one database transaction, insert an idempotency or command record under a unique constraint, validate inventory or credit with locking or version checks, create the order, and insert an outbox row containing the event payload and stable event identifier. If the key already exists, return the stored result rather than repeating side effects.

A separate publisher reads committed outbox rows and sends them to the broker, then marks progress. Publication is at least once, so consumers deduplicate by event identifier or use an inbox constraint. The database transaction protects local state plus the publication intent; it does not make the database and broker one atomic resource. Monitor outbox age, retry count, poison events, and reconciliation.

```sql
BEGIN;

INSERT INTO idempotency_key(key, operation, status)
VALUES (?, 'CREATE_ORDER', 'STARTED'); -- unique key

INSERT INTO orders(order_id, customer_id, status, total_amount)
VALUES (?, ?, 'CREATED', ?);

INSERT INTO outbox(event_id, aggregate_id, event_type, payload, created_at)
VALUES (?, ?, 'OrderCreated', ?, CURRENT_TIMESTAMP);

UPDATE idempotency_key
SET status = 'COMPLETED', resource_id = ?
WHERE key = ?;

COMMIT;
```

> **Senior signal:** Cover unique constraints, concurrent duplicate requests, event ordering, consumer idempotency, retention, replay, and reconciliation.

> **Common trap:** Saving the order, publishing directly to a broker, and assuming a method-level transaction makes both systems atomic.
