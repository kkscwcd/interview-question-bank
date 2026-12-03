---
title: Auto-configuration & Starters
order: 1
---

## What is Spring Boot and how is it different from the Spring Framework?

Spring Framework provides the core features (dependency injection, AOP, MVC, transactions, data access), but you have to wire and configure everything yourself. Spring Boot is built on top of Spring and removes most of that setup:

- **Auto-configuration**: configures beans automatically based on what is on the classpath and in your properties.
- **Starters**: curated dependency sets such as `spring-boot-starter-webmvc` (called `spring-boot-starter-web` before Boot 4), with compatible versions managed for you.
- **Embedded server**: Tomcat or Jetty (or Reactor Netty for WebFlux) runs inside the app, so you ship a single executable JAR.
- **Production features**: Actuator health checks, metrics and externalized configuration.

In short, Spring is the toolbox and Spring Boot is the opinionated, ready-to-run setup of that toolbox.

**In more depth:**

Spring Framework is the foundation: dependency injection, AOP, transactions, data access, web frameworks, messaging, testing, and many other modules. Spring MVC is one web module inside that framework. It implements the servlet-based request pipeline around DispatcherServlet, controllers, handler mappings, message converters, validation, and view or response rendering.

Spring Boot is an opinionated way to assemble and run Spring applications. It adds starter dependency sets, auto-configuration, externalized configuration, executable packaging, embedded servers, and production features such as Actuator. It reduces setup code, but it does not replace Spring Framework or Spring MVC. A typical REST service is Spring Boot plus Spring MVC plus Spring Security plus a data or messaging stack.

A senior answer should also state that Boot's defaults are not magic. They are conditional bean definitions that can be inspected, customized, or replaced. Use Boot for fast, consistent delivery; understand the underlying Spring components when debugging startup, proxying, serialization, security filters, or transaction behavior.

**Key concepts:** @SpringBootApplication, starter dependencies, auto-configuration, embedded server, Actuator

> **Interview trap:** Do not say Spring Boot and Spring MVC are competing frameworks. Spring Boot can auto-configure Spring MVC.

**In more depth:**

Spring Framework provides the core container, dependency injection, AOP, transactions, data access, web stacks, messaging, and testing support. Spring MVC is the servlet-based web framework within Spring. Spring Boot is an opinionated way to assemble Spring applications with dependency starters, auto-configuration, external configuration, embedded servers, production endpoints, and executable packaging.

Boot does not replace Spring MVC. A typical REST application uses Spring Boot to configure and run an application that includes Spring MVC. The senior-level point is that Boot conventions are conditional and overridable: I can inspect the condition report, define my own bean, or exclude an auto-configuration when the default is not appropriate.

I use Boot because it standardizes setup and operational behavior, not because configuration disappears.

**Likely follow-up questions:**

- How does auto-configuration back off?
- How would you debug an unexpected bean?
- When would you choose WebFlux rather than MVC?

> **Senior signal:** Explain the layers and how defaults are selected and overridden. Do not say Spring Boot and Spring MVC are competing frameworks.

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

**In more depth:**

Auto-configuration classes are imported by Boot and guarded by conditions. They inspect classpath types, configured properties, application type, and beans already registered. Typical auto-configurations use @ConditionalOnClass to require a library and @ConditionalOnMissingBean to provide a default only when the application has not supplied one. Modern auto-configuration modules list classes in META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports.

When behavior is unexpected, inspect the condition evaluation report rather than guessing. Start with Boot debug mode or targeted logging for auto-configuration, then check which condition matched or did not match. Verify bean names and types through Actuator's beans and conditions endpoints when those endpoints are safely exposed. Read the actual auto-configuration source for the dependency version managed by your build.

To override Boot, define a supported customization bean, set a property, provide your own bean so the default backs off, or exclude the specific auto-configuration. Exclusion should be a last resort because it removes the whole configuration path.

**Key concepts:** @AutoConfiguration, @ConditionalOnClass, @ConditionalOnMissingBean, condition evaluation report

> **Interview trap:** Do not copy internal auto-configuration classes into application code. Their internals are not the public customization contract.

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
| `spring-boot-starter-webmvc` | Spring MVC, Jackson, embedded Tomcat (named `spring-boot-starter-web` before Boot 4) |
| `spring-boot-starter-webflux` | Reactive web stack with Netty |
| `spring-boot-starter-data-jpa` | Spring Data JPA, Hibernate, HikariCP |
| `spring-boot-starter-security` | Spring Security |
| `spring-boot-starter-validation` | Jakarta Bean Validation (Hibernate Validator) |
| `spring-boot-starter-actuator` | Health, metrics and monitoring endpoints |
| `spring-boot-starter-restclient` | `RestClient`, `RestTemplate` and HTTP service clients (Boot 4) |
| `spring-boot-starter-kafka` / `spring-boot-starter-amqp` | Kafka / RabbitMQ messaging (Kafka had no starter before Boot 4) |
| `spring-boot-starter-test` | JUnit 5, Mockito, AssertJ, Spring Test |

