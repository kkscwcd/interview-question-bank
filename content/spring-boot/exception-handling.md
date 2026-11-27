---
title: Exception Handling
order: 5
---

## How do you handle exceptions globally in a Spring Boot REST API?

Create a class annotated with `@RestControllerAdvice` and add `@ExceptionHandler` methods. They apply to all controllers.

```java
@RestControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(OrderNotFoundException.class)
    @ResponseStatus(HttpStatus.NOT_FOUND)
    public ProblemDetail handleNotFound(OrderNotFoundException ex) {
        ProblemDetail pd = ProblemDetail.forStatusAndDetail(HttpStatus.NOT_FOUND, ex.getMessage());
        pd.setTitle("Order not found");
        pd.setProperty("orderId", ex.getOrderId());
        return pd;
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<ProblemDetail> handleValidation(MethodArgumentNotValidException ex) {
        Map<String, String> errors = new LinkedHashMap<>();
        ex.getBindingResult().getFieldErrors()
          .forEach(fe -> errors.put(fe.getField(), fe.getDefaultMessage()));
        ProblemDetail pd = ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST, "Validation failed");
        pd.setProperty("errors", errors);
        return ResponseEntity.badRequest().body(pd);
    }

    @ExceptionHandler(Exception.class)
    public ProblemDetail handleUnexpected(Exception ex) {
        log.error("Unexpected error", ex);            // log the details, don't leak them
        return ProblemDetail.forStatusAndDetail(HttpStatus.INTERNAL_SERVER_ERROR, "Something went wrong");
    }
}
```

The most specific handler wins: `OrderNotFoundException` is handled by its own method, and anything else falls through to `Exception`.

## What is the difference between @ControllerAdvice and @RestControllerAdvice?

`@RestControllerAdvice` = `@ControllerAdvice` + `@ResponseBody`, so handler return values are written as the response body (JSON). Use `@ControllerAdvice` in MVC apps that return views. Both can be limited to some controllers with `basePackages`, `assignableTypes` or `annotations`, e.g. `@RestControllerAdvice(basePackages = "com.acme.api")`.

## What is ProblemDetail (RFC 9457) and how do you enable it?

`ProblemDetail` is Spring 6's standard error body, following RFC 9457 (formerly RFC 7807):

```json
{
  "type": "about:blank",
  "title": "Order not found",
  "status": 404,
  "detail": "Order 42 does not exist",
  "instance": "/api/orders/42",
  "orderId": 42
}
```

- Return `ProblemDetail` from an `@ExceptionHandler`, or throw `ErrorResponseException` (or a subclass).
- Set `spring.mvc.problemdetails.enabled=true` to make Spring's built-in exceptions (validation, 404, 405, unsupported media type…) return ProblemDetail too.
- Or extend `ResponseEntityExceptionHandler` in your advice class; it already handles all standard Spring MVC exceptions in ProblemDetail format and you override only what you need.

## What are the ways to return an HTTP error status from a controller?

1. **Throw a custom exception** and map it in `@RestControllerAdvice` (recommended for business errors).
2. Annotate the exception class with **`@ResponseStatus(HttpStatus.NOT_FOUND)`**: simple, but you can't customize the body much.
3. Throw **`ResponseStatusException`**: quick for one-off cases, e.g. `throw new ResponseStatusException(HttpStatus.CONFLICT, "Email already used");`.
4. Return **`ResponseEntity`** with the status explicitly: `return ResponseEntity.status(HttpStatus.CONFLICT).body(problem);`.

## What does Spring Boot do with an exception that no handler catches?

The request is forwarded to `/error`, handled by `BasicErrorController`. It returns a JSON error (timestamp, status, error, path) for API clients, or the "Whitelabel Error Page" for browsers.

You can tune it with:

```yaml
server:
  error:
    include-message: always        # default: never
    include-binding-errors: always
    include-stacktrace: never      # never expose stack traces in production
```

To customize it fully, add an `ErrorController` bean or error pages such as `src/main/resources/templates/error/404.html`.

## Why doesn't @ControllerAdvice catch exceptions thrown in a Filter?

Filters run **before** the `DispatcherServlet`, and `@ControllerAdvice` only covers exceptions thrown inside Spring MVC (controllers, interceptors, argument resolution). For filters:

- Catch the exception in the filter and write the error response yourself, or
- Inject the `HandlerExceptionResolver` and delegate, so your advice handles it:

```java
@Component
class ApiKeyFilter extends OncePerRequestFilter {
    private final HandlerExceptionResolver resolver;

    ApiKeyFilter(@Qualifier("handlerExceptionResolver") HandlerExceptionResolver resolver) {
        this.resolver = resolver;
    }

    protected void doFilterInternal(HttpServletRequest req, HttpServletResponse res, FilterChain chain)
            throws ServletException, IOException {
        try {
            validateApiKey(req);
            chain.doFilter(req, res);
        } catch (InvalidApiKeyException ex) {
            resolver.resolveException(req, res, null, ex);    // handled by @RestControllerAdvice
        }
    }
}
```

Spring Security exceptions are handled by its own `AuthenticationEntryPoint` (401) and `AccessDeniedHandler` (403).

## Should custom exceptions be checked or unchecked in Spring applications?

Prefer **unchecked** exceptions (extend `RuntimeException`):

- They don't pollute method signatures through every layer.
- `@Transactional` rolls back automatically only for unchecked exceptions (and `Error`s).
- `@RestControllerAdvice` can map them to HTTP responses centrally.

A common pattern is a base `BusinessException` with an error code, and subclasses such as `OrderNotFoundException` and `InsufficientStockException`.

## How do you handle exceptions in @Async methods and scheduled tasks?

Exceptions in `@Async void` methods are not returned to the caller. Implement `AsyncUncaughtExceptionHandler` to log or alert:

```java
@Configuration
@EnableAsync
class AsyncConfig implements AsyncConfigurer {
    public AsyncUncaughtExceptionHandler getAsyncUncaughtExceptionHandler() {
        return (ex, method, params) -> log.error("Async failure in {}", method.getName(), ex);
    }
}
```

For `@Async` methods returning `CompletableFuture`, the caller handles errors with `exceptionally()` or `handle()`. For `@Scheduled` methods, wrap the body in try/catch or set an `ErrorHandler` on the `TaskScheduler`; otherwise the error is only logged.
