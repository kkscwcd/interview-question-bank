---
title: Querying, Joins & Data Modeling
order: 3
---

## Write SQL to return the latest status for each billing account.

A window function is clear and portable. ROW_NUMBER partitions events by account and orders each partition by event time plus a unique tie-breaker. Filtering row number 1 returns one deterministic latest row per account.

I confirm whether latest means event creation time, effective business time, or database commit sequence. If late events can arrive, event time alone may not represent the authoritative state. The production table needs an index beginning with account_id and the ordering columns, and the query should filter tenant or date range where possible.

For repeated reads, maintaining current state in the account table may be more efficient while retaining the event history for audit.

```sql
WITH ranked AS (
    SELECT e.account_id,
    e.status,
    e.effective_at,
    e.id,
    ROW_NUMBER() OVER (
        PARTITION BY e.account_id
        ORDER BY e.effective_at DESC, e.id DESC
    ) AS rn
    FROM billing_account_event e
    WHERE e.tenant_id = :tenant_id
)
SELECT account_id, status, effective_at
FROM ranked
WHERE rn = 1;

CREATE INDEX idx_account_event_latest
  ON billing_account_event (tenant_id, account_id, effective_at DESC, id DESC);
```

**Likely follow-up questions:**

- Why add id as a tie-breaker?
- How do late-arriving events change the definition of latest?
- Would DISTINCT ON be an option in PostgreSQL?

> **Senior signal:** Clarify business time versus processing time. SQL correctness depends on the semantic definition of latest.

## How do you detect duplicate events and reconcile two systems with SQL?

For duplicates, I group by the stable event or idempotency key and look for counts greater than one. Before deleting anything, I define the canonical row, verify references, and preserve audit evidence. Prevention is a unique constraint, not a periodic cleanup query.

For reconciliation, I full-join or union the source snapshots and classify missing, extra, and mismatched records. I compare normalized values and record the reconciliation run, cutoff time, source versions, and remediation outcome. The process must account for expected replication or processing delay so it does not alert on data still in flight.

In MySQL, which lacks a direct FULL OUTER JOIN, I combine left joins in both directions or reconcile through a staging table.

```sql
-- Detect duplicate event identities
SELECT tenant_id, event_id, COUNT(*) AS copies
FROM processed_event
GROUP BY tenant_id, event_id
HAVING COUNT(*) > 1;

-- PostgreSQL-style reconciliation
SELECT COALESCE(l.account_id, r.account_id) AS account_id,
  l.status AS local_status,
  r.status AS remote_status,
  CASE
  WHEN l.account_id IS NULL THEN 'MISSING_LOCAL'
  WHEN r.account_id IS NULL THEN 'MISSING_REMOTE'
  WHEN l.status IS DISTINCT FROM r.status THEN 'MISMATCH'
  ELSE 'MATCH'
  END AS result
FROM local_snapshot l
FULL OUTER JOIN remote_snapshot r USING (account_id)
WHERE l.account_id IS NULL
  OR r.account_id IS NULL
  OR l.status IS DISTINCT FROM r.status;
```

**Likely follow-up questions:**

- Why is SELECT then INSERT insufficient duplicate protection?
- How do you account for records still in transit?
- How would you implement the full comparison in MySQL?

> **Senior signal:** Reconciliation needs a cutoff, classification, audit trail, and remediation workflow - not only a mismatch query.

## What is the logical processing order of a SELECT query, and why does it matter?

A useful logical order is FROM and JOIN, WHERE, GROUP BY, HAVING, SELECT, DISTINCT, ORDER BY, then row limiting such as OFFSET/FETCH or LIMIT. The optimizer is free to execute an equivalent physical plan in a different order, but logical order explains visibility and semantics.

For example, a SELECT alias is generally not available to WHERE because filtering logically occurs earlier, while many databases permit the alias in ORDER BY. Filtering before grouping reduces input rows; filtering aggregates belongs in HAVING. Always use ORDER BY when deterministic row order is required.

```sql
SELECT department_id, AVG(salary) AS avg_salary
FROM employee
WHERE status = 'ACTIVE'
GROUP BY department_id
HAVING AVG(salary) > 100000
ORDER BY avg_salary DESC;
```

> **Senior signal:** Separate logical semantics from the optimizer's physical plan and use EXPLAIN to see the actual execution strategy.

> **Common trap:** Assuming written clause order is execution order or relying on natural row order without ORDER BY.

