---
title: Session, Transactions & Object States
order: 3
---

## What role does the Session interface play in Hibernate?

<!-- source: Hibernate.docx -->

The main runtime interface between a Java application and Hibernate The Session interface is the primary interface used by Hibernate applications. It is a single-threaded, short-lived object representing a conversation between the application and the persistent store. It allows you to create query objects to retrieve persistent objects.  
The main function of the Session is to offer create, read and delete operations for instances of mapped entity classes. Instances may exist in one of three states:

*transient:* never persistent, not associated with any Session  
*persistent:* associated with a unique Session  
*detached:* previously persistent, not associated with any Session

```java
Session session = sessionFactory.openSession();
```

**Session interface role**:

- Wraps a JDBC connection

- Factory for Transaction

- Holds a mandatory (first-level) cache of persistent objects, used when navigating the object graph or looking up objects by identifier

## What role does the SessionFactory interface play in Hibernate?

<!-- source: Hibernate.docx -->

SessionFactorys are immutable. The behaviour of a SessionFactory is controlled by properties supplied at configuration time. These properties are defined on Environment.  
The application obtains Session instances from a SessionFactory. There is typically a single SessionFactory for the whole application—created during application initialization. The SessionFactory caches generate SQL statements and other mapping metadata that Hibernate uses at runtime. It also holds cached data that has been read in one unit of work and may be reused in a future unit of work  
Implementors must be threadsafe.

```java
SessionFactory sessionFactory = configuration.buildSessionFactory();
```

## Difference between getCurrentSession() and openSession() in Hibernate?

<!-- source: Hibernate.docx -->

getCurrentSession() :  
Obtains the current session. The "current session" refers to a Hibernate Session bound by Hibernate behind the scenes, to the transaction scope.  
A Session is opened when getCurrentSession() is called for the first time and closed when the transaction ends. It is also flushed automatically before the transaction commits. You can call getCurrentSession() as often and anywhere you want as long as the transaction runs. Only the Session that you obtained with sf.getCurrentSession() is flushed and closed automatically.

openSession() :  
If you decide to use manage the Session yourself the go for sf.openSession() , you have to flush() and close() it.  
It does not flush and close() automatically.  
Example :

```java
Transaction tx =session.berginTransaction();
Session session = factory.openSession();
try {
tx.begin();
```

// Do some work

```java
session.createQuery(...);
session.persist(...);
session.flush(); // Extra work you need to do
tx.commit();
}
catch (RuntimeException e) {
tx.rollback();
throw e; // or display error message
}
finally {
session.close(); // Extra work you need to do
}
```

## What are the types of Hibernate instance states?

<!-- source: Hibernate.docx -->

Three types of instance states:

- Transient -The instance is not associated with any persistence context

- Persistent -The instance is associated with a persistence context

- Detached -The instance was associated with a persistence context which has been closed – currently not associated

## Transaction with plain JDBC in Hibernate?

<!-- source: Hibernate.docx -->

If you don't have JTA and don't want to deploy it along with your application, you will usually have to fall back to JDBC transaction demarcation. Instead of calling the JDBC API you better use Hibernate's Transaction and the built-in session-per-request functionality:

To enable the thread-bound strategy in your Hibernate configuration:

set hibernate.transaction.factory_class to org.hibernate.transaction.JDBCTransactionFactory  
set hibernate.current_session_context_class to thread

```java
Session session = factory.openSession();
Transaction tx = null;
try {
tx = session.beginTransaction();
```

// Do some work

```java
session.load(...);
session.persist(...);
tx.commit(); // Flush happens automatically
}
catch (RuntimeException e) {
tx.rollback();
throw e; // or display error message
}
finally {
session.close();
}
```

## What are the general considerations or best practices for defining your Hibernate persistent classes?

<!-- source: Hibernate.docx -->

1.You must have a default no-argument constructor for your persistent classes and there should be getXXX()and setXXX() methods for all your persistable instance variables.

2.You should implement the equals() and hashCode() methods based on your business key and it is important not to use the id field in your equals() and hashCode() definition if the id field is a surrogate key (i.e. Hibernate managed identifier). This is because the Hibernate only generates and sets the field when saving the object.

3. It is recommended to implement the Serializable interface. This is potentially useful if you want to migrate around a multi-processor cluster.  

4.The persistent class should not be final because if it is final then lazy loading cannot be used by creating proxy objects.

## Difference between session.update() and session.lock() in Hibernate?

