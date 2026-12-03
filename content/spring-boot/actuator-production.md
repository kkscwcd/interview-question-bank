---
title: Actuator, Caching, Async & Production
order: 12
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

## How do @EnableAsync and @Async work, and what are the common failure modes?

@EnableAsync activates asynchronous-method interception. Calling an @Async method through a Spring proxy submits the invocation to a TaskExecutor, so the caller can continue without running the work on its own thread. Return CompletableFuture\<T\> when the caller needs completion or failure; a void method has no normal channel for returning an exception and needs an AsyncUncaughtExceptionHandler plus monitoring.

Proxy rules apply. Self-invocation does not switch threads, a manually created object is not intercepted, and method visibility/interceptability matters. Transaction and security context do not automatically become a safe new transaction or authorization decision on another thread. Put the async boundary in a separate Spring bean and start the required transaction inside the async method.

Name the executor explicitly for critical workloads, for example @Async("emailExecutor"). Separate latency-sensitive work from bulk export or retry work so one queue cannot starve everything. Never use async merely to hide a slow dependency from an HTTP timeout.

**Key concepts:** @EnableAsync, @Async, TaskExecutor, CompletableFuture, proxy, separate bean

> **Interview trap:** An @Async method called through this.method() executes synchronously because the proxy is bypassed.

## How do you size and configure a ThreadPoolTaskExecutor safely?

Start with workload behavior and downstream capacity. CPU-bound work needs roughly the available cores, adjusted by measurement. I/O-bound work may use more concurrency because threads wait, but it must remain below database, HTTP, broker, and remote-service limits. Use arrival rate and service time to estimate required concurrency, then validate with load tests and tail latency.

Use a bounded queue. An unbounded queue can absorb an outage until memory or latency becomes unacceptable and may prevent the pool from ever growing beyond core size. Define core size, maximum size, queue capacity, thread name, shutdown behavior, and a rejection policy. CallerRunsPolicy can create useful backpressure for some producers but can also block a Kafka listener or web request, so choose it intentionally.

Propagate only required context through a TaskDecorator, such as trace/MDC and a carefully captured security context. Monitor active threads, pool size, queue depth, task duration, rejection count, and downstream saturation.

**Key concepts:** core pool, max pool, bounded queue, rejection policy, TaskDecorator, downstream capacity

> **Interview trap:** Increasing the executor to 200 threads while the database pool has 20 connections usually increases waiting and failure, not throughput.

```java
@Bean("salesExecutor")
ThreadPoolTaskExecutor salesExecutor() {
    ThreadPoolTaskExecutor executor = new ThreadPoolTaskExecutor();
    executor.setCorePoolSize(8);
    executor.setMaxPoolSize(24);
    executor.setQueueCapacity(200);
    executor.setThreadNamePrefix("sales-sync-");
    executor.setWaitForTasksToCompleteOnShutdown(true);
    executor.setAwaitTerminationSeconds(30);
    executor.setRejectedExecutionHandler(new ThreadPoolExecutor.AbortPolicy());
    executor.initialize();
    return executor;
}
```

## When would you use CompletableFuture, Reactor, or Java virtual threads?

Use CompletableFuture for a bounded number of independent asynchronous computations and composition through thenCompose, allOf, timeout, and exception stages. Always supply or control the executor for server workloads instead of silently using the common fork-join pool. Avoid blocking inside a small computation pool.

Use Reactor when the end-to-end stack is non-blocking and you need backpressure, streaming, cancellation, and rich asynchronous composition. A reactive controller does not make blocking JDBC or a blocking SDK non-blocking; isolate unavoidable blocking calls on an appropriate scheduler and limit concurrency.

Virtual threads, available with modern Java, simplify high-concurrency blocking-style code. Current Spring Boot versions can enable virtual-thread-backed task execution with spring.threads.virtual.enabled=true on Java 21 or later. They reduce the cost of waiting threads but do not increase CPU, database connections, remote quotas, or broker partitions. Keep bulkheads and timeouts.

**Key concepts:** CompletableFuture, Reactor, backpressure, virtual threads, Java 21+, controlled concurrency

> **Interview trap:** Replacing platform threads with virtual threads without limiting downstream calls can make overload arrive faster.

## How does @Scheduled behave in a cluster, and how do you prevent duplicate jobs?

@EnableScheduling activates methods annotated with @Scheduled. fixedDelay measures from completion to the next start, while fixedRate targets a start cadence and can overlap depending on scheduler capacity and task duration. A cron expression should include an explicit time zone when business time matters. Keep scheduled methods observable and avoid long blocking work on a single-thread scheduler.

Every application replica normally schedules the method, so a three-pod deployment can run the job three times. Choose one of three designs: make the operation idempotent and allow all replicas; acquire a database or distributed lock with expiry and fencing; or use a clustered scheduler such as Quartz or an external orchestrator. A lock without timeout can permanently block work after a crash; a lock without fencing can allow a stale owner to continue.

For event-driven systems, a scheduled poller is sometimes best replaced with a durable queue or outbox publisher. Use scheduling for time-based intent, not as a substitute for reliable event delivery.

**Key concepts:** @EnableScheduling, @Scheduled, fixed delay/rate, cron zone, cluster duplication, distributed lock

> **Interview trap:** A distributed lock prevents concurrent starts; it does not make a non-idempotent job safe after a crash and restart.