In **Spring Boot 4** every technology has its own starter **and a matching test starter**, for example `spring-boot-starter-webmvc` + `spring-boot-starter-webmvc-test`, or `spring-boot-starter-data-jpa` + `spring-boot-starter-data-jpa-test`. Each test starter brings in `spring-boot-starter-test`. Libraries that used to work with just the third-party jar now need their starter too, e.g. `spring-boot-starter-flyway` and `spring-boot-starter-liquibase`.

## How do you change the embedded server from Tomcat to Jetty?

Exclude Tomcat from the web starter and add the other server's starter:

```xml
<dependency>
  <groupId>org.springframework.boot</groupId>
  <artifactId>spring-boot-starter-webmvc</artifactId>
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

Undertow is **no longer supported in Spring Boot 4**, because it isn't compatible with the Servlet 6.1 baseline. The choices are Tomcat (default) and Jetty, or Reactor Netty for WebFlux.

## What happens when you call SpringApplication.run()?

1. Creates a `SpringApplication` and works out the application type (servlet, reactive or none).
2. Prepares the `Environment`: loads `application.properties`/`.yml`, profile-specific files, environment variables and command-line arguments.
3. Prints the banner and creates the right `ApplicationContext` (for example `AnnotationConfigServletWebServerApplicationContext`).
4. Loads bean definitions: component scanning plus auto-configuration.
5. **Refreshes** the context: instantiates singleton beans, runs `BeanPostProcessor`s and starts the embedded web server.
6. Calls all `CommandLineRunner` and `ApplicationRunner` beans.
7. Publishes events along the way (`ApplicationStartingEvent`, `ApplicationEnvironmentPreparedEvent`, `ApplicationStartedEvent`, `ApplicationReadyEvent`). Listen for `ApplicationReadyEvent` to run code once the app is fully up.

**In more depth:**

@SpringBootApplication is a convenience annotation that combines @SpringBootConfiguration, @EnableAutoConfiguration, and @ComponentScan. @SpringBootConfiguration is a specialized @Configuration; component scanning starts from the package of the application class unless configured otherwise; auto-configuration contributes beans based on the classpath, existing beans, properties, and environment.

At a high level, SpringApplication.run() prepares the environment, reads command-line and configuration properties, determines the application context type, applies registered initializers and listeners, loads the primary configuration sources, refreshes the context, and starts the embedded web server when applicable. During refresh, Spring creates bean definitions, runs bean factory and bean post-processors, instantiates non-lazy singletons, performs dependency injection, and invokes lifecycle callbacks. After startup, ApplicationRunner and CommandLineRunner beans are called.

Implementation details change by version, so explain the lifecycle rather than memorizing private methods. For startup diagnosis, use condition evaluation output, startup metrics, debug logging, and Actuator startup information where enabled.

**Key concepts:** @SpringBootConfiguration, @EnableAutoConfiguration, @ComponentScan, ApplicationRunner, CommandLineRunner

> **Interview trap:** Component scanning does not search the entire classpath. Package placement of the main class matters.

```java
@SpringBootApplication
public class UserServiceApplication {
    public static void main(String[] args) {
        SpringApplication.run(UserServiceApplication.class, args);
    }
}
```

**In more depth:**

@SpringBootApplication combines @SpringBootConfiguration, @EnableAutoConfiguration, and @ComponentScan. Auto-configuration imports candidate configuration classes and activates beans conditionally based on the classpath, existing beans, properties, and application type.

SpringApplication.run prepares the environment, loads property sources and profiles, creates the appropriate ApplicationContext, applies initializers and listeners, registers configuration classes, refreshes the context, starts the embedded server when applicable, and invokes runners. During refresh, Spring creates bean definitions, runs post-processors, instantiates non-lazy singletons, performs dependency injection, and starts lifecycle components.

For startup failures, I inspect the root cause, condition evaluation report, bean graph, configuration properties, and startup metrics instead of treating the framework as a black box.

**Likely follow-up questions:**

- What is the difference between a BeanFactoryPostProcessor and a BeanPostProcessor?
- When are CommandLineRunner and ApplicationRunner invoked?
- How does @ConditionalOnMissingBean support customization?

> **Senior signal:** Show that you understand context refresh and conditional configuration. Exact internal class names are less important than the lifecycle.