<!-- source: Hibernate.docx -->

The session.update method is used to update the persistence object in the in the database.  
The session.lock() method simply reattaches the object to the session without checking or updating the database on the assumption that the database in sync with the detached object. It is the best practice to use either session.update(..) or session.saveOrUpdate(). Use session.lock() only if you are absolutely sure that the detached object is in sync with your detached object or if it does not matter because you will be overwriting all the columns that would have changed later on within the same transaction.

## What’s the difference between load() and get()?

<!-- source: Hibernate.docx -->

| load()  | get()  |
|----|----|
| Only use the load() method if you are sure that the object exists.  | If you are not sure that the object exists, then use one of the get() methods.  |
| load() method will throw an exception if the unique id is not found in the database.  | get() method will return null if the unique id is not found in the database.  |
| load() just returns a proxy by default and database won’t be hit until the proxy is first invoked.   | get() will hit the database immediately.  |

## What is the difference between and merge and update?

<!-- source: Hibernate.docx -->

Use update() if you are sure that the session does not contain an already persistent instance with the same identifier, and merge() if you want to merge your modifications at any time without consideration of the state of the session.

## Explain about transaction file?

<!-- source: Hibernate.docx -->

Transactions denote a work file which can save changes made or revert back the changes. A transaction can be started by session.beginTransaction() and it uses JDBC connection, CORBA or JTA. When this session starts several transactions may occur.

## Difference between session.save() , session.saveOrUpdate() and session.persist()?

<!-- source: Hibernate.docx -->

All methods are used to store the data in to database  
session.save() : save() method uSave does an insert and will fail if the primary key is already persistent.

session.saveOrUpdate() : saveOrUpdate() insert the data in the database if that primary key data not available and it update the data if primary key data not availabt  
session.persist() :it is the same like session.save(). But session.save() return Serializable object but session.persist() return void.  
For Example :  
if you do :-

```java
System.out.println(session.save(question));
```

This will print the generated primary key.  
if you do :-

```java
System.out.println(session.persist(question));
```

Compile time error because session.persist() return void.

## What is the use of dynamic-insert and dynamic-update attributes in a class mapping?

<!-- source: Hibernate.docx -->

Criteria is a simplified API for retrieving entities by composing Criterion objects. This is a very convenient approach for functionality like "search" screens where there is a variable number of conditions to be placed upon the result set.

- dynamic-update (defaults to false): Specifies that UPDATE SQL should be generated at runtime and contain only those columns whose values have changed

- dynamic-insert (defaults to false): Specifies that INSERT SQL should be generated at runtime and contain only the columns whose values are not null.

## What is the effect when a transient mapped object is passed onto a Sessions save?

<!-- source: Hibernate.docx -->

When a Sessions save () is passed to a transient mapped object it makes the method to become more persistent. Garbage collection and termination of the Java virtual machine stays as long as it is deleted explicitly. It may head back to its transient state.

## Explain the JPA entity lifecycle and why detached entities cause problems.

A JPA entity can be transient, managed, detached, or removed. A managed entity belongs to the current persistence context; Hibernate tracks changes and writes them during flush. A detached entity was previously managed but is no longer attached, so changes are not automatically persisted.

persist makes a new entity managed. find or a query returns managed entities inside the persistence context. detach, clear, closing the EntityManager, or crossing a transaction boundary can detach them. merge does not reattach the same object; it copies state into a managed instance and returns that managed instance. Ignoring the return value is a common bug.

I avoid passing entities through controllers or long workflows. DTOs and explicit commands keep transaction boundaries clear and prevent lazy-loading exceptions, stale state, unintended updates, and accidental exposure of internal fields.

**Likely follow-up questions:**

- What exactly does EntityManager.merge return?
- Why does LazyInitializationException occur?
- When is an extended persistence context appropriate?

> **Senior signal:** Explain managed state and transaction boundaries. Avoid describing save as if JPA were a simple record mapper.

## How does JPA optimistic locking work with @Version?

A version column is included in the UPDATE or DELETE predicate. When an entity is loaded at version 7, Hibernate issues an update similar to WHERE id = ? AND version = 7 and increments the version. If another transaction has already changed the row, zero rows are updated and JPA reports an optimistic-lock failure.

Optimistic locking is suitable when conflicts are uncommon and holding database locks across user or network time is undesirable. It prevents silent lost updates but does not automatically merge two business changes. The application decides whether to retry, return a conflict, reload and merge, or require user review.

