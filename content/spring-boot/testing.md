---
title: Testing
order: 14
---

## What is the difference between @SpringBootTest and test slices like @WebMvcTest and @DataJpaTest?

| Annotation | Loads | Use for |
|---|---|---|
| `@SpringBootTest` | The **full** application context | Integration tests across layers |
| `@WebMvcTest(OrderController.class)` | MVC layer only: controllers, advice, filters, Jackson | Controller tests with mocked services |
| `@DataJpaTest` | JPA repositories, `EntityManager`, `DataSource` (rolls back after each test) | Repository and query tests |
| `@JsonTest` | Jackson configuration | Serialization tests |
| `@RestClientTest` | RestTemplate/RestClient with `MockRestServiceServer` | HTTP client tests |
| `@WebFluxTest` | WebFlux controllers | Reactive controller tests |

Slices start faster and keep tests focused. Use `@SpringBootTest` sparingly for real end-to-end paths.

**In more depth:**

@WebMvcTest loads the MVC slice and is useful for request mapping, validation, serialization, security filters, and error responses while mocking the application service. @DataJpaTest loads JPA components and a transactional test environment for mappings and repository queries; I configure the actual database through Testcontainers when vendor behavior matters.

@SpringBootTest loads the full application context and is appropriate for wiring, transaction boundaries, listener containers, security integration, and full HTTP tests. With RANDOM_PORT, client and server run in separate threads and the server-side transaction is not rolled back by the test method's transaction.

I do not combine unrelated slices. If the test needs multiple layers, I use a full integration test and keep the scope explicit.

**Likely follow-up questions:**

- Why can an in-memory database hide MySQL issues?
- Does @Transactional roll back server work in a RANDOM_PORT test?
- How do you include Spring Security in a controller slice?

> **Senior signal:** Know what context each annotation loads and what it cannot prove.

## How do you test a REST controller with MockMvc?

```java
@WebMvcTest(OrderController.class)
class OrderControllerTest {

    @Autowired MockMvc mvc;
    @MockitoBean OrderService service;          // @MockBean was removed in Spring Boot 4

    @Test
    void returnsOrder() throws Exception {
        given(service.findById(1L)).willReturn(new OrderDto(1L, "NEW", new BigDecimal("25.00")));

        mvc.perform(get("/api/orders/1"))
           .andExpect(status().isOk())
           .andExpect(jsonPath("$.status").value("NEW"));
    }

    @Test
    void rejectsInvalidRequest() throws Exception {
        mvc.perform(post("/api/orders")
                .contentType(MediaType.APPLICATION_JSON)
                .content("{\"customerId\":\"\",\"lines\":[]}"))
           .andExpect(status().isBadRequest());
    }
}
```

`@MockitoBean` replaces the bean in the Spring context with a Mockito mock. It replaced `@MockBean` (deprecated in 3.4, **removed in Boot 4**). In Boot 4, `@WebMvcTest` lives in `spring-boot-starter-webmvc-test`, and a full `@SpringBootTest` no longer gives you `MockMvc` unless you add `@AutoConfigureMockMvc`. For secured endpoints, add `spring-security-test` (in Boot 4, `spring-boot-starter-security-test`) and use `@WithMockUser(roles = "ADMIN")` or `.with(jwt())`.

## How do you test with a real database, Kafka or RabbitMQ?

Use **Testcontainers** to start real services in Docker. Since Spring Boot 3.1, `@ServiceConnection` wires the connection details automatically:

```java
@SpringBootTest
@Testcontainers
class OrderFlowIT {

    @Container
    @ServiceConnection
    static PostgreSQLContainer<?> postgres = new PostgreSQLContainer<>("postgres:16");

    @Container
    @ServiceConnection
    static KafkaContainer kafka = new KafkaContainer(DockerImageName.parse("confluentinc/cp-kafka:7.6.1"));

    @Autowired OrderService orders;

    @Test
    void placesOrderAndPublishesEvent() { }
}
```

This tests against the same database and broker type you use in production, which in-memory substitutes like H2 can't guarantee. `spring-kafka-test` also offers `@EmbeddedKafka` for lighter Kafka tests.

## What is the difference between @Mock and @MockitoBean?

- `@Mock` (Mockito) creates a mock in a **plain unit test**, with no Spring context. It's fast, so prefer it for service classes and use `@InjectMocks` or constructor injection.
- `@MockitoBean` (the replacement for the removed `@MockBean`) creates a mock and **puts it into the Spring application context**, replacing the real bean. Use it in slice or integration tests. Each different set of mocked beans creates a new context, which slows the test suite, so keep mocks consistent across test classes.

## How do you test a @Transactional service method? Do tests roll back?

Test classes or methods annotated with `@Transactional` (and all `@DataJpaTest` tests) **roll back** at the end of each test, so the database stays clean. Be careful:

