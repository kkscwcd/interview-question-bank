---
title: Auto-configuration & Starters
order: 1
---

## What is Spring Boot and how is it different from the Spring Framework?

Spring Framework provides the core features (dependency injection, AOP, MVC, transactions, data access), but you have to wire and configure everything yourself. Spring Boot is built on top of Spring and removes most of that setup:

- **Auto-configuration**: configures beans automatically based on what is on the classpath and in your properties.
- **Starters**: curated dependency sets such as `spring-boot-starter-web`, with compatible versions managed for you.
- **Embedded server**: Tomcat, Jetty or Undertow runs inside the app, so you ship a single executable JAR.
- **Production features**: Actuator health checks, metrics and externalized configuration.

In short, Spring is the toolbox and Spring Boot is the opinionated, ready-to-run setup of that toolbox.

## What does @SpringBootApplication do?

It is a convenience annotation that combines three annotations:

| Annotation | What it does |
|---|---|
| `@SpringBootConfiguration` | Marks the class as a configuration class (a specialised `@Configuration`) |
| `@EnableAutoConfiguration` | Turns on Spring Boot's auto-configuration |
| `@ComponentScan` | Scans the class's package and all sub-packages for components |

```java
@SpringBootApplication
public class OrderServiceApplication {
    public static void main(String[] args) {
        SpringApplication.run(OrderServiceApplication.class, args);
    }
}
```

Because component scanning starts at this class's package, put the main class in the root package (for example `com.acme.orders`) so all your sub-packages are scanned.

## How does Spring Boot auto-configuration work internally?

1. `@EnableAutoConfiguration` imports `AutoConfigurationImportSelector`.
2. The selector reads the list of auto-configuration classes from every JAR's `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports` file. Before Spring Boot 2.7 this list lived in `META-INF/spring.factories`.
3. Each auto-configuration class is a normal `@Configuration` (annotated `@AutoConfiguration`) guarded by **conditions** such as `@ConditionalOnClass` or `@ConditionalOnMissingBean`.
4. Spring evaluates the conditions. Only configurations whose conditions pass contribute beans.

For example, `DataSourceAutoConfiguration` only applies when a JDBC driver and `DataSource` class are on the classpath, and it backs off if you define your own `DataSource` bean.

```java
@AutoConfiguration
@ConditionalOnClass(DataSource.class)
@EnableConfigurationProperties(DataSourceProperties.class)
public class DataSourceAutoConfiguration {

    @Bean
    @ConditionalOnMissingBean          // your own DataSource bean wins
    DataSource dataSource(DataSourceProperties props) {
        return props.initializeDataSourceBuilder().build();
    }
}
```

The key idea: **your beans always take precedence**, and auto-configuration only fills the gaps.

## What are the most important @Conditional annotations?

| Annotation | Bean is created when… |
|---|---|
| `@ConditionalOnClass` / `@ConditionalOnMissingClass` | a class is / is not on the classpath |
| `@ConditionalOnBean` / `@ConditionalOnMissingBean` | a bean of that type does / does not already exist |
| `@ConditionalOnProperty` | a property has a given value, e.g. `@ConditionalOnProperty(name = "feature.audit.enabled", havingValue = "true")` |
| `@ConditionalOnWebApplication` / `@ConditionalOnNotWebApplication` | the app is / is not a web application |
| `@ConditionalOnResource` | a resource such as a file exists |
| `@ConditionalOnExpression` | a SpEL expression is true |
| `@Profile` | a Spring profile is active |

You can also write your own condition by implementing `Condition` and using `@Conditional(MyCondition.class)`.

## How do you exclude or disable a specific auto-configuration?

Use the `exclude` attribute or a property:

```java
@SpringBootApplication(exclude = { DataSourceAutoConfiguration.class })
public class App { }
```

```yaml
spring:
  autoconfigure:
    exclude:
      - org.springframework.boot.autoconfigure.jdbc.DataSourceAutoConfiguration
```

Often you don't need to exclude anything: defining your own bean of the same type makes the auto-configured one back off because of `@ConditionalOnMissingBean`.

## How can you see which auto-configurations were applied and why?

- Start the app with `--debug` (or `debug=true` in properties). Spring Boot prints a **Conditions Evaluation Report** listing positive matches, negative matches and the reason for each.
- With Actuator, call `GET /actuator/conditions` for the same report as JSON.
- `GET /actuator/beans` lists every bean in the context.

