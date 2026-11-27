---
title: Testing
order: 12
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

## How do you test a REST controller with MockMvc?

```java
@WebMvcTest(OrderController.class)
class OrderControllerTest {

    @Autowired MockMvc mvc;
    @MockitoBean OrderService service;          // @MockBean before Spring Boot 3.4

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

`@MockitoBean` replaces the bean in the Spring context with a Mockito mock. Since Spring Boot 3.4 it replaces the deprecated `@MockBean`. For secured endpoints, add `spring-security-test` and use `@WithMockUser(roles = "ADMIN")` or `.with(jwt())`.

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

## What is the difference between @Mock and @MockitoBean (or @MockBean)?

- `@Mock` (Mockito) creates a mock in a **plain unit test**, with no Spring context. It's fast, so prefer it for service classes and use `@InjectMocks` or constructor injection.
- `@MockitoBean` / `@MockBean` creates a mock and **puts it into the Spring application context**, replacing the real bean. Use it in slice or integration tests. Each different set of mocked beans creates a new context, which slows the test suite, so keep mocks consistent across test classes.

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