## How do you profile and diagnose a slow or unstable Spring Boot service in production?

Start with the symptom and a time window: latency percentile, error rate, throughput, queue lag/age, CPU, memory, GC pauses, thread count, connection pools, or dependency latency. Correlate logs, metrics, and traces through stable request/event and trace identifiers. Spring Boot Actuator and Micrometer expose health, metrics, observations, traces through configured exporters, plus diagnostic endpoints such as thread dumps; secure all management endpoints and expose only what operations needs.

For CPU or allocation problems, capture a bounded Java Flight Recorder profile and inspect it with Java Mission Control, or use an approved sampling profiler. For hangs, inspect thread dumps for blocked threads, deadlocks, pool starvation, or long socket/database waits. For memory growth, compare heap histograms or dumps, allocation rate, GC logs, cache/cardinality growth, and class-loader behavior. Heap dumps can contain secrets and personal data, so handle them as sensitive artifacts.

Trace into database plans, N+1 queries, lock waits, HTTP connection acquisition, Kafka/SQS/Solace backlog, executor queues, and serialization. Reproduce with a representative load test before tuning. Change one bottleneck at a time and verify p95/p99, resource usage, and error budget, not only average latency.

**Key concepts:** Actuator, Micrometer, logs/metrics/traces, JFR/JMC, thread dump, heap dump, p95/p99

> **Interview trap:** Enabling verbose debug logging during a high-volume incident can add I/O pressure and leak payloads without identifying the bottleneck.

## How do @Async and @Scheduled work, and how do you make them production safe?

@Async submits the proxied method invocation to a configured executor. It has the same proxy and self-invocation considerations as @Transactional. I avoid void return values when the caller needs failure visibility; CompletableFuture or an explicit job record is easier to observe.

@Scheduled triggers work on a schedule, but every service replica may execute it unless coordination is added. For singleton work I use a distributed lock, leader election, a database claim pattern, or an external scheduler. The job must be idempotent because failover can repeat execution.

Both need named executors, bounded capacity, metrics, timeouts, trace context, and graceful shutdown. Long-running batch work should not share the request executor.

```java
@Configuration
@EnableAsync
class AsyncConfiguration {
    @Bean("notificationExecutor")
    ThreadPoolTaskExecutor notificationExecutor() {
        ThreadPoolTaskExecutor e = new ThreadPoolTaskExecutor();
        e.setCorePoolSize(4);
        e.setMaxPoolSize(8);
        e.setQueueCapacity(200);
        e.setThreadNamePrefix("notification-");
        e.setRejectedExecutionHandler(new ThreadPoolExecutor.CallerRunsPolicy());
        e.initialize();
        return e;
    }
}

@Async("notificationExecutor")
public CompletableFuture<Void> sendNotification(Notification command) {
    notificationClient.send(command);
    return CompletableFuture.completedFuture(null);
}
```

**Likely follow-up questions:**

- What happens to an exception from an @Async void method?
- How do you prevent every Kubernetes replica from running the same scheduled job?
- How does transaction context behave across an async boundary?

> **Senior signal:** Call out the replica problem for scheduled jobs and the loss of thread-local transaction context across async work.

## How do you use Actuator, metrics, logs, and traces in a production service?

Actuator exposes operational endpoints and integrates with Micrometer observations. I expose only required endpoints, secure them, and separate liveness from readiness. Metrics describe rates, errors, latency, saturation, queue depth, retry count, duplicate events, dead-letter count, database-pool usage, and external dependency behavior.

Logs are structured and include service, environment, trace ID, correlation ID, account ID where permitted, event ID, and error classification. Sensitive financial or authentication data is redacted. Distributed traces connect inbound requests or messages to database and outbound calls, but high-cardinality business identifiers should not become metric tags.

A dashboard is not enough. Alerts must map to an action: elevated error ratio, growing consumer lag, exhausted connection pool, stale outbox, reconciliation mismatch, or SLO burn. I test monitors before relying on them during deployment.

**Likely follow-up questions:**

- What is the difference between a metric tag and a log field?
- Why is account ID a dangerous metric tag?
- Which endpoints should be exposed publicly?

> **Senior signal:** Discuss the three pillars together and connect each signal to a decision or runbook.

## How do graceful shutdown, liveness, readiness, and startup probes protect deployments?

Liveness answers whether the process is stuck and should be restarted. Readiness answers whether it should receive traffic. Startup protects slow-starting applications from premature liveness failure. A database outage should often make an instance unready, but blindly failing liveness on every dependency can create a restart storm.

During graceful shutdown, the platform first removes the instance from traffic, the application stops accepting new work, and in-flight requests or messages get a bounded completion window. Consumers stop polling before executors and connections are closed. Work that cannot finish must remain replayable through message redelivery or a persisted job state.

For Kubernetes, I align terminationGracePeriodSeconds, Spring shutdown timeout, load-balancer drain time, and message visibility or acknowledgement behavior. I test shutdown during active traffic rather than assuming it works.

**Likely follow-up questions:**

- Should readiness fail when an optional dependency is down?
- What happens to an SQS message during pod termination?
- Why can an aggressive liveness probe make an outage worse?

> **Senior signal:** Explain probe semantics and the full shutdown sequence. This demonstrates deployment awareness beyond application code.

SECTION 04 \| QUESTIONS 27-36
