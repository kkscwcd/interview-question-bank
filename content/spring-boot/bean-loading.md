---
title: Bean Loading & Lifecycle
order: 3
---

## How does Spring Boot find and load beans?

Beans come from three places:

1. **Component scanning**: classes annotated with `@Component` or a stereotype (`@Service`, `@Repository`, `@Controller`, `@RestController`, `@Configuration`) in the main class's package and sub-packages.
2. **`@Bean` methods** inside `@Configuration` classes.
3. **Auto-configuration** classes listed in `AutoConfiguration.imports`, applied only when their conditions match.

Spring first collects **bean definitions** (metadata), runs `BeanFactoryPostProcessor`s that can change those definitions, then creates singleton beans eagerly at startup, resolving dependencies in the right order.

## What is the difference between @Component and @Bean?

| `@Component` | `@Bean` |
|---|---|
| Put on a **class** you own | Put on a **method** in a `@Configuration` class |
| Found by component scanning | Registered explicitly |
| One bean per class (normally) | Can create several beans of the same type |
| Can't be used for third-party classes | Ideal for third-party classes you can't annotate |

```java
@Configuration
class HttpConfig {
    @Bean
    RestClient paymentClient(RestClient.Builder builder) {
        return builder.baseUrl("https://pay.example.com").build();
    }
}
```

`@Service`, `@Repository` and `@Controller` are specialisations of `@Component`. `@Repository` also translates persistence exceptions into Spring's `DataAccessException`.

## What are the bean scopes in Spring?

| Scope | One instance per… |
|---|---|
| `singleton` (default) | Spring container |
| `prototype` | Every injection or `getBean()` call |
| `request` | HTTP request (web apps) |
| `session` | HTTP session |
| `application` | `ServletContext` |
| `websocket` | WebSocket session |

```java
@Component
@Scope(ConfigurableBeanFactory.SCOPE_PROTOTYPE)
class ReportBuilder { }
```

Singletons must be thread-safe because they are shared by all requests. Keep them stateless.

## Explain the Spring bean lifecycle.

1. **Instantiate** the bean (constructor).
2. **Populate** dependencies (constructor, setter or field injection).
3. **Aware** callbacks: `BeanNameAware`, `ApplicationContextAware`, etc.
4. `BeanPostProcessor.postProcessBeforeInitialization()`.
5. **Initialize**: `@PostConstruct`, then `InitializingBean.afterPropertiesSet()`, then a custom `initMethod`.
6. `BeanPostProcessor.postProcessAfterInitialization()`. This is where AOP proxies (for `@Transactional`, `@Async`, aspects) are created.
7. Bean is **ready** to use.
8. On shutdown: `@PreDestroy`, then `DisposableBean.destroy()`, then a custom `destroyMethod`.

```java
@Component
class ConnectionPool {
    @PostConstruct
    void open()  { /* open connections */ }

    @PreDestroy
    void close() { /* release connections */ }
}
```

Prototype beans are not destroyed by Spring. You must clean them up yourself.

## What is the difference between BeanFactoryPostProcessor and BeanPostProcessor?

- **`BeanFactoryPostProcessor`** runs **before any bean is created** and works on bean *definitions*. Example: `PropertySourcesPlaceholderConfigurer` resolves `${...}` placeholders.
- **`BeanPostProcessor`** runs **for every bean instance** after it is created, before and after initialization. Example: `AutowiredAnnotationBeanPostProcessor`, and the AOP auto-proxy creator that wraps beans in proxies.

## Why is constructor injection recommended over field injection?

- Dependencies can be `final`, so the object is immutable and always fully initialized.
- Required dependencies are explicit, and the class is easy to unit test with `new MyService(mockRepo)` without Spring.
- Circular dependencies fail fast at startup instead of hiding.
- No reflection into private fields.

```java
@Service
public class OrderService {
    private final OrderRepository repository;
    private final PaymentClient paymentClient;

    // @Autowired is optional when there is a single constructor
    public OrderService(OrderRepository repository, PaymentClient paymentClient) {
        this.repository = repository;
        this.paymentClient = paymentClient;
    }
}
```

