---
title: What's New in Spring Boot 3 & 4
order: 0
---

## What is new in Spring Boot 4 at a glance?

Spring Boot 4.0 (November 2025) is a major release built on **Spring Framework 7**. Spring Boot 4.1 followed in 2026.

| Area | Spring Boot 4 |
|---|---|
| Baseline | Java 17+ (Java 21/25 recommended), **Jakarta EE 11**, Servlet 6.1, Kotlin 2.2+, GraalVM 25+ |
| Codebase | **Modularised**: the big `spring-boot-autoconfigure` jar is split into focused modules such as `spring-boot-webmvc` and `spring-boot-data-jpa`, each with its own starter **and test starter** |
| JSON | **Jackson 3** by default (`tools.jackson` packages); Jackson 2 support is deprecated |
| Null safety | **JSpecify** annotations (`org.jspecify.annotations.Nullable`) across the Spring portfolio |
| Web | Built-in **API versioning**; **HTTP service clients** auto-configured with `@ImportHttpServices` |
| Resilience | `@Retryable` and `@ConcurrencyLimit` in core Spring Framework, which replaces Spring Retry |
| Messaging | New `JmsClient`; Spring for Apache Kafka 4, Spring AMQP 4, a dedicated `spring-boot-starter-kafka` |
| Observability | New `spring-boot-starter-opentelemetry`; liveness/readiness probes enabled by default |
| Testing | `@MockBean`/`@SpyBean` **removed** (use `@MockitoBean`/`@MockitoSpyBean`); new `RestTestClient`; `@SpringBootTest` no longer auto-configures MockMvc |
| Removed | Undertow, embedded launch scripts, the classic uber-jar loader, Spock (restored in 4.1) and everything deprecated in 3.x |
| Platform | Spring Security 7, Spring Data 2025.1, Hibernate 7, Spring Batch 6, Tomcat 11, Jetty 12.1, Testcontainers 2 |

Spring Boot **4.1** added **Spring gRPC** support (server and client), SSRF protection for HTTP clients (`InetAddressFilter`), context propagation into `@Async` methods and more OpenTelemetry properties.

## What does "modularisation" mean in Spring Boot 4, and how does it change your dependencies?

Up to 3.x, almost all auto-configuration lived in one large `spring-boot-autoconfigure` jar. Spring Boot 4 splits it into small modules with a consistent naming convention:

- Module: `spring-boot-<technology>`, root package `org.springframework.boot.<technology>`
- Starter: `spring-boot-starter-<technology>`
- Test starter: `spring-boot-starter-<technology>-test`

Practical consequences:

- Smaller classpaths, faster startup, clearer IDE auto-completion and native images with less to analyse.
- **Some starters were renamed**:

| Spring Boot 3 | Spring Boot 4 |
|---|---|
| `spring-boot-starter-web` | `spring-boot-starter-webmvc` |
| `spring-boot-starter-aop` | `spring-boot-starter-aspectj` |
| `spring-boot-starter-oauth2-resource-server` | `spring-boot-starter-security-oauth2-resource-server` |
| `spring-boot-starter-oauth2-client` | `spring-boot-starter-security-oauth2-client` |
| `spring-boot-starter-web-services` | `spring-boot-starter-webservices` |
| `spring-kafka` (no starter) | `spring-boot-starter-kafka` |
| `flyway-core` alone | `spring-boot-starter-flyway` |

- **Test dependencies follow the same pattern**: instead of only `spring-boot-starter-test`, list the test starters of the technologies under test (`spring-boot-starter-webmvc-test`, `spring-boot-starter-data-jpa-test`, `spring-boot-starter-security-test`).

```xml
<dependency>
  <groupId>org.springframework.boot</groupId>
  <artifactId>spring-boot-starter-webmvc</artifactId>
</dependency>
<dependency>
  <groupId>org.springframework.boot</groupId>
  <artifactId>spring-boot-starter-webmvc-test</artifactId>
  <scope>test</scope>
</dependency>
```

