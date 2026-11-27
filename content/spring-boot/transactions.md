---
title: Transactions & Isolation Levels
order: 8
---

## How does @Transactional work internally?

Spring wraps the bean in an **AOP proxy**. When a `@Transactional` method is called through the proxy:

1. `TransactionInterceptor` asks the `PlatformTransactionManager` (for JPA, `JpaTransactionManager`) to start or join a transaction, based on the propagation setting.
2. The connection/EntityManager is bound to the **current thread**.
3. Your method runs.
4. On normal return the transaction is **committed**. On a `RuntimeException` or `Error` it is **rolled back**.

```java
@Service
@RequiredArgsConstructor
public class TransferService {
    private final AccountRepository accounts;

    @Transactional
    public void transfer(Long from, Long to, BigDecimal amount) {
        Account a = accounts.findById(from).orElseThrow();
        Account b = accounts.findById(to).orElseThrow();
        a.withdraw(amount);       // both changes commit together
        b.deposit(amount);        // or neither does
    }
}
```

Spring Boot configures the transaction manager automatically; `@EnableTransactionManagement` isn't needed.

## Why doesn't @Transactional work when a method calls another method in the same class?

This is the **self-invocation** problem. `this.innerMethod()` bypasses the proxy, so the annotation on `innerMethod` is ignored.

```java
@Service
public class ReportService {
    public void generateAll() {
        for (Long id : ids) {
            generateOne(id);              // NOT transactional: called on 'this', not the proxy
        }
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void generateOne(Long id) { }
}
```

Fixes: move `generateOne` to another bean (cleanest), inject the bean into itself lazily (`@Lazy ReportService self`) and call `self.generateOne(id)`, or use `TransactionTemplate`. The same limitation applies to `@Async`, `@Cacheable` and method security.

Also note: `@Transactional` has no effect on **private** methods. Since Spring 6, protected and package-private methods work with class-based (CGLIB) proxies, but public methods are the safe convention.

## What are the transaction propagation types?

Propagation decides what happens when a transactional method is called while a transaction may already exist.

| Propagation | Existing transaction | No transaction |
|---|---|---|
| `REQUIRED` (default) | Joins it | Starts a new one |
| `REQUIRES_NEW` | Suspends it and starts a new, independent one | Starts a new one |
| `NESTED` | Runs in a savepoint; inner rollback doesn't roll back the outer one | Starts a new one |
| `SUPPORTS` | Joins it | Runs without a transaction |
| `NOT_SUPPORTED` | Suspends it, runs without | Runs without |
| `MANDATORY` | Joins it | Throws an exception |
| `NEVER` | Throws an exception | Runs without |

Typical use of `REQUIRES_NEW`: writing an audit log that must be saved even if the main business transaction rolls back.

```java
@Transactional(propagation = Propagation.REQUIRES_NEW)
public void logAttempt(String action) {
    auditRepository.save(new AuditEntry(action));
}
```

`NESTED` needs JDBC savepoints (works with `DataSourceTransactionManager`; JPA has limited support).

## Which exceptions cause a rollback? How do you change that?

By default:

- **Unchecked** exceptions (`RuntimeException` and subclasses) and `Error`s → **rollback**.
- **Checked** exceptions (`Exception` but not `RuntimeException`) → **commit**.

```java
@Transactional(rollbackFor = Exception.class)                  // roll back on checked exceptions too
public void importFile(Path file) throws IOException { }

@Transactional(noRollbackFor = DuplicateEntryWarning.class)    // keep the work for this one
public void sync() { }
```

If you catch an exception inside the method and don't rethrow it, Spring never sees it and **commits**.

## What are transaction isolation levels and which problems do they prevent?

Isolation controls how much concurrent transactions can see of each other's uncommitted or in-progress changes.

**The read anomalies:**

- **Dirty read**: reading another transaction's *uncommitted* change, which may be rolled back later.
- **Non-repeatable read**: reading the same row twice in one transaction and getting different values, because someone committed an update in between.
- **Phantom read**: running the same query twice and getting *new or missing rows*, because someone inserted or deleted matching rows in between.

| Isolation level | Dirty read | Non-repeatable read | Phantom read |
|---|---|---|---|
| `READ_UNCOMMITTED` | Possible | Possible | Possible |
| `READ_COMMITTED` | Prevented | Possible | Possible |
| `REPEATABLE_READ` | Prevented | Prevented | Possible (per the SQL standard)* |
| `SERIALIZABLE` | Prevented | Prevented | Prevented |

\* MySQL InnoDB and PostgreSQL prevent most phantoms at `REPEATABLE_READ` too, using MVCC snapshots and gap locks.