Use setter injection only for optional dependencies.

## How do you handle multiple beans of the same type?

If two beans implement `NotificationSender`, injecting `NotificationSender` fails with `NoUniqueBeanDefinitionException`. Options:

- **`@Primary`** marks the default bean.
- **`@Qualifier("smsSender")`** picks a specific one by name.
- Inject **all** of them as `List<NotificationSender>` or `Map<String, NotificationSender>` (key = bean name), which is handy for strategy patterns.

```java
@Service
class AlertService {
    private final Map<String, NotificationSender> senders;

    AlertService(Map<String, NotificationSender> senders) { this.senders = senders; }

    void send(String channel, String msg) { senders.get(channel + "Sender").send(msg); }
}
```

## What is lazy initialization? When would you use it?

By default, singleton beans are created at startup, so configuration errors show up immediately. With lazy initialization a bean is created the first time it is needed.

- Per bean: `@Lazy` on the class, the `@Bean` method or the injection point.
- Globally: `spring.main.lazy-initialization=true`.

Lazy init speeds up startup (useful in development and tests) but moves errors to the first request and can make the first request slow. Most production apps keep eager initialization.

## How does Spring Boot handle circular dependencies?

Since Spring Boot 2.6, circular references are **prohibited by default** and startup fails with `BeanCurrentlyInCreationException` showing the cycle (A → B → A).

Fixes, best first:

1. **Redesign**: move the shared logic into a third bean, or use events.
2. Inject one side lazily: `@Lazy` on a constructor parameter or `ObjectProvider<B>`.
3. Last resort: `spring.main.allow-circular-references=true` (works only for setter/field injection).

**In more depth:**

A constructor cycle means the object graph is architecturally circular: service A requires B to exist, while B requires A. The best solution is to redesign the responsibilities. Extract the shared operation into a third service, introduce a domain interface, publish an internal event, or move orchestration to an application service that depends on both lower-level components.

@Lazy or ObjectProvider can break initialization by injecting a proxy or deferred lookup, but they should be treated as deliberate exceptions rather than the standard fix. Setter injection can also make a cycle constructible, yet it leaves objects mutable and can mask poor boundaries. Enabling global circular-reference support is an operational workaround, not a design improvement.

In an interview, draw the dependency graph and explain why the proposed extraction removes the cycle. This demonstrates architecture skill rather than knowledge of a single flag.

**Key concepts:** constructor injection, @Lazy, ObjectProvider, dependency inversion

> **Interview trap:** A circular dependency often signals mixed orchestration and domain responsibilities. Fix the boundary before changing container settings.

## How do you inject a prototype bean into a singleton bean?

A singleton is created once, so a prototype injected into it is also created only once. To get a new instance each time:

```java
@Service
class InvoiceService {
    private final ObjectProvider<ReportBuilder> reportBuilders;

    InvoiceService(ObjectProvider<ReportBuilder> reportBuilders) {
        this.reportBuilders = reportBuilders;
    }

    void generate() {
        ReportBuilder builder = reportBuilders.getObject();   // new prototype instance
    }
}
```

Alternatives are a `@Lookup` method or a scoped proxy (`@Scope(value = "prototype", proxyMode = ScopedProxyMode.TARGET_CLASS)`).

**In more depth:**

The default scope is singleton per ApplicationContext, not one object for the entire JVM. Other scopes include prototype and web-aware scopes such as request, session, and application. A prototype bean is created each time the container is asked for it, but Spring does not manage its full destruction lifecycle after handing it to the caller.

If a prototype is injected directly into a singleton constructor, that prototype is resolved once while the singleton is created. To obtain a fresh instance for each operation, inject ObjectProvider\<PrototypeType\> and call getObject(), use a scoped proxy, or use method injection with @Lookup. ObjectProvider is usually explicit and testable.

Question whether prototype scope is needed at all. Most services should be stateless singletons. Per-request state belongs in method-local variables or explicit request-scoped objects, not mutable fields on shared beans.

**Key concepts:** @Scope, ConfigurableBeanFactory.SCOPE_PROTOTYPE, ObjectProvider, @Lookup, scoped proxy