## Explain INNER, LEFT, RIGHT, FULL, CROSS, and self joins with common correctness traps.

INNER JOIN returns matching row combinations. LEFT JOIN retains every left row and supplies NULLs for missing right matches. RIGHT JOIN is the mirrored form and is often rewritten as LEFT JOIN for readability. FULL JOIN retains unmatched rows from both sides. CROSS JOIN forms the Cartesian product. A self join relates rows within one table through aliases.

Join cardinality is determined by key uniqueness and predicates. Joining one-to-many tables multiplies parent rows, and joining two child tables can create a many-to-many explosion. A filter on the nullable side in WHERE can accidentally turn an outer join into an inner join; place match-specific predicates in ON when unmatched rows must remain.

```sql
SELECT c.id, c.name, o.id AS order_id
FROM customer c
LEFT JOIN orders o
  ON o.customer_id = c.id
  AND o.status = 'OPEN';
```

> **Senior signal:** Estimate expected cardinality before running the query and verify uniqueness constraints that support the assumed relationship.

> **Common trap:** Adding DISTINCT to hide duplicate rows caused by an incorrect or incomplete join predicate.

## How does SQL NULL and three-valued logic affect predicates and aggregates?

NULL represents missing or unknown information, not an empty string or zero. Comparisons such as column = NULL yield UNKNOWN, so use IS NULL or IS NOT NULL. WHERE retains only TRUE rows; FALSE and UNKNOWN are filtered. NOT IN can therefore produce surprising empty results when the subquery contains NULL.

COUNT(\*) counts rows, while COUNT(column) ignores NULL values. Most aggregates ignore NULL inputs, but a group containing no non-null values may produce NULL. Use COALESCE only when replacing unknown with a specific business default is semantically correct.

```sql
SELECT customer_id
FROM customer
WHERE deleted_at IS NULL
  AND status <> 'BLOCKED';

-- Prefer NOT EXISTS for null-safe anti-join semantics.
SELECT c.id
FROM customer c
WHERE NOT EXISTS (
    SELECT 1 FROM blocked_customer b WHERE b.customer_id = c.id
);
```

> **Senior signal:** State whether NULL means unknown, not applicable, not supplied, or not yet computed; different meanings may deserve separate columns or states.

> **Common trap:** Using = NULL, treating NULL as a value, or using NOT IN without considering nullability.

## WHERE versus HAVING: when does each apply?

WHERE filters individual input rows before grouping. HAVING filters groups after aggregation and can reference aggregate expressions. Prefer WHERE for non-aggregate predicates because it reduces rows earlier and expresses intent clearly.

Some databases allow HAVING without GROUP BY, treating the entire result as one group, but portability varies. Repeating an aggregate expression in HAVING is standard even if the SELECT alias is not accepted there by every database.

```sql
SELECT customer_id, SUM(total_amount) AS lifetime_value
FROM orders
WHERE status = 'COMPLETED'
GROUP BY customer_id
HAVING SUM(total_amount) >= 10000;
```

> **Senior signal:** Push safe row predicates to WHERE but do not move conditions that depend on aggregate results or change outer-join semantics.

> **Common trap:** Putting every predicate in HAVING because the query contains GROUP BY.

## What GROUP BY and aggregate-function rules should a senior engineer know?

GROUP BY partitions rows by expressions, then aggregate functions produce one result per group. Every selected expression should be aggregated or functionally determined by the group keys according to the database's rules. COUNT, SUM, AVG, MIN, and MAX have different NULL and type behavior; integer sums may overflow or widen depending on the engine.

Grouping large row sets can use hash or sort aggregation and may spill to disk. Pre-filter rows, select only needed columns, and index or partition to reduce scanned data. GROUPING SETS, ROLLUP, and CUBE can compute multiple aggregation levels in one statement where supported.

> **Senior signal:** Discuss input cardinality, group cardinality, memory, spills, and deterministic treatment of non-grouped columns.

> **Common trap:** Selecting an arbitrary non-grouped column from a group because one database mode happens to allow it.

## EXISTS, IN, JOIN, or correlated subquery: how do you choose?

Use EXISTS for a semi-join when only existence matters; it avoids multiplying outer rows and can stop after a match. NOT EXISTS expresses an anti-join with safer NULL behavior than NOT IN. IN is clear for a fixed small list or a subquery with understood NULL semantics. JOIN is appropriate when columns from both sides are needed or multiplicity is intentional.