For a quick upgrade, `spring-boot-starter-classic` and `spring-boot-starter-test-classic` bring back "all auto-configuration on the classpath". They are a temporary bridge, so migrate to the specific starters afterwards.

## How do you migrate an application from Spring Boot 3 to Spring Boot 4?

1. **Upgrade to the latest 3.5.x first** and remove every deprecation warning, because APIs deprecated in 3.x are deleted in 4.0.
2. Check **third-party compatibility**: Spring Cloud release train, Spring Cloud AWS, Resilience4j, Solace starters, libraries still on Jackson 2 or `javax.*`.
3. Bump the parent to 4.x. Optionally start with `spring-boot-starter-classic` to get compiling, then switch to the specific starters (renamed web, AOP and OAuth2 starters; add Flyway/Liquibase/Kafka starters).
4. Add `spring-boot-properties-migrator` temporarily (runtime scope). It reports renamed properties at startup, e.g. `management.tracing.enabled` → `management.tracing.export.enabled` and `spring.dao.exceptiontranslation.enabled` → `spring.persistence.exceptiontranslation.enabled`.
5. **Jackson 3**: change `com.fasterxml.jackson` imports to `tools.jackson` (annotations keep the old package), replace `Jackson2ObjectMapperBuilderCustomizer` with `JsonMapperBuilderCustomizer`, and define a `JsonMapper` bean instead of an `ObjectMapper` bean. As a bridge, `spring.jackson.use-jackson2-defaults=true` or the deprecated `spring-boot-jackson2` module.
6. **Tests**: replace `@MockBean`/`@SpyBean` with `@MockitoBean`/`@MockitoSpyBean`; add `@AutoConfigureMockMvc` / `@AutoConfigureTestRestTemplate` (or switch to `RestTestClient`) to `@SpringBootTest` classes that need them.
7. Replace **Spring Retry** with core `@Retryable` (Spring Boot no longer manages the Spring Retry version). Kafka's `spring.kafka.retry.topic.backoff.random` becomes `...backoff.jitter`.
8. Review Hibernate 7, Spring Security 7 and Spring Batch 6 notes. For example, `spring-boot-starter-batch` now runs **in memory**; use `spring-boot-starter-batch-jdbc` to keep job metadata in the database.
9. Run integration tests against real infrastructure (Testcontainers 2), then canary the release while watching error rates, latency and serialized payloads. Jackson 3 changes some defaults.

OpenRewrite has recipes that automate most of the mechanical changes (`org.openrewrite.java.spring.boot4`).

## What changed with Jackson 3 in Spring Boot 4?

- Jackson 3 is the default. Group IDs and packages change from `com.fasterxml.jackson` to **`tools.jackson`**. The exception is `jackson-annotations` (`@JsonProperty`, `@JsonIgnore`), which keeps `com.fasterxml.jackson.annotation`.
- Boot auto-configures format-specific mappers: a **`JsonMapper`** (and `XmlMapper`). To replace the default, declare a `JsonMapper` bean. An `ObjectMapper` bean is no longer enough.
- Renames: `Jackson2ObjectMapperBuilderCustomizer` → `JsonMapperBuilderCustomizer`, `@JsonComponent` → `@JacksonComponent`, `@JsonMixin` → `@JacksonMixin`.
- Properties `spring.jackson.read.*` / `write.*` (JSON-specific features) moved to `spring.jackson.json.read.*` / `spring.jackson.json.write.*`.
- All Jackson modules found on the classpath are registered automatically (`spring.jackson.find-and-add-modules=false` turns it off).
- Jackson 3 throws **unchecked** exceptions (`JacksonException` extends `RuntimeException`), so `throws JsonProcessingException` boilerplate disappears.

```java
@Bean
JsonMapperBuilderCustomizer jsonCustomizer() {
    return builder -> builder
            .disable(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES)
            .changeDefaultPropertyInclusion(incl -> incl.withValueInclusion(JsonInclude.Include.NON_NULL));
}
```

## How does API versioning work in Spring Boot 4?