> **Interview trap:** Singleton beans must be thread-safe. Never keep request-specific mutable state in singleton fields.

## How can you control the order in which beans are created or run?

- **Dependencies** decide creation order automatically: if A needs B, B is created first.
- **`@DependsOn("flywayInitializer")`** forces another bean to be created first when there is no direct dependency.
- **`@Order` / `Ordered`** controls the order of beans in an injected `List`, and the order of runners, filters and aspects. It does not control creation order.
- `SmartLifecycle` with `getPhase()` controls start/stop order for components such as message listeners.

## What is the difference between ApplicationContext and BeanFactory?

`BeanFactory` is the basic container: it creates and wires beans lazily. `ApplicationContext` extends it and is what Spring Boot always uses. It adds eager singleton creation, event publishing (`ApplicationEventPublisher`), internationalization (`MessageSource`), resource loading, environment and profile support, and automatic registration of `BeanPostProcessor`s.

## What are @Configuration proxyBeanMethods and "lite" mode?

In a `@Configuration` class, Spring proxies the class with CGLIB so that calling one `@Bean` method from another returns the **same singleton** instead of creating a new object. With `@Configuration(proxyBeanMethods = false)` ("lite" mode) there is no proxy, so startup is faster, but inter-bean method calls create new instances. Spring Boot's own auto-configurations use `proxyBeanMethods = false` and pass dependencies as method parameters instead.

## Explain @Component, @Service, @Repository, @Controller, and @RestController. Can they be interchanged?

All are stereotypes used to register Spring-managed components, but they communicate different architectural intent. @Component is generic. @Service marks application or domain service logic. @Repository marks a persistence component and participates in Spring's persistence exception translation, converting supported provider exceptions into the DataAccessException hierarchy. @Controller marks an MVC controller. @RestController is effectively @Controller plus @ResponseBody, so return values are written to the HTTP response through message converters by default.

They may be discovered by component scanning, but using them interchangeably is poor design. Layer-specific stereotypes improve readability, architecture tests, AOP pointcuts, and tooling. A repository class should not be labeled as a controller merely because both become beans.

Also distinguish bean registration from behavior. Annotation presence alone may rely on framework infrastructure. For example, exception translation requires the relevant persistence post-processor, which Boot normally configures when the stack is present.

**Key concepts:** @Component, @Service, @Repository, @Controller, @RestController, DataAccessException

> **Interview trap:** @Controller does not automatically serialize every return value; use @ResponseBody or @RestController for response bodies.

**In more depth:**

They are stereotype annotations used for component scanning. @Service communicates application or domain-service intent. @Repository communicates persistence intent and participates in Spring persistence-exception translation. @Controller marks an MVC controller, while @RestController combines @Controller and @ResponseBody so return values are written through HTTP message converters.

They are technically related through @Component, but I do not use them interchangeably because semantics matter to maintainers, tooling, pointcuts, and framework behavior. A controller should remain thin, a service owns a use-case transaction, and a repository abstracts persistence access.

I also avoid placing business logic in a controller or returning JPA entities directly, because that couples the API contract to persistence and can trigger lazy-loading or data-exposure problems.

**Likely follow-up questions:**

- What exception translation does @Repository provide?
- What is the difference between @Controller and @RestController?
- Why should a controller not be the transaction boundary?

> **Senior signal:** Answer the exact annotation question first, then explain architectural boundaries.

## What is the difference between @Configuration, @Bean, and component scanning? What does proxyBeanMethods change?

Component scanning discovers annotated classes such as @Service and creates bean definitions automatically. @Bean is used on a factory method when you want explicit construction, need to configure a third-party class, or want precise control over the bean name and dependencies. @Configuration declares a class containing bean definitions and is itself a component stereotype.

With @Configuration(proxyBeanMethods = true), Spring can proxy the configuration class so a direct Java call from one @Bean method to another returns the container-managed bean rather than constructing a second object. With proxyBeanMethods = false, the class uses "lite" configuration semantics: direct method calls are normal Java calls. This avoids proxy overhead and is appropriate when bean methods receive dependencies as parameters and do not call one another.

