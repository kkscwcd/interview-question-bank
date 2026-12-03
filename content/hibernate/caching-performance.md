---
title: Caching & Performance
order: 5
---

## What is automatic dirty checking?

<!-- source: Hibernate.docx -->

Automatic dirty checking is a feature that saves us the effort of explicitly asking Hibernate to update the database when we modify the state of an object inside a transaction.

## Explain about the dirty checking feature of Hibernate?

<!-- source: Hibernate.docx -->

Dirty checking feature of the Hibernate allows users or developers to avoid time consuming data base write actions. This feature makes necessary updations and changes to the fields which require a change, remaining fields are left unchanged or untouched.

## How do you detect and solve the JPA N+1 query problem?

N+1 occurs when one query loads parent rows and subsequent lazy access triggers one additional query per parent. I detect it through SQL logs in tests, Hibernate statistics, application traces, query-count assertions, and database monitoring.

Solutions depend on the use case: a JPQL fetch join for a bounded relation, @EntityGraph, DTO projection, batch fetching, or an explicit second query using an IN clause. I do not make every association EAGER because that can create larger joins, duplicate rows, unpredictable query plans, and over-fetching. Fetch joins with multiple collections can produce Cartesian growth, and collection fetch joins conflict with ordinary pagination.

The query should load exactly the data needed for one use case, with a predictable number of statements.

```java
public interface AccountRepository extends JpaRepository<BillingAccount, UUID> {
    @EntityGraph(attributePaths = {"customer", "paymentProfile"})
    Optional<BillingAccount> findDetailedById(UUID id);

    @Query("select new com.example.billing.AccountSummary(a.id, a.status, c.name) " +
        "from BillingAccount a join a.customer c " +
        "where a.tenantId = :tenantId")
    Page<AccountSummary> findSummaries(UUID tenantId, Pageable pageable);
}
```

**Likely follow-up questions:**

- Why not make all associations EAGER?
- Why can pagination with a collection fetch join be wrong?
- When is a DTO projection preferable to an entity graph?

> **Senior signal:** Name the detection method and choose a query shape for the use case. Performance claims should be verified through SQL and plans.

## How do you perform high-volume JPA inserts or updates safely?

I use JDBC or Hibernate batching with a sensible batch size, avoid an identity key strategy when it prevents batching on the selected database, order inserts or updates where helpful, and flush and clear periodically. I keep the transaction and persistence context bounded.

For a bulk JPQL or native update, I remember that it bypasses normal entity dirty checking, callbacks, and the in-memory persistence context. After a bulk update, managed entities may be stale, so I clear or refresh as required. Bulk SQL must preserve version and audit rules explicitly.

For very large backfills, I prefer a restartable batch process with keyset ranges, small commits, progress tracking, throttling, and production metrics rather than one huge transaction.

```java
@Transactional
public void importAccounts(List<AccountRow> rows) {
    for (int i = 0; i < rows.size(); i++) {
        entityManager.persist(map(rows.get(i)));
        if (i > 0 && i % 100 == 0) {
            entityManager.flush();
            entityManager.clear();
        }
    }
}
```

**Likely follow-up questions:**

- Why can IDENTITY generation limit insert batching?
- What happens to managed entities after a bulk JPQL update?
- How would you make a backfill restartable?

> **Senior signal:** Talk about transaction size, persistence-context memory, versioning, audit behavior, restartability, and throttling.