- Code that runs in another thread, or with `REQUIRES_NEW`, isn't covered by that rollback.
- Because nothing is committed, `@TransactionalEventListener(AFTER_COMMIT)` handlers never fire. Use `TestTransaction.flagForCommit()` and `TestTransaction.end()`, or test without a transaction.
- Call `entityManager.flush()` so constraint violations happen inside the test, not at a rollback that never writes.

## How do you test code that runs asynchronously, like message listeners?

Use **Awaitility** to wait for a condition instead of `Thread.sleep()`:

```java
kafkaTemplate.send("orders", "42", new OrderPlaced("42"));

await().atMost(Duration.ofSeconds(10))
       .untilAsserted(() -> assertThat(orderRepository.findById("42")).isPresent());
```

It polls until the assertion passes or the timeout expires, so tests are both fast and reliable.

## How would you test a Spring Boot event-driven service across HTTP, database, Kafka, Solace, and SQS?

Build a test pyramid around behavior. Unit-test pure mapping, validation, retry classification, idempotency, and authorization policy. Use focused Spring tests for web, persistence, JSON, and security where they give fast feedback. Use @SpringBootTest only for scenarios that need the assembled application. Test both success and failure paths, including transaction rollback and duplicate input.

Run integration tests against real protocol implementations where practical. Testcontainers can start databases and Kafka, and Spring Boot service connections can wire supported containers. Use an approved Solace broker container or test environment for broker semantics. LocalStack can support SQS development tests, but retain a smaller suite against AWS because emulator behavior, IAM, limits, and networking are not identical. Spring Kafka also provides embedded test-broker utilities for faster tests.

Add consumer-driven contract and schema-compatibility tests, security tests for 401/403 and tenant isolation, and failure-window tests: database commit before publish, publish before acknowledgement, poison payload, broker redelivery, external API timeout after success, rebalance, visibility expiry, and DLQ replay. Assert observable outcomes, offsets/acknowledgements, and duplicate-free business state rather than merely verifying that a mock method was called.

**Key concepts:** unit, test slice, @SpringBootTest, Testcontainers, contract test, schema compatibility, failure injection

> **Interview trap:** Mocking KafkaTemplate, JmsTemplate, or SqsTemplate proves the Java call occurred; it does not prove serialization, routing, acknowledgement, or redelivery behavior.

## What is your unit and integration testing strategy for a Spring Boot service?

Most business rules are tested as fast unit tests without a Spring context. Repository queries, mappings, transactions, security wiring, serialization, messaging configuration, and external adapters require focused integration tests. A smaller number of end-to-end tests verify the deployed path.

I test risks, not implementation lines: invalid state transitions, duplicate commands, optimistic conflicts, timeout and retry classification, schema compatibility, authorization, and recovery. Tests use deterministic clocks and IDs, explicit fixtures, and no arbitrary sleeps.

@SpringBootTest is not the default for every class. I choose the narrowest test that proves the behavior, then add integration coverage where framework or infrastructure semantics matter.

**Likely follow-up questions:**

- Which behavior cannot be proved with a Mockito unit test?
- When is @SpringBootTest appropriate?
- How do you make time-based tests deterministic?

> **Senior signal:** Map each test type to a specific risk. Fast tests and realistic tests complement each other.

## How do you use Mockito without creating brittle tests?

I mock external collaborators, not the class under test or every value object. I verify observable result and important interactions such as no external call on a duplicate event. I avoid overspecifying internal call order unless order is the behavior.

ArgumentCaptor is useful for inspecting a command or event sent to a collaborator. A spy executes real behavior and should be rare; partial mocking often indicates a class with mixed responsibilities. Strict stubbing helps reveal unused or incorrect setup.

For repository and transaction behavior, a real database test is stronger than mocking JpaRepository. Mockito cannot prove SQL constraints, optimistic locking, flush timing, or mapping correctness.

```java
@ExtendWith(MockitoExtension.class)
class AccountEventHandlerTest {
    @Mock InboxRepository inbox;
    @Mock SalesSyncPort salesSync;
    @InjectMocks AccountEventHandler handler;

    @Test
    void duplicate_event_does_not_repeat_side_effect() {
        when(inbox.tryStart("evt-42")).thenReturn(false);

        handler.handle(new AccountChanged("evt-42", "acct-7"));

        verifyNoInteractions(salesSync);
    }
}
```

**Likely follow-up questions:**

- What is the difference between @Mock and @Spy?
- When should you verify no interaction?
- Why not mock EntityManager for an optimistic-lock test?

> **Senior signal:** Use Mockito to isolate business logic, then use real infrastructure to verify persistence and framework semantics.

## How do you write integration tests with Testcontainers?

Testcontainers starts real infrastructure in containers for the test lifecycle. I use the same database engine family as production, apply the real Flyway or Liquibase migrations, and inject the dynamic connection properties into Spring.