I expose the version through the API as a field or ETag, log conflict metrics, and test two independent transactions. Every writer must participate; a direct SQL update that ignores the version can bypass the guarantee.

```java
@Entity
@Table(name = "billing_account")
class BillingAccount {
    @Id
    private UUID id;

    @Version
    @Column(nullable = false)
    private long version;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private AccountStatus status;

    public void close() {
        if (status == AccountStatus.CLOSED) return;
        if (status == AccountStatus.SUSPENDED) {
            throw new IllegalStateException("Suspended account cannot be closed directly");
        }
        status = AccountStatus.CLOSED;
    }
}
```

**Likely follow-up questions:**

- What SQL does Hibernate generate?
- Can a native update bypass optimistic locking?
- When should the conflict be retried rather than returned to the caller?

> **Senior signal:** State the version predicate, zero-row detection, business conflict policy, API version, and bypass risk.

## How do you retry an optimistic-lock failure safely?

A retry must reload fresh state and run in a new transaction. Retrying inside the same failed transaction or reusing the stale entity will not solve the conflict. I bound the attempt count and add jitter only when contention is transient.

Automatic retry is appropriate for commutative or recalculable operations such as recomputing a derived flag from current data. It is dangerous for user edits or financial commands that may conflict semantically. In those cases I return 409 or 412 with the current version and let the caller decide.

The retried unit must be idempotent. External calls are not placed inside the retried database transaction because the first attempt might have reached the external system. I persist an outbox or workflow state instead.

```java
public BillingAccount closeWithRetry(UUID id) {
    int maxAttempts = 3;
    for (int attempt = 1; attempt <= maxAttempts; attempt++) {
        try {
            return transactionTemplate.execute(status -> {
                    BillingAccount account = repository.findById(id)
                        .orElseThrow(AccountNotFoundException::new);
                    account.close();
                    return account;
            });
        } catch (ObjectOptimisticLockingFailureException ex) {
            if (attempt == maxAttempts) throw ex;
            LockSupport.parkNanos(Duration.ofMillis(20L * attempt).toNanos());
        }
    }
    throw new IllegalStateException("unreachable");
}
```

**Likely follow-up questions:**

- Why must each attempt use a new transaction?
- Which operations should not be automatically retried?
- How do you prevent a remote side effect from being repeated?

> **Senior signal:** The answer must include fresh reload, new transaction, bounded attempts, semantic safety, and no repeated external side effect.

## When would you use pessimistic locking?

Pessimistic locking asks the database to lock selected rows, commonly through SELECT ... FOR UPDATE or JPA LockModeType.PESSIMISTIC_WRITE. It can be appropriate when conflicts are frequent, the critical section is short, and proceeding concurrently would be expensive or unsafe.

I keep the transaction short, lock rows in a consistent order, set a lock timeout, and never wait for a remote service while holding the lock. Locks reduce concurrency and can deadlock, so I measure lock waits and deadlocks. They also protect only the database rows selected; they do not coordinate a separate datastore or external API.

For a work-queue table, SELECT ... FOR UPDATE SKIP LOCKED can let workers claim different rows efficiently. For ordinary account edits with low conflict, optimistic locking is usually simpler and more scalable.

**Likely follow-up questions:**

- What is the difference between PESSIMISTIC_READ and PESSIMISTIC_WRITE?
- Why should remote I/O not occur while a row lock is held?
- How does SKIP LOCKED help worker coordination?

> **Senior signal:** Explain contention profile, lock duration, timeout, order, deadlock risk, and scope.

## What are dirty checking, flush, save, and saveAndFlush?

Inside a transaction, Hibernate tracks managed entities. At flush, it compares or otherwise tracks changes and generates SQL. Flush synchronizes the persistence context with the database but does not commit the transaction. A later rollback can still undo the flushed SQL.

Spring Data save generally delegates to persist for a new entity or merge for an existing detached one. A managed entity does not need save after every setter for JPA to detect changes. saveAndFlush forces an early flush, which is useful when I need a database constraint failure now or a following query depends on database-visible changes, but overuse reduces batching and does not create an independent commit.

I understand flush modes and clear the persistence context in large batches so it does not retain thousands of managed objects.

**Likely follow-up questions:**

- Does flush commit the transaction?
- Is repository.save required for a managed entity?
- Why can saveAndFlush hurt batch performance?

> **Senior signal:** Differentiate persistence-context state, SQL flush, and transaction commit.