A correlated subquery references the outer row. Optimizers can often transform it into a join, but not always; per-row execution can be expensive. Compare plans and cardinality rather than applying a universal rewrite rule.

```sql
SELECT c.id, c.name
FROM customer c
WHERE EXISTS (
    SELECT 1
    FROM orders o
    WHERE o.customer_id = c.id
    AND o.created_at >= ?
);
```

> **Senior signal:** Express the relational intent - semi-join, anti-join, or row multiplication - before discussing syntax or presumed speed.

> **Common trap:** Using JOIN plus DISTINCT when only existence is needed, or claiming correlated subqueries are always slow.

## What are common table expressions, and when are recursive CTEs useful?

A common table expression names a query block for use in a statement, improving decomposition and enabling recursion. Whether a non-recursive CTE is inlined or materialized is database- and version-specific, so it is not automatically a performance optimization or barrier.

A recursive CTE has an anchor query and a recursive member joined with UNION ALL until no new rows are produced. It can traverse hierarchies, dependency graphs, or generate sequences. Add cycle prevention, depth bounds, and indexes on relationship columns for production use.

```sql
WITH RECURSIVE org AS (
    SELECT id, manager_id, name, 0 AS depth
    FROM employee
    WHERE id = ?

    UNION ALL

    SELECT e.id, e.manager_id, e.name, o.depth + 1
    FROM employee e
    JOIN org o ON e.manager_id = o.id
    WHERE o.depth < 20
)
SELECT * FROM org;
```

> **Senior signal:** Discuss cycle detection, maximum depth, duplicate semantics, and optimizer-specific materialization behavior.

> **Common trap:** Using UNION instead of UNION ALL without understanding the deduplication cost, or allowing cyclic data to recurse indefinitely.

## UNION versus UNION ALL: what is the semantic and performance difference?

UNION combines compatible result sets and removes duplicate rows. UNION ALL concatenates results without deduplication. Duplicate removal usually requires a sort or hash and can consume significant memory or spill to disk.

Use UNION ALL when sources are known disjoint or duplicates are valid. Use UNION only when set semantics require deduplication. Column names normally come from the first branch, and corresponding columns must have compatible types.

> **Senior signal:** State the duplicate policy explicitly and inspect whether each branch can be filtered or aggregated before combination.

> **Common trap:** Using UNION by default because it looks safer, then paying for unnecessary global deduplication.

## What are window functions, and how do they differ from GROUP BY?

Window functions compute across related rows while retaining one output row per input row. The OVER clause defines partitioning, ordering, and an optional frame. Ranking functions include ROW_NUMBER, RANK, and DENSE_RANK; analytic functions include LAG, LEAD, FIRST_VALUE, and aggregates used over a window.

GROUP BY collapses each group into one row. A windowed SUM can provide a group total or running total beside every detail row. Default frames can surprise LAST_VALUE and running aggregates, so specify ROWS or another frame when the intended range is precise.

```sql
SELECT customer_id,
  order_id,
  total_amount,
  SUM(total_amount) OVER (
    PARTITION BY customer_id
    ORDER BY created_at, order_id
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
) AS running_total
FROM orders;
```

> **Senior signal:** Explain partition, order, peer rows, and frame; do not say OVER merely avoids GROUP BY.

> **Common trap:** Using LAST_VALUE with the default frame and expecting the last row of the whole partition.

## How do you return the top N rows per group deterministically?

Rank rows inside each group with ROW_NUMBER, RANK, or DENSE_RANK, then filter in an outer query. ROW_NUMBER returns exactly N rows per group when enough rows exist, using tie-breakers to choose among equal values. RANK or DENSE_RANK preserves ties and can return more than N rows.

The ORDER BY inside the window must include a stable unique tie-breaker if repeatable results matter. An index beginning with partition and order columns may reduce work, but the optimizer and data distribution determine the plan.

```sql
WITH ranked AS (
    SELECT e.*,
    ROW_NUMBER() OVER (
        PARTITION BY department_id
        ORDER BY salary DESC, employee_id
    ) AS rn
    FROM employee e
)
SELECT *
FROM ranked
WHERE rn <= 3;
```

> **Senior signal:** Choose tie semantics deliberately and explain how the index order aligns with partition and ranking order.

> **Common trap:** Using a global LIMIT or omitting a tie-breaker and receiving unstable winners.

## How do you identify and remove duplicate rows safely?

