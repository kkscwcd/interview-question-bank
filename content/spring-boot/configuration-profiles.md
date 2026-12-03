---
title: Configuration & Profiles
order: 2
---

## What is the order of precedence for Spring Boot configuration properties?

Later sources override earlier ones. The most commonly used, from lowest to highest priority:

1. Default properties (`SpringApplication.setDefaultProperties`)
2. `@PropertySource` on configuration classes
3. `application.properties` / `application.yml` inside the JAR
4. Profile-specific files inside the JAR (`application-prod.yml`)
5. `application.properties` / `.yml` outside the JAR (next to it, or in a `config/` folder)
6. Profile-specific files outside the JAR
7. OS environment variables (`SERVER_PORT=9090`)
8. Java system properties (`-Dserver.port=9090`)
9. `SPRING_APPLICATION_JSON`
10. Command-line arguments (`--server.port=9090`)

So a command-line argument beats an environment variable, which beats the packaged `application.yml`. Environment variables use **relaxed binding**: `SPRING_DATASOURCE_URL` maps to `spring.datasource.url`.

## What is the difference between @Value and @ConfigurationProperties?

| | `@Value` | `@ConfigurationProperties` |
|---|---|---|
| Binds | One property at a time | A whole group of properties under a prefix |
| Type safety | String-based, converted per field | Strongly typed POJO or record |
| Relaxed binding | Limited | Full (`max-size`, `maxSize`, `MAX_SIZE`) |
| Validation | No | Yes, with `@Validated` |
| SpEL | Yes (`#{...}`) | No |

```java
@ConfigurationProperties(prefix = "payment")
@Validated
public record PaymentProperties(
        @NotBlank String gatewayUrl,
        @Min(1) int retryCount,
        Duration timeout) { }
```

```yaml
payment:
  gateway-url: https://pay.example.com
  retry-count: 3
  timeout: 5s
```

Register it with `@EnableConfigurationProperties(PaymentProperties.class)` or `@ConfigurationPropertiesScan`. Prefer `@ConfigurationProperties` for groups of settings and use `@Value("${app.name}")` for a single value.

## How do Spring profiles work?

Profiles let you activate different beans and settings per environment.

- Activate: `spring.profiles.active=prod`, `--spring.profiles.active=prod` or `SPRING_PROFILES_ACTIVE=prod`.
- Profile-specific config: `application-dev.yml`, `application-prod.yml` override `application.yml`.
- Profile-specific beans:

```java
@Configuration
public class StorageConfig {

    @Bean
    @Profile("dev")
    FileStorage localStorage() { return new LocalFileStorage("/tmp/files"); }

    @Bean
    @Profile("!dev")
    FileStorage s3Storage(S3Client s3) { return new S3FileStorage(s3); }
}
```

You can also put several profiles in one YAML file, separated by `---`, using `spring.config.activate.on-profile: prod` in each section. Profile groups (`spring.profiles.group.prod=prod-db,prod-mq`) activate several profiles at once.

## What is the difference between CommandLineRunner and ApplicationRunner?

Both run once, right after the application context has started and before the app starts serving. The only difference is the argument type:

- `CommandLineRunner.run(String... args)` gets the raw arguments.
- `ApplicationRunner.run(ApplicationArguments args)` gets parsed arguments, with helpers like `getOptionValues("mode")` and `getNonOptionArgs()`.

```java
@Component
@Order(1)
class CacheWarmer implements ApplicationRunner {
    public void run(ApplicationArguments args) {
        if (args.containsOption("warm-cache")) { /* preload data */ }
    }
}
```

Use `@Order` to control the order when there are several runners.

## How do you keep secrets such as passwords out of application.yml?

- Use **environment variables** or command-line arguments and reference them: `spring.datasource.password=${DB_PASSWORD}`.
- Import config from outside the JAR: `spring.config.import=optional:file:/etc/app/secrets.properties` or a config tree (`configtree:/run/secrets/`) for Kubernetes/Docker secrets.
- Use a secrets manager: Spring Cloud Vault, AWS Secrets Manager or Azure Key Vault integrations.
- Never commit real secrets. Keep only placeholders in the repository.

## What is the difference between application.properties and application.yml?