Spring Framework 7 adds first-class API versioning. You map the same path to different handler methods with the `version` attribute, then tell Spring where to read the version from: a header, query parameter, path segment or media-type parameter.

```yaml
spring:
  mvc:
    apiversion:
      use:
        header: X-API-Version     # or query-parameter / path-segment / media-type-parameter
      default: 1.0
```

```java
@RestController
@RequestMapping("/api/accounts")
class AccountController {

    @GetMapping(path = "/{id}", version = "1.0")
    AccountV1 getV1(@PathVariable String id) { ... }

    @GetMapping(path = "/{id}", version = "2.0+")   // 2.0 and any later version
    AccountV2 getV2(@PathVariable String id) { ... }
}
```

- Unsupported versions are rejected with **400 Bad Request**.
- For full control, define `ApiVersionResolver`, `ApiVersionParser` or `ApiVersionDeprecationHandler` beans (the last one can add `Deprecation`/`Sunset` headers), or override `WebMvcConfigurer.configureApiVersioning`.
- WebFlux uses `spring.webflux.apiversion.*`. `RestClient`, `WebClient` and HTTP service clients can **send** a version too.

## What are HTTP service clients (@HttpExchange + @ImportHttpServices) in Spring Boot 4?

You declare a Java interface, and Spring generates the HTTP client, much like Feign but built into the framework. Spring Boot 4 auto-configures these clients and lets you group them and configure each group with properties.

```java
public interface SalesClient {
    @GetExchange("/leads/{id}")
    Lead get(@PathVariable String id);

    @PostExchange("/leads")
    Lead create(@RequestBody NewLead lead);
}

@SpringBootApplication
@ImportHttpServices(group = "sales", types = SalesClient.class)
class App { }
```

```properties
spring.http.serviceclient.sales.base-url=https://sales.example.com
spring.http.serviceclient.sales.connect-timeout=2s
spring.http.serviceclient.sales.read-timeout=5s
```

Inject `SalesClient` like any bean. Clients are backed by `RestClient` by default (or `WebClient`), and you customise a group with a `RestClientHttpServiceGroupConfigurer` bean, for example to add auth headers. This replaces the manual `HttpServiceProxyFactory` setup needed in Boot 3.

## What resilience features are built into Spring Framework 7 / Spring Boot 4?

Retry and concurrency limiting moved into the core framework (package `org.springframework.resilience`), replacing the separate Spring Retry project:

```java
@Configuration
@EnableResilientMethods
class ResilienceConfig { }

@Service
class PricingClient {

    @Retryable(includes = HttpServerErrorException.class, maxAttempts = 3,
               delay = 200, multiplier = 2, jitter = 50)
    public Price fetch(String sku) { ... }

    @ConcurrencyLimit(10)            // at most 10 concurrent calls (a simple bulkhead)
    public Report heavyReport() { ... }
}
```

- `maxAttempts` counts **retries only** (Spring Retry counted the first call too).
- Retry advice always runs **outside** `@Transactional`, so each attempt gets a fresh transaction.
- It works with reactive return types too, and there is a programmatic `RetryTemplate` in `org.springframework.core.retry`.
- Circuit breakers and rate limiters still come from **Resilience4j**.

## What changed for testing in Spring Boot 4?

- `@MockBean` and `@SpyBean` are **removed**: use `@MockitoBean` and `@MockitoSpyBean` (from Spring Framework). They can't be fields in `@Configuration` classes, but they can be declared on the test class: `@MockitoBean(types = {OrderService.class, UserService.class})`.
- `@SpringBootTest` no longer auto-configures **MockMvc**: add `@AutoConfigureMockMvc`.
- `@SpringBootTest` no longer provides `TestRestTemplate`/`WebTestClient`: add `@AutoConfigureTestRestTemplate`, or use the new **`RestTestClient`** (`@AutoConfigureRestTestClient`), which works both against MockMvc and a running server.
- Use per-technology test starters, e.g. `spring-boot-starter-webmvc-test` for `@WebMvcTest`, and `spring-boot-starter-security-test` for `@WithMockUser`.
- Testcontainers 2 and JUnit 6 baseline. `@ServiceConnection` still wires containers automatically.