First define the business key and which row should survive. GROUP BY with HAVING COUNT(\*) \> 1 identifies duplicate keys. A window function can rank rows by recency, completeness, or trusted source so later rows can be deleted or archived.

Perform cleanup inside a controlled transaction, preview affected identifiers, back up or audit the changes, and add a unique constraint afterward to prevent recurrence. Concurrent writers must be stopped, serialized, or handled with a constraint-aware migration.

```sql
WITH ranked AS (
    SELECT id,
    ROW_NUMBER() OVER (
        PARTITION BY tenant_id, email
        ORDER BY updated_at DESC, id DESC
    ) AS rn
    FROM customer
)
DELETE FROM customer
WHERE id IN (SELECT id FROM ranked WHERE rn > 1);
```

> **Senior signal:** Define survivor rules, foreign-key impact, auditing, batching, and the preventive unique constraint.

> **Common trap:** Running DELETE based only on a duplicate count without preserving the correct row or checking references.

## DELETE, TRUNCATE, and DROP: how do they differ?

DELETE removes selected rows and supports a WHERE clause. It participates in normal row-level logging, triggers, constraints, and transaction behavior according to the database. TRUNCATE removes all rows through a bulk operation, usually with different locking, logging, identity, trigger, and rollback behavior. DROP removes the database object definition and dependent objects according to cascade rules.

Exact transactional and identity-reset semantics vary significantly by engine. Treat TRUNCATE and DROP as administrative operations requiring permissions, dependency review, backup, and change controls.

> **Senior signal:** Call out database-specific behavior instead of memorizing one vendor's rollback or trigger rules as universal SQL.

> **Common trap:** Saying TRUNCATE can never be rolled back or always resets identity across every database.

## Explain normalization and when denormalization is justified.

Normalization decomposes data so each fact is represented consistently and update anomalies are reduced. First normal form concerns atomic relational values; higher normal forms address dependencies on keys and other attributes. In practice, enforce clear keys, avoid repeating groups, and keep independently changing facts in independently constrained tables.

Denormalization duplicates or precomputes data to improve read performance, availability, or historical accuracy. It is justified when a measured query or distribution requirement outweighs write complexity. Define the authoritative source, update mechanism, staleness budget, reconciliation, and failure recovery before adding copies.

> **Senior signal:** Frame normalization as integrity and ownership, then quantify the read gain and consistency cost of denormalization.

> **Common trap:** Calling every join a normalization problem or duplicating data without a repair path.

## Primary key, unique key, foreign key, natural key, surrogate key, and check constraint: what role does each play?

A primary key is the chosen row identifier and is unique and non-null. A unique constraint enforces another candidate key, with NULL behavior varying by database. A foreign key enforces referential integrity to a candidate key. A natural key comes from the domain; a surrogate key is system-generated. A check constraint enforces row-level predicates.

Use a surrogate key for stable internal references when natural keys are large or mutable, but still enforce the real business key with a unique constraint. Constraints are concurrency-safe data integrity mechanisms; application pre-checks alone are vulnerable to races.

```sql
CREATE TABLE customer (
    customer_id BIGINT PRIMARY KEY,
    tenant_id BIGINT NOT NULL,
    email VARCHAR(320) NOT NULL,
    status VARCHAR(20) NOT NULL,
    CONSTRAINT uq_customer_email UNIQUE (tenant_id, email),
    CONSTRAINT ck_customer_status
    CHECK (status IN ('ACTIVE', 'BLOCKED', 'CLOSED'))
);
```

> **Senior signal:** Explain key stability, constraint naming, indexing implications, cascade policy, and how to surface violations to callers.

> **Common trap:** Using a surrogate key as the only constraint and allowing duplicate business records.

## How do data types affect correctness, storage, and query performance?

Choose the narrowest type that correctly represents the domain, not simply the smallest byte count. Use exact decimal types for money when decimal semantics are required; floating point is approximate. Distinguish character length and encoding, use database-native date/time types, and understand whether timestamp columns carry an offset, a time zone, or neither.

Type mismatches can force implicit casts that prevent index use or change comparison semantics. Large text, JSON, arrays, and binary values can be valuable but should not replace relational constraints for frequently queried structured attributes. Validate length and range in the database as well as the application.

> **Senior signal:** Discuss precision/scale, UTC instants versus local schedules, collations, case sensitivity, and migration compatibility.

> **Common trap:** Storing money as float, dates as formatted strings, or every evolving attribute in one unvalidated JSON column.