The senior design preference is explicit constructor or method-parameter dependency injection rather than inter-bean method calls. That makes proxyBeanMethods = false safe, easier to understand, and friendly to ahead-of-time processing.

**Key concepts:** @Configuration, @Bean, proxyBeanMethods, component scanning

> **Interview trap:** Calling a @Bean method directly in lite mode can create an unmanaged extra instance.

```java
@Configuration(proxyBeanMethods = false)
class ClientConfiguration {
    @Bean
    RestClient salesRestClient(RestClient.Builder builder,
        SalesClientProperties properties) {
        return builder.baseUrl(properties.baseUrl()).build();
    }
}
```

## What is the preferred dependency injection style, and when do @Autowired, @Qualifier, and @Primary matter?

Prefer constructor injection for mandatory dependencies. It makes dependencies visible, supports immutability, enables simple unit tests, and prevents partially initialized objects. If a Spring bean has one constructor, @Autowired is normally unnecessary. Field injection hides dependencies and makes testing and object construction harder, so it should not be the default in production code.

When multiple beans implement the same type, use @Qualifier at the injection point for an explicit selection or @Primary on the common default. Injecting a collection such as List\<NotificationSender\> is useful for strategy patterns. Optional dependencies can use ObjectProvider\<T\> or an optional constructor parameter, but optionality should be deliberate.

@Resource primarily resolves by name and jakarta.inject.Inject is a standard alternative, but Spring's constructor injection plus qualifiers is usually clearer. Avoid resolving dependencies manually from ApplicationContext; that turns the container into a service locator and obscures design.

**Key concepts:** constructor injection, @Autowired, @Qualifier, @Primary, ObjectProvider

> **Interview trap:** Adding @Primary everywhere hides ambiguity. Qualify infrastructure clients explicitly when several brokers or data sources exist.

## Describe the Spring bean lifecycle and the roles of @PostConstruct, @PreDestroy, and bean post-processors.

After a bean definition is selected, Spring instantiates the object, populates dependencies, invokes awareness callbacks, and applies BeanPostProcessor callbacks before and after initialization. Initialization mechanisms include @PostConstruct, InitializingBean, and a configured init method. Before context shutdown, singleton destruction callbacks include @PreDestroy, DisposableBean, and configured destroy methods.

Many Spring features are implemented by post-processors. Annotation injection, validation, configuration class handling, persistence exception translation, and AOP proxy creation all depend on container infrastructure. This is why manually constructing an annotated class with new bypasses Spring behavior.

Avoid long network calls in @PostConstruct; they can block startup and make failure behavior hard to control. Prefer lifecycle components, readiness checks, application runners, or explicit initialization services. @PreDestroy is best effort during graceful shutdown and is not guaranteed after a hard kill.

**Key concepts:** @PostConstruct, @PreDestroy, BeanPostProcessor, SmartLifecycle, graceful shutdown

> **Interview trap:** Calling an AOP-annotated method from @PostConstruct can occur before the proxy is usable as expected.

## Why prefer constructor injection, and how do Spring bean scopes affect thread safety?

Constructor injection makes required dependencies explicit, supports immutability, fails fast, and allows unit tests to instantiate the class without Spring. Field injection hides dependencies and makes the class harder to construct and reason about.

A singleton bean is one instance per application context, not one per JVM or cluster. It is shared by many request threads, so it should normally be stateless or protect mutable state correctly. Prototype scope creates a new instance when requested from the container, but injecting it directly into a singleton resolves it only during singleton construction. For a fresh instance each time, use ObjectProvider, a scoped proxy, or redesign the state as a local object.

Request and session scopes are web-context concepts and should not be used to hide business state in a horizontally scaled service.

**Likely follow-up questions:**

- How do you resolve a circular constructor dependency?
- Why is a singleton service with a mutable HashMap dangerous?
- How do you obtain a new prototype instance from a singleton?

> **Senior signal:** Connect bean scope to concurrency and horizontal scaling, not only dependency-injection syntax.
