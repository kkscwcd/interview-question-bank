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

## How can you control the order in which beans are created or run?

- **Dependencies** decide creation order automatically: if A needs B, B is created first.
- **`@DependsOn("flywayInitializer")`** forces another bean to be created first when there is no direct dependency.
- **`@Order` / `Ordered`** controls the order of beans in an injected `List`, and the order of runners, filters and aspects. It does not control creation order.
- `SmartLifecycle` with `getPhase()` controls start/stop order for components such as message listeners.

## What is the difference between ApplicationContext and BeanFactory?

`BeanFactory` is the basic container: it creates and wires beans lazily. `ApplicationContext` extends it and is what Spring Boot always uses. It adds eager singleton creation, event publishing (`ApplicationEventPublisher`), internationalization (`MessageSource`), resource loading, environment and profile support, and automatic registration of `BeanPostProcessor`s.

## What are @Configuration proxyBeanMethods and "lite" mode?

In a `@Configuration` class, Spring proxies the class with CGLIB so that calling one `@Bean` method from another returns the **same singleton** instead of creating a new object. With `@Configuration(proxyBeanMethods = false)` ("lite" mode) there is no proxy, so startup is faster, but inter-bean method calls create new instances. Spring Boot's own auto-configurations use `proxyBeanMethods = false` and pass dependencies as method parameters instead.