`Isolation.DEFAULT` (Spring's default) means "use the database's default": **READ_COMMITTED** for PostgreSQL, Oracle and SQL Server, and **REPEATABLE_READ** for MySQL InnoDB.

Higher isolation means fewer anomalies but more locking or serialization failures and lower throughput.

## How do you set the isolation level, and when would you change it?

```java
@Transactional(isolation = Isolation.REPEATABLE_READ)
public MonthlyStatement buildStatement(Long accountId) {
    // several reads that must all see the same consistent data
}

@Transactional(isolation = Isolation.SERIALIZABLE)
public void bookLastSeat(Long flightId, Long passengerId) {
    // check-then-insert logic that must not run concurrently
}
```

- **READ_COMMITTED** (most common): fine for typical CRUD; combine with optimistic locking (`@Version`) to prevent lost updates.
- **REPEATABLE_READ**: reports or calculations that read the same rows several times and need a stable view.
- **SERIALIZABLE**: rare check-then-act rules ("only one active subscription per user") when you can't use a unique constraint. Expect serialization errors and retry the transaction.
- **READ_UNCOMMITTED**: almost never; only for rough statistics where accuracy doesn't matter.

Often a **unique constraint**, `SELECT ... FOR UPDATE` or optimistic locking solves the concurrency problem more cheaply than raising isolation for the whole transaction. The isolation level only applies when a **new** transaction starts; a method that joins an existing transaction uses the outer one's level.

## What is a "lost update" and how do you prevent it?

Two users read the same row (stock = 10), each subtracts 1 and saves 9. One update is lost; the stock should be 8. `READ_COMMITTED` doesn't prevent this. Options:

1. **Optimistic locking** with `@Version`: the second save fails and can be retried.
2. **Pessimistic locking** with `@Lock(PESSIMISTIC_WRITE)` (`SELECT ... FOR UPDATE`): the second transaction waits.
3. **Atomic update** in SQL: `UPDATE product SET stock = stock - 1 WHERE id = ? AND stock > 0`.
4. A higher isolation level, which detects or blocks the conflict on some databases.

## What does readOnly = true do?

`@Transactional(readOnly = true)` is a hint for read-only work:

- Hibernate skips dirty checking and doesn't flush, which saves memory and CPU.
- The JDBC connection is marked read-only, so some databases and drivers optimize, and routing data sources can send the query to a read replica.

A common pattern is `@Transactional(readOnly = true)` on the service class and plain `@Transactional` on the methods that write.

## What is UnexpectedRollbackException and when does it happen?

The outer method calls an inner `@Transactional` (REQUIRED) method that throws. The outer method **catches** the exception and carries on. But the inner method already marked the shared transaction **rollback-only**, so when the outer method tries to commit, Spring rolls back and throws `UnexpectedRollbackException: Transaction silently rolled back because it has been marked as rollback-only`.

Fixes: don't swallow the exception, run the inner call with `REQUIRES_NEW` (or `NESTED`) if its failure should be independent, or avoid making the inner method transactional.

## How do you manage transactions programmatically?

Use `TransactionTemplate` when you need fine-grained control, for example committing in batches in a loop:

```java
@Service
@RequiredArgsConstructor
class BatchImporter {
    private final TransactionTemplate tx;
    private final RecordRepository repository;

    void importAll(List<List<Record>> batches) {
        for (List<Record> batch : batches) {
            tx.executeWithoutResult(status -> {
                repository.saveAll(batch);
                if (batch.isEmpty()) status.setRollbackOnly();
            });                                    // each batch commits separately
        }
    }
}
```

## Does a transaction carry over to @Async methods or new threads?

No. Transactions are bound to the **current thread**. An `@Async` method or a task in an executor runs in another thread, so it gets its own transaction (if annotated) or none. Changes made in the caller's transaction aren't visible to the async code until the caller commits.

To start async work only after a successful commit, publish an event and handle it with `@TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT)`.

## How do you handle transactions that span multiple services or databases?

Local `@Transactional` only covers one resource (one database). Across services:

- **Avoid distributed (XA/2PC) transactions** in microservices; they are slow, fragile and poorly supported by message brokers and cloud databases.
- Use the **Saga pattern**: a series of local transactions, each publishing an event. On failure, run **compensating actions** (cancel the order, refund the payment).
- Use the **Transactional Outbox**: save the business change and the outgoing event in the same database transaction, then a relay publishes the event to Kafka/RabbitMQ. This avoids the "DB committed but message lost" problem.
- Make consumers **idempotent**, because messages can be delivered more than once.

## What is the difference between @Transactional from Spring and from jakarta.transaction?

Spring supports both, but `org.springframework.transaction.annotation.Transactional` is richer: it has `propagation`, `isolation`, `readOnly`, `timeout`, `rollbackFor` and a transaction manager qualifier. `jakarta.transaction.Transactional` only has `value` (TxType) and `rollbackOn`/`dontRollbackOn`. Use Spring's annotation in Spring applications.

## How do you set a transaction timeout?

`@Transactional(timeout = 5)` rolls the transaction back if it runs longer than 5 seconds; Spring passes the remaining time to JDBC statements as a query timeout. Set a default with `spring.transaction.default-timeout=30s`. Timeouts protect the connection pool from long-running or stuck transactions.
