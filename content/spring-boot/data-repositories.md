---
title: Spring Data Repositories
order: 7
---

## What is the Spring Data repository hierarchy?

| Interface | Adds |
|---|---|
| `Repository<T, ID>` | Marker interface; no methods |
| `CrudRepository<T, ID>` | `save`, `findById`, `findAll`, `count`, `deleteById`, `existsById` |
| `ListCrudRepository<T, ID>` (3.0+) | Same, but returns `List` instead of `Iterable` |
| `PagingAndSortingRepository<T, ID>` | `findAll(Pageable)`, `findAll(Sort)` |
| `JpaRepository<T, ID>` | JPA extras: `flush`, `saveAndFlush`, `saveAll`, batch deletes, `getReferenceById` |

```java
public interface OrderRepository extends JpaRepository<Order, Long> { }
```

Spring Data generates the implementation at runtime as a proxy, so you write only the interface. In Spring Boot no `@Repository` annotation or `@EnableJpaRepositories` is needed; the starter auto-configures them.

## How do derived query methods work?

Spring Data parses the method name and builds the query for you:

```java
public interface OrderRepository extends JpaRepository<Order, Long> {
    List<Order> findByStatus(OrderStatus status);
    List<Order> findByCustomerIdAndCreatedAtAfter(String customerId, Instant after);
    Optional<Order> findFirstByCustomerIdOrderByCreatedAtDesc(String customerId);
    long countByStatus(OrderStatus status);
    boolean existsByExternalRef(String externalRef);
    List<Order> findByTotalBetween(BigDecimal min, BigDecimal max);
    List<Order> findByCustomerNameContainingIgnoreCase(String part);   // nested property
}
```

Keywords include `And`, `Or`, `Between`, `LessThan`, `Like`, `Containing`, `In`, `IsNull`, `OrderBy`, `First`/`Top`, `Distinct`. Invalid names fail at startup. For anything complex, switch to `@Query`.

## How do you write custom queries with @Query?

```java
public interface OrderRepository extends JpaRepository<Order, Long> {

    @Query("select o from Order o where o.status = :status and o.total > :min")
    List<Order> findLarge(@Param("status") OrderStatus status, @Param("min") BigDecimal min);

    @Query(value = "select * from orders where created_at < now() - interval '30 days'", nativeQuery = true)
    List<Order> findOld();

    @Modifying
    @Transactional
    @Query("update Order o set o.status = :status where o.id in :ids")
    int updateStatus(@Param("status") OrderStatus status, @Param("ids") List<Long> ids);
}
```

- JPQL works on **entities and fields**; native SQL works on **tables and columns**.
- Update and delete queries need `@Modifying` and a transaction. Add `@Modifying(clearAutomatically = true)` so the persistence context doesn't hold stale entities afterwards.

## How do pagination and sorting work? What is the difference between Page and Slice?

```java
Page<Order> page = repository.findByStatus(OrderStatus.NEW,
        PageRequest.of(0, 20, Sort.by("createdAt").descending()));

page.getContent();        // the 20 orders
page.getTotalElements();  // total count (needs an extra count query)
page.getTotalPages();
```

In a controller, accept a `Pageable` parameter and Spring builds it from `?page=0&size=20&sort=createdAt,desc`.

- **`Page`** runs an extra `COUNT` query, so it knows the total number of pages.
- **`Slice`** only knows whether there is a next page (it fetches size + 1 rows). It is cheaper for infinite scrolling on large tables.