```java
@SpringBootTest
@AutoConfigureRestTestClient
class AccountApiTest {

    @Autowired RestTestClient client;
    @MockitoBean SalesClient salesClient;

    @Test
    void returnsAccount() {
        client.get().uri("/api/accounts/42").exchange()
              .expectStatus().isOk()
              .expectBody().jsonPath("$.id").isEqualTo("42");
    }
}
```

## What is JSpecify null safety and why does it matter in Spring Boot 4?

Spring Framework 7 and Boot 4 annotate their APIs with **JSpecify** (`@NullMarked` packages, `@Nullable` on what may be null) instead of the old `org.springframework.lang.Nullable`.

- Kotlin reads these annotations, so Spring APIs now have accurate nullable/non-null Kotlin types. Code that compiled before may now need `?` or null checks.
- Java builds can enforce them with NullAway / Error Prone to catch NPEs at compile time.
- Actuator endpoint parameters must use `org.jspecify.annotations.Nullable` to be optional.

## Which features were removed in Spring Boot 4?

- **Undertow** (not compatible with Servlet 6.1). Use Tomcat or Jetty.
- `@MockBean`/`@SpyBean`, and everything else deprecated during 3.x.
- Embedded "fully executable" jar **launch scripts** and the classic uber-jar loader.
- Dependency management for **Spring Retry** (use core `@Retryable`) and for reactive Pulsar.
- Built-in Spring Session Hazelcast/MongoDB support (now maintained by those vendors).
- Jackson 2 is still available only as a **deprecated** bridge (`spring-boot-jackson2`).

## Which notable changes landed in Spring Boot 4.1?

- **Spring gRPC**: write and test gRPC servers (stand-alone on Netty, or over HTTP/2 in the servlet container) and clients.
- **SSRF protection**: HTTP clients can use an `InetAddressFilter` to block calls to internal addresses.
- **Observability**: context (trace IDs, MDC) propagates into `@Async` methods; new OpenTelemetry properties (`management.opentelemetry.enabled`, sampler and limits); Kafka/Rabbit observation conventions are applied automatically.
- **Jackson**: common read/write features under `spring.jackson.read.*` / `write.*`, and factory customizers.
- `spring.config.import` can set the file encoding: `classpath:import.properties[encoding=utf-8]`.
- Spring Batch MongoDB support, `@RedisListener` auto-configuration, Docker Compose improvements and restored Spock support.

## What changed when moving from Spring Boot 2 to Spring Boot 3?

Spring Boot 3 moved to Spring Framework 6 and the Jakarta EE namespace, so imports such as javax.persistence and javax.validation become jakarta.persistence and jakarta.validation. It also raised the Java baseline, adopted newer dependency generations such as Hibernate 6 and Spring Security 6, and removed or changed deprecated configuration patterns.

A migration is more than changing imports. I first upgrade to the latest compatible 2.7 release, remove deprecations, inventory third-party dependencies, migrate configuration properties, update security configuration to SecurityFilterChain, validate Hibernate query and type behavior, run integration tests against the real database, and compare metrics and latency in a canary.

I keep the migration separate from unrelated feature changes and provide a rollback path because library upgrades can change defaults and generated SQL.

```java
// Spring Boot 3 / Jakarta imports
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Version;
import jakarta.validation.constraints.NotBlank;

@Entity
class BillingAccount {
    @Id
    private UUID id;

    @Version
    private long version;

    @NotBlank
    private String externalAccountId;
}
```

**Likely follow-up questions:**

- Why can Hibernate 6 change application behavior even when code compiles?
- What replaced WebSecurityConfigurerAdapter?
- How would you reduce risk in a Boot 2 to Boot 3 migration?

> **Senior signal:** Mention Jakarta, dependency behavior, security configuration, integration tests, generated SQL, and canary validation.
