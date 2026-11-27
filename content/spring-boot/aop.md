---
title: AOP: Aspects & Advice
order: 9
---

## What is AOP and what are its key terms?

Aspect-Oriented Programming separates **cross-cutting concerns** (logging, security, transactions, metrics, retries) from business code.

| Term | Meaning |
|---|---|
| **Aspect** | A class that holds cross-cutting logic (`@Aspect`) |
| **Join point** | A point in execution where an aspect can run. In Spring AOP it is always a **method call** |
| **Pointcut** | An expression that selects join points, e.g. "all public methods in `..service..`" |
| **Advice** | The code that runs at the selected join points (before, after, around) |
| **Target** | The original object being advised |
| **Proxy** | The object Spring creates to wrap the target and apply advice |
| **Weaving** | Linking aspects with targets. Spring does it at runtime with proxies; AspectJ can do it at compile or load time |

`@Transactional`, `@Cacheable`, `@Async` and `@PreAuthorize` are all built on Spring AOP.

## What types of advice are there? Give an example of each.

Add `spring-boot-starter-aop` (it brings in the AspectJ weaver that Spring AOP uses to read `@Aspect` classes).

```java
@Aspect
@Component
@Slf4j
public class ServiceAuditAspect {

    @Pointcut("execution(public * com.acme.orders.service..*(..))")
    void serviceMethods() { }

    @Before("serviceMethods()")
    public void before(JoinPoint jp) {
        log.info("Calling {} with {}", jp.getSignature().toShortString(), Arrays.toString(jp.getArgs()));
    }

    @AfterReturning(pointcut = "serviceMethods()", returning = "result")
    public void afterReturning(JoinPoint jp, Object result) {
        log.info("{} returned {}", jp.getSignature().getName(), result);
    }

    @AfterThrowing(pointcut = "serviceMethods()", throwing = "ex")
    public void afterThrowing(JoinPoint jp, Exception ex) {
        log.warn("{} failed: {}", jp.getSignature().getName(), ex.getMessage());
    }

    @After("serviceMethods()")                     // like finally: runs on success or failure
    public void after(JoinPoint jp) {
        log.debug("Finished {}", jp.getSignature().getName());
    }

    @Around("serviceMethods()")
    public Object around(ProceedingJoinPoint pjp) throws Throwable {
        long start = System.nanoTime();
        try {
            return pjp.proceed();                  // call the real method
        } finally {
            log.info("{} took {} ms", pjp.getSignature().getName(), (System.nanoTime() - start) / 1_000_000);
        }
    }
}
```

| Advice | Runs | Can change the result or stop the call? |
|---|---|---|
| `@Before` | Before the method | Only by throwing an exception |
| `@AfterReturning` | After a normal return | Can read the result, not replace it |
| `@AfterThrowing` | After an exception | Can't swallow it (it is still thrown) |
| `@After` | After either outcome | No |
| `@Around` | Around the call | **Yes**: can skip, retry, change arguments or the return value |

`@Around` is the most powerful. Always call `proceed()` (unless you mean to skip the method) and return its value.

## Write an aspect driven by a custom annotation.

```java
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface LogExecutionTime { }

@Aspect
@Component
public class ExecutionTimeAspect {

    @Around("@annotation(logExecutionTime)")
    public Object time(ProceedingJoinPoint pjp, LogExecutionTime logExecutionTime) throws Throwable {
        long start = System.currentTimeMillis();
        Object result = pjp.proceed();
        log.info("{} executed in {} ms", pjp.getSignature(), System.currentTimeMillis() - start);
        return result;
    }
}

@Service
class PricingService {
    @LogExecutionTime
    public BigDecimal quote(String sku) { return BigDecimal.TEN; }
}
```

Annotation-driven pointcuts are explicit and easy to understand, which is usually better than broad package-wide expressions.

## What pointcut designators can you use?

| Designator | Matches | Example |
|---|---|---|
| `execution` | Method signatures | `execution(* com.acme..*Service.find*(..))` |
| `within` | All methods in types/packages | `within(com.acme.orders..*)` |
| `@annotation` | Methods with an annotation | `@annotation(com.acme.Audited)` |
| `@within` | Methods in classes with an annotation | `@within(org.springframework.stereotype.Service)` |
| `args` | Methods by argument types | `args(java.lang.String, ..)` |
| `bean` (Spring only) | Beans by name | `bean(*Controller)` |
| `this` / `target` | By proxy / target type | `target(com.acme.Repository)` |

Combine them with `&&`, `||` and `!`, e.g. `"within(com.acme..*) && @annotation(Audited)"`. In `execution(* com.acme..*(..))`, the first `*` is any return type, `..` in the package means any sub-package, and `(..)` means any arguments.

## How does Spring AOP create proxies? JDK dynamic proxy vs CGLIB?

- **JDK dynamic proxy**: implements the target's interfaces. Works only through interfaces.
- **CGLIB proxy**: creates a subclass of the target class at runtime. Works without interfaces, but can't advise `final` classes or `final`/`private` methods.

Spring Boot defaults to **CGLIB** (`spring.aop.proxy-target-class=true`) so injection by class type always works.

## What are the limitations of Spring AOP?

- Only **method execution** join points on **Spring beans** (no field access, constructors, or objects created with `new`).
- **Self-invocation** isn't advised: `this.method()` skips the proxy.
- `private` methods, `final` methods and `final` classes can't be advised with CGLIB proxies.
- Slight runtime overhead per proxied call.

If you need more (field access, constructor join points, non-Spring objects), use full **AspectJ** with compile-time or load-time weaving.

## How do you control the order of multiple aspects?

Annotate aspects with `@Order` (or implement `Ordered`). A **lower value has higher precedence**: it runs first on the way in and last on the way out.

```java
@Aspect @Component @Order(1) class SecurityAspect { }
@Aspect @Component @Order(2) class LoggingAspect { }
```

For example, Spring's transaction advice runs at the lowest precedence by default, so an `@Order(1)` retry aspect wraps the transaction and each retry gets a fresh transaction.

## What are real-world uses of AOP in Spring Boot applications?

- Logging and auditing of service calls.
- Measuring execution time and publishing metrics (Micrometer's `@Timed` uses an aspect).
- Retries (`@Retryable` from Spring Retry) and circuit breakers (`@CircuitBreaker` from Resilience4j).
- Security checks (`@PreAuthorize`), transactions (`@Transactional`), caching (`@Cacheable`).
- Multi-tenancy (setting a tenant filter before repository calls) and masking sensitive data in logs.

## What is the difference between Spring AOP and AspectJ?

| Spring AOP | AspectJ |
|---|---|
| Proxy-based, weaves at runtime | Weaves bytecode at compile, post-compile or load time |
| Method execution join points only | Methods, constructors, field access, static initializers… |
| Spring beans only | Any Java object |
| No special compiler | Needs the AspectJ compiler or a weaving agent |
| Simpler, enough for most apps | More powerful and slightly faster at runtime |

Spring AOP uses AspectJ's annotations (`@Aspect`, `@Before`) and pointcut language, but not its weaver.