## How do you create your own auto-configuration or custom starter?

1. Create a configuration class annotated with `@AutoConfiguration` and guard the beans with conditions.
2. Register it in `src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports` (one fully-qualified class name per line).
3. Optionally bind settings with `@ConfigurationProperties`.
4. Package it as `acme-spring-boot-starter` (the starter module only brings in dependencies) plus an `acme-spring-boot-autoconfigure` module with the code.

```java
@AutoConfiguration
@ConditionalOnClass(AuditClient.class)
@EnableConfigurationProperties(AuditProperties.class)
public class AuditAutoConfiguration {

    @Bean
    @ConditionalOnMissingBean
    @ConditionalOnProperty(prefix = "acme.audit", name = "enabled", havingValue = "true", matchIfMissing = true)
    AuditClient auditClient(AuditProperties props) {
        return new AuditClient(props.getUrl());
    }
}
```

```text
# META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports
com.acme.audit.autoconfigure.AuditAutoConfiguration
```

Custom starters should be named `xxx-spring-boot-starter`. The `spring-boot-starter-*` prefix is reserved for official starters.

## What are Spring Boot starters? Name a few.

Starters are dependency descriptors that pull in everything needed for a feature, with versions managed by Spring Boot's BOM, so you don't hunt for compatible versions.

| Starter | Brings in |
|---|---|
| `spring-boot-starter-web` | Spring MVC, Jackson, embedded Tomcat |
| `spring-boot-starter-webflux` | Reactive web stack with Netty |
| `spring-boot-starter-data-jpa` | Spring Data JPA, Hibernate, HikariCP |
| `spring-boot-starter-security` | Spring Security |
| `spring-boot-starter-validation` | Jakarta Bean Validation (Hibernate Validator) |
| `spring-boot-starter-actuator` | Health, metrics and monitoring endpoints |
| `spring-boot-starter-test` | JUnit 5, Mockito, AssertJ, Spring Test |
| `spring-kafka` / `spring-boot-starter-amqp` | Kafka / RabbitMQ messaging |

## How do you change the embedded server from Tomcat to Jetty or Undertow?

Exclude Tomcat from the web starter and add the other server's starter:

```xml
<dependency>
  <groupId>org.springframework.boot</groupId>
  <artifactId>spring-boot-starter-web</artifactId>
  <exclusions>
    <exclusion>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-starter-tomcat</artifactId>
    </exclusion>
  </exclusions>
</dependency>
<dependency>
  <groupId>org.springframework.boot</groupId>
  <artifactId>spring-boot-starter-jetty</artifactId>
</dependency>
```

Server settings such as the port use the same properties for every server, e.g. `server.port=8081`.

## What happens when you call SpringApplication.run()?

1. Creates a `SpringApplication` and works out the application type (servlet, reactive or none).
2. Prepares the `Environment`: loads `application.properties`/`.yml`, profile-specific files, environment variables and command-line arguments.
3. Prints the banner and creates the right `ApplicationContext` (for example `AnnotationConfigServletWebServerApplicationContext`).
4. Loads bean definitions: component scanning plus auto-configuration.
5. **Refreshes** the context: instantiates singleton beans, runs `BeanPostProcessor`s and starts the embedded web server.
6. Calls all `CommandLineRunner` and `ApplicationRunner` beans.
7. Publishes events along the way (`ApplicationStartingEvent`, `ApplicationEnvironmentPreparedEvent`, `ApplicationStartedEvent`, `ApplicationReadyEvent`). Listen for `ApplicationReadyEvent` to run code once the app is fully up.

## What is new in Spring Boot 3 compared with Spring Boot 2?

- **Java 17 minimum** and Spring Framework 6.
- **Jakarta EE 9+**: packages moved from `javax.*` to `jakarta.*` (for example `jakarta.persistence.Entity`, `jakarta.servlet.Filter`).
- **Spring Security 6**: `WebSecurityConfigurerAdapter` is removed; you declare a `SecurityFilterChain` bean.
- **Observability** with Micrometer Observation and tracing (replacing Spring Cloud Sleuth).
- **GraalVM native images** supported out of the box.
- **ProblemDetail** (RFC 9457) support for error responses.
- Later 3.x releases added `RestClient` and `JdbcClient` (3.2), virtual threads via `spring.threads.virtual.enabled=true` (3.2, Java 21), Docker Compose and Testcontainers `@ServiceConnection` support (3.1).
