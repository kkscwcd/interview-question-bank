---
title: Actuator, Caching, Async & Production
order: 11
---

## What is Spring Boot Actuator? Which endpoints are most useful?

Actuator (`spring-boot-starter-actuator`) adds production-ready endpoints under `/actuator`:

| Endpoint | Shows |
|---|---|
| `/health` | Up/down status, including database, disk, broker checks. Used by load balancers and Kubernetes probes |
| `/info` | App version, git commit, custom info |
| `/metrics` | JVM, HTTP, database pool and custom metrics |
| `/prometheus` | Metrics in Prometheus format (needs `micrometer-registry-prometheus`) |
| `/loggers` | View and **change log levels at runtime** |
| `/env`, `/configprops` | Effective configuration (values are masked by default) |
| `/beans`, `/conditions`, `/mappings` | Beans, auto-configuration report, request mappings |
| `/threaddump`, `/heapdump` | Diagnostics |

Only `health` is exposed over HTTP by default. Expose others with `management.endpoints.web.exposure.include=health,info,prometheus` and protect them (see the Security topic).

## How do you write a custom health indicator?

```java
@Component
class PaymentGatewayHealthIndicator implements HealthIndicator {
    private final PaymentClient client;

    PaymentGatewayHealthIndicator(PaymentClient client) { this.client = client; }

    public Health health() {
        try {
            long ms = client.ping();
            return Health.up().withDetail("latencyMs", ms).build();
        } catch (Exception ex) {
            return Health.down(ex).build();
        }
    }
}
```

It appears as `paymentGateway` under `/actuator/health`. For Kubernetes, Spring Boot provides `/actuator/health/liveness` and `/actuator/health/readiness` probes; keep external dependencies out of the liveness check so a slow downstream service doesn't get your pod restarted.

## How do you add custom metrics with Micrometer?

```java
@Service
class OrderMetrics {
    private final Counter ordersPlaced;
    private final Timer paymentTimer;

    OrderMetrics(MeterRegistry registry) {
        this.ordersPlaced = Counter.builder("orders.placed").tag("channel", "web").register(registry);
        this.paymentTimer = Timer.builder("payment.duration").register(registry);
    }

    void recordOrder()              { ordersPlaced.increment(); }
    <T> T timePayment(Supplier<T> s) { return paymentTimer.record(s); }
}
```

Micrometer is a facade (like SLF4J for metrics) that exports to Prometheus, Datadog, New Relic, CloudWatch and others. You can also annotate methods with `@Timed` or `@Counted` when the `TimedAspect`/`CountedAspect` beans are registered.

## How does caching work in Spring Boot?

Enable it with `@EnableCaching` and annotate methods:

```java
@Service
class ProductService {

    @Cacheable(cacheNames = "products", key = "#sku")
    public ProductDto find(String sku) { return loadFromDb(sku); }      // runs only on a cache miss

    @CachePut(cacheNames = "products", key = "#product.sku")
    public ProductDto update(ProductDto product) { return save(product); }   // always runs, refreshes cache

    @CacheEvict(cacheNames = "products", key = "#sku")
    public void delete(String sku) { remove(sku); }
}
```

Spring Boot picks a provider from the classpath: Caffeine (local, in-memory), Redis (shared across instances), Hazelcast, or a simple `ConcurrentHashMap` by default. Always set expiry (TTL) and size limits, e.g. `spring.cache.caffeine.spec=maximumSize=10000,expireAfterWrite=10m`. Caching uses proxies, so self-invocation isn't cached.

## How do you run methods asynchronously with @Async?

```java
@Configuration
@EnableAsync
class AsyncConfig { }

@Service
class EmailService {
    @Async
    public CompletableFuture<Void> sendWelcome(String email) {
        mailSender.send(buildMessage(email));
        return CompletableFuture.completedFuture(null);
    }
}
```

- The method runs on a separate thread from Spring Boot's auto-configured `ThreadPoolTaskExecutor` (tune it with `spring.task.execution.pool.*`).
- Return `void` or `CompletableFuture<T>`.
- It must be called through the proxy: no self-invocation, and the method must be public.
- Thread-local context (security context, MDC, transaction) is not copied automatically; use a `TaskDecorator` to propagate MDC.

## How do you schedule tasks?

```java
@Configuration
@EnableScheduling
class SchedulingConfig { }

@Component
class Housekeeping {
    @Scheduled(fixedRate = 60_000)                       // every 60 s from the start of each run
    void refreshRates() { }

    @Scheduled(fixedDelay = 30_000, initialDelay = 10_000) // 30 s after the previous run finishes
    void retryFailedEmails() { }

    @Scheduled(cron = "0 0 2 * * *", zone = "Europe/London") // 02:00 every day
    void nightlyCleanup() { }
}
```

When several instances of the app run, each one executes the job. Use **ShedLock** (a database lock) or a single scheduler service so the job runs once across the cluster.

## How do you enable graceful shutdown?

```yaml
server:
  shutdown: graceful
spring:
  lifecycle:
    timeout-per-shutdown-phase: 30s
```

On SIGTERM, the server stops accepting new requests and waits up to 30 s for in-flight requests to finish before the context closes. Message listener containers (Kafka, RabbitMQ) also stop consuming and finish the current messages. In Kubernetes, also add a short `preStop` sleep so the pod is removed from the load balancer before shutdown begins.

## What are virtual threads and how do you enable them in Spring Boot?

Virtual threads (Java 21, Project Loom) are lightweight threads managed by the JVM. Blocking calls (JDBC, REST, file I/O) park the virtual thread instead of an expensive OS thread, so a simple blocking app can handle many more concurrent requests.

Set `spring.threads.virtual.enabled=true` (Spring Boot 3.2+). Tomcat, `@Async`, scheduling and message listeners then use virtual threads. Watch out for code that holds a lock inside `synchronized` blocks during blocking I/O (it "pins" the carrier thread on Java 21; fixed in Java 24), and remember that the database connection pool size is still the real limit on concurrent DB work.

## How do you package and deploy a Spring Boot application?

- **Executable JAR**: `mvn package` builds a fat JAR with an embedded server; run it with `java -jar app.jar`.
- **Docker image** without a Dockerfile: `mvn spring-boot:build-image` (Cloud Native Buildpacks), or a Dockerfile using the layered JAR (`java -Djarmode=tools -jar app.jar extract --layers`) so dependency layers are cached between builds.
- **GraalVM native image**: `mvn -Pnative native:compile` gives very fast startup and low memory, at the cost of longer builds and reflection limitations.
- **WAR**: extend `SpringBootServletInitializer` and deploy to an external Tomcat, only if you must.

## How do you configure logging in Spring Boot?

Spring Boot uses SLF4J with Logback by default.

```yaml
logging:
  level:
    root: INFO
    com.acme.orders: DEBUG
    org.hibernate.SQL: DEBUG
  file:
    name: logs/order-service.log
```

For more control, add `logback-spring.xml` (use the `-spring` name to get `<springProfile>` support). Since Spring Boot 3.4, `logging.structured.format.console=ecs` (or `logstash`, `gelf`) prints JSON logs for log platforms. Put a correlation or trace ID in the MDC so every log line of a request can be linked.