Both hold the same configuration and you can use either (if both exist, `.properties` wins for the same key). YAML is hierarchical and easier to read for nested settings and lists. Properties files are flat `key=value` lines.

```properties
spring.datasource.url=jdbc:postgresql://localhost:5432/orders
spring.datasource.username=app
```

```yaml
spring:
  datasource:
    url: jdbc:postgresql://localhost:5432/orders
    username: app
```

## How do you change the server port or context path?

```yaml
server:
  port: 8081               # 0 picks a random free port
  servlet:
    context-path: /api
```

Or at runtime: `java -jar app.jar --server.port=8081`.

## Compare @ConfigurationProperties and @Value. How do you change the server port and validate configuration?

Use @ConfigurationProperties for a cohesive, typed group of settings. It supports relaxed binding, nested objects, metadata, constructor or record binding, and Bean Validation. Use @Value for an occasional simple value or expression, not for a large configuration surface. Typed properties fail earlier and are easier to test and refactor.

Externalized configuration can come from properties or YAML files, environment variables, command-line arguments, configuration trees, and other property sources. Exact precedence is version-specific, so do not claim that one source always wins without checking the Boot reference. In containerized systems, keep secrets outside source control and inject them through a secrets manager or mounted configuration.

Change the HTTP port with server.port, for example server.port=8081. Use server.address only when binding to a specific interface is required. For management endpoints, a separate management.server.port may be configured. Validate mandatory values with @Validated and constraints.

**Key concepts:** @ConfigurationProperties, @ConfigurationPropertiesScan, @Validated, server.port, management.server.port

> **Interview trap:** Do not use SpEL-heavy @Value expressions for business configuration; they are difficult to validate and operate.

```java
@ConfigurationProperties(prefix = "clients.sales")
@Validated
public record SalesClientProperties(
    @NotBlank String baseUrl,
    @NotNull Duration connectTimeout,
    @NotNull Duration readTimeout) {
}
```

## What is the difference between @Profile and the @Conditional... annotations?

@Profile activates a bean or configuration for named environment profiles such as dev, test, or prod. It is convenient for coarse environment differences, but excessive profile combinations become difficult to reason about. Prefer properties and feature-specific conditions when behavior is not truly an environment identity.

Boot's conditional annotations make registration depend on runtime facts. Common examples are @ConditionalOnClass, @ConditionalOnMissingBean, @ConditionalOnBean, @ConditionalOnProperty, @ConditionalOnResource, and web application conditions. These are the foundation of auto-configuration. A starter can configure a default client only when its library is present and can back off when the application supplies a custom bean.

A strong answer distinguishes activation from runtime branching. Conditions decide whether bean definitions exist during context construction. They are not a substitute for business feature flags that must change without restarting an application.

**Key concepts:** @Profile, @ConditionalOnClass, @ConditionalOnMissingBean, @ConditionalOnProperty

> **Interview trap:** Avoid using @Profile("prod") as a security control. Profiles are configuration selection, not authorization.

## How do you manage type-safe configuration, profiles, and secrets?

I bind related configuration into validated @ConfigurationProperties classes or records rather than scattering @Value strings. This provides type conversion, metadata, validation, and one place to define defaults. I use profiles sparingly for broad environment behavior and prefer external properties for values.

Secrets do not belong in source control, container images, or ordinary logs. They are supplied through the deployment platform or a secret manager, exposed with least privilege, rotated, and redacted. I fail startup for missing required configuration instead of discovering it on the first production request.

For a third-party integration, I configure base URL, connect and read timeouts, retry budget, credentials reference, and feature flags separately. The configuration object is immutable and validated.

```java
@Validated
@ConfigurationProperties(prefix = "sales.client")
public record SalesClientProperties(
    @NotBlank String baseUrl,
    @NotNull Duration connectTimeout,
    @NotNull Duration responseTimeout,
    @Min(0) int maxRetries) {}

@Configuration
@EnableConfigurationProperties(SalesClientProperties.class)
class SalesClientConfiguration {}
```

**Likely follow-up questions:**

- What is the difference between @Value and @ConfigurationProperties?
- How would you rotate a client secret without downtime?
- What configuration should be immutable after startup?

> **Senior signal:** Treat configuration as a validated contract. Mention secret rotation and redaction, not just application.yml.