For very large tables, keyset pagination ("give me 20 orders after id X", or Spring Data's `ScrollPosition`/`Window` API) is faster than deep offset pages.

## What are projections in Spring Data?

Projections fetch only the fields you need instead of whole entities:

```java
// Interface projection
public interface OrderSummary {
    Long getId();
    OrderStatus getStatus();
    BigDecimal getTotal();
}

// DTO (class/record) projection
public record OrderView(Long id, BigDecimal total) { }

public interface OrderRepository extends JpaRepository<Order, Long> {
    List<OrderSummary> findByCustomerId(String customerId);

    @Query("select new com.acme.orders.OrderView(o.id, o.total) from Order o where o.status = :status")
    List<OrderView> findViews(@Param("status") OrderStatus status);
}
```

Projections are read-only and reduce memory use and network traffic.

## What is the N+1 select problem and how do you fix it?

Loading 100 orders and then touching `order.getLines()` on each runs **1** query for the orders plus **100** queries for the lines (with lazy loading). Fixes:

```java
// 1. Fetch join
@Query("select distinct o from Order o join fetch o.lines where o.status = :status")
List<Order> findWithLines(@Param("status") OrderStatus status);

// 2. Entity graph
@EntityGraph(attributePaths = {"lines", "customer"})
List<Order> findByStatus(OrderStatus status);
```

3. Batch fetching: `spring.jpa.properties.hibernate.default_batch_fetch_size=50` loads lazy collections in batches with `IN (...)` queries.
4. Use a DTO projection when you only need a few fields.

Detect it by enabling SQL logging (`spring.jpa.show-sql=true` or `logging.level.org.hibernate.SQL=debug`) in development.

## What is the difference between save() and saveAndFlush()? How does save() decide between insert and update?

- `save()` puts the change in the persistence context; SQL is sent at flush time (usually when the transaction commits).
- `saveAndFlush()` saves and **flushes immediately**, so constraint violations show up right away.

`save()` calls `persist()` for **new** entities and `merge()` for existing ones. An entity is "new" if its `@Id` is null (or its `@Version` is null). With manually assigned IDs, Spring can't tell, and `merge()` first runs a `SELECT`. Implement `Persistable<ID>` with an `isNew()` method to avoid that.

Inside a transaction, you don't even need to call `save()` for a managed entity: changing its fields is detected by **dirty checking** and written on commit.

## What is spring.jpa.open-in-view and should you disable it?

Open Session In View keeps the Hibernate session open until the HTTP response is written, so lazy associations can load in controllers or during JSON serialization. Spring Boot enables it by default and logs a warning.

Downsides: database connections are held for the whole request, and hidden lazy queries run outside your service layer (often causing N+1 problems). Most teams set `spring.jpa.open-in-view=false` and load what they need explicitly in `@Transactional` service methods (fetch joins, entity graphs, DTOs).

## How does optimistic locking work? How is it different from pessimistic locking?

**Optimistic locking** assumes conflicts are rare. Add a version column:

```java
@Entity
class Product {
    @Id Long id;
    int stock;
    @Version Long version;
}
```

Every update runs `UPDATE ... SET stock=?, version=version+1 WHERE id=? AND version=?`. If another transaction changed the row first, no row matches and Spring throws `ObjectOptimisticLockingFailureException`. You then retry or return `409 Conflict`.

**Pessimistic locking** locks the row in the database while you work on it:

```java
@Lock(LockModeType.PESSIMISTIC_WRITE)               // SELECT ... FOR UPDATE
@Query("select p from Product p where p.id = :id")
Optional<Product> findForUpdate(@Param("id") Long id);
```

Use optimistic locking for most web apps (no locks held, scales well). Use pessimistic locking when conflicts are frequent and retries would be expensive, such as decrementing a hot stock counter, but keep those transactions short.

## How do you enable auditing (created/modified dates and users)?

```java
@Configuration
@EnableJpaAuditing
class AuditConfig {
    @Bean
    AuditorAware<String> auditor() {
        return () -> Optional.ofNullable(SecurityContextHolder.getContext().getAuthentication())
                             .map(Authentication::getName);
    }
}

@MappedSuperclass
@EntityListeners(AuditingEntityListener.class)
abstract class Auditable {
    @CreatedDate      Instant createdAt;
    @LastModifiedDate Instant updatedAt;
    @CreatedBy        String createdBy;
    @LastModifiedBy   String updatedBy;
}
```

## How do you add a custom method implementation to a Spring Data repository?

Create a fragment interface and an implementation class named with the `Impl` suffix, then extend both:

```java
public interface OrderSearch {
    List<Order> search(OrderFilter filter);
}

class OrderSearchImpl implements OrderSearch {
    @PersistenceContext private EntityManager em;

    public List<Order> search(OrderFilter filter) {
        // build a Criteria query or dynamic JPQL here
        return em.createQuery("select o from Order o", Order.class).getResultList();
    }
}

public interface OrderRepository extends JpaRepository<Order, Long>, OrderSearch { }
```

For dynamic filters you can also extend `JpaSpecificationExecutor<Order>` and combine `Specification`s, or use Querydsl.

## How should you manage database schema changes in Spring Boot?

Use a migration tool, not `spring.jpa.hibernate.ddl-auto=update`, in real environments:

- **Flyway**: add `flyway-core` and versioned SQL files like `src/main/resources/db/migration/V1__create_orders.sql`. They run automatically at startup, in order, once each.
- **Liquibase**: changelogs in XML/YAML/SQL with rollback support.

Set `spring.jpa.hibernate.ddl-auto=validate` so Hibernate checks that entities match the schema without changing it. `create-drop` is fine for tests; `update` is risky because it never drops or renames safely.