A shared static container reduces startup cost for a test class or suite, while test data is isolated through cleanup, schemas, or unique identifiers. Tests should wait on service readiness, use the mapped host and port, and avoid depending on a developer's local installation.

For messaging, I can run Kafka, RabbitMQ, or LocalStack-compatible services when their behavior is important. I keep container versions controlled and run the suite in CI with sufficient resources.

```java
@Testcontainers
@SpringBootTest
class AccountRepositoryIT {
    @Container
    static final MySQLContainer<?> MYSQL =
    new MySQLContainer<>("mysql:8.4")
        .withDatabaseName("billing")
        .withUsername("test")
        .withPassword("test");

    @DynamicPropertySource
    static void databaseProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", MYSQL::getJdbcUrl);
        registry.add("spring.datasource.username", MYSQL::getUsername);
        registry.add("spring.datasource.password", MYSQL::getPassword);
    }

    @Test
    void stale_update_throws_optimistic_lock_exception() {
        // Load the same row in two independent transactions and commit both updates.
    }
}
```

**Likely follow-up questions:**

- Why use MySQL Testcontainers instead of H2?
- How do you keep Testcontainers tests fast?
- How do you apply production migrations in the test?

> **Senior signal:** Use the real engine, real migrations, dynamic properties, controlled versions, and isolated data.

## How do you run integration tests against a live environment safely?

Live tests are few, controlled, and designed not to corrupt real data. They run against a dedicated non-production environment or isolated tenant with synthetic identifiers. Credentials have minimum permission, created data is tagged and cleaned, and destructive operations require explicit safeguards.

The suite verifies deployment-level concerns such as network policy, TLS, identity, real vendor protocol, schema version, observability, and asynchronous completion. It is not a substitute for deterministic container tests because live environments contain shared state and can be unavailable.

For an external billing platform, I use a sandbox and no-charge product or account configuration. The pipeline separates required smoke gates from broader scheduled tests so a flaky dependency does not hide real regressions.

**Likely follow-up questions:**

- What prevents a live test from running against production?
- How do you clean data if the test fails halfway?
- Which live tests should block deployment?

> **Senior signal:** Discuss isolation, synthetic data, least privilege, cleanup, guardrails, and the purpose of live tests.

## How do you test asynchronous events, idempotency, and concurrency?

I assert eventual outcomes with a bounded poll such as Awaitility rather than sleeping for a fixed time. The test publishes an event, waits for the persisted state or outbound message, and verifies correlation and acknowledgement behavior.

For idempotency, I deliver the same event concurrently and repeatedly, then assert one business effect, one unique inbox identity, and a successful no-op for duplicates. For optimistic locking, I load the same row in two independent transactions, commit competing updates, and assert that one detects the conflict.

Failure-injection tests stop the consumer after commit but before acknowledgement, force external timeouts, exhaust retries, and replay from the DLQ. These tests prove recovery paths that happy-path coverage misses.

```java
@Test
void duplicate_delivery_applies_business_effect_once() {
    AccountChanged event = testEvent("evt-100", "acct-1");

    IntStream.range(0, 10).parallel()
        .forEach(i -> messageGateway.publish(event));

    await().atMost(Duration.ofSeconds(10)).untilAsserted(() -> {
            assertThat(accountRepository.findById("acct-1").orElseThrow().changeCount())
                .isEqualTo(1);
            assertThat(inboxRepository.countByEventId("evt-100")).isEqualTo(1);
    });
}
```

**Likely follow-up questions:**

- Why is Thread.sleep a weak async test?
- How do you create two independent transactions in a test?
- What failure point proves the handler is safe after commit-before-ack crash?

> **Senior signal:** Test duplicate and crash windows, not only one successful delivery.

## How do contract tests, migration tests, coverage, and quality gates fit together?

REST, GraphQL, event, and gRPC contracts are validated in CI against schemas and representative consumers. Provider tests verify that implementation matches the published contract, while consumer tests verify assumptions. Additive compatibility checks prevent accidental field removal or protobuf tag reuse.

Migration tests start from representative old schema versions or production-like snapshots, run migrations, verify constraints and data, and test rollback or forward-fix strategy. They also run the new application against the expanded schema while old-compatible behavior still exists.

Coverage is a signal, not proof. A threshold can prevent major gaps, but I also use branch coverage on critical logic, mutation testing selectively, static analysis, dependency scanning, and explicit tests for financial invariants. A quality gate should fail for meaningful risk, not encourage empty tests.

**Likely follow-up questions:**

- What can 90 percent line coverage still miss?
- How do you test backward-compatible events?
- What is a migration forward-fix plan?

> **Senior signal:** Tie each gate to a failure class: contract break, schema break, untested invariant, vulnerable dependency, or production regression.

SECTION 10 \| QUESTIONS 93-100
