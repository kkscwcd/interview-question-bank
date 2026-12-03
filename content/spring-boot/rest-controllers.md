---
title: REST APIs & Validation
order: 4
---

## What is the difference between @Controller and @RestController?

`@RestController` = `@Controller` + `@ResponseBody`. Every handler method's return value is written straight to the HTTP response body (usually as JSON via Jackson). With a plain `@Controller`, return values are treated as **view names** (Thymeleaf, JSP) unless the method is annotated `@ResponseBody`.

**In more depth:**

@Controller identifies an MVC controller. Its methods may return a logical view name, a ModelAndView, or a response body when @ResponseBody is added. @RestController is a composed annotation equivalent to @Controller plus @ResponseBody, so handler return values are normally serialized by an HttpMessageConverter into JSON, XML, text, or another negotiated representation.

Use @RestController for JSON APIs. Use @Controller when serving server-rendered views or when only selected methods return bodies. Both are discovered as components; neither is a client-side annotation.

For a senior answer, mention that the controller should remain thin: translate transport input into application commands, validate it, invoke a service, and map the result to an HTTP response. Transactions and broker publishing generally belong in service or integration components, not in request mapping methods.

**Key concepts:** @Controller, @RestController, @ResponseBody, HttpMessageConverter

> **Interview trap:** Returning a Java object from a plain @Controller does not automatically mean JSON unless response-body semantics are active.

## Write a simple REST controller with the common annotations.

```java
@RestController
@RequestMapping("/api/orders")
@RequiredArgsConstructor
public class OrderController {

    private final OrderService service;

    @GetMapping("/{id}")
    public OrderDto get(@PathVariable Long id) {
        return service.findById(id);
    }

    @GetMapping
    public Page<OrderDto> search(@RequestParam(defaultValue = "NEW") OrderStatus status,
                                 Pageable pageable) {
        return service.search(status, pageable);
    }

    @PostMapping
    public ResponseEntity<OrderDto> create(@Valid @RequestBody CreateOrderRequest request) {
        OrderDto created = service.create(request);
        URI location = URI.create("/api/orders/" + created.id());
        return ResponseEntity.created(location).body(created);   // 201 + Location header
    }

    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void delete(@PathVariable Long id) {
        service.delete(id);
    }
}
```

- `@PathVariable` reads `/orders/{id}`, `@RequestParam` reads `?status=NEW`, `@RequestBody` reads the JSON body, and `@RequestHeader` reads a header.
- `ResponseEntity` gives full control of the status, headers and body.

## How do you validate request data?

Add `spring-boot-starter-validation`, put Jakarta Bean Validation constraints on the DTO and mark the parameter `@Valid`:

```java
public record CreateOrderRequest(
        @NotBlank String customerId,
        @NotEmpty List<@Valid OrderLine> lines,
        @Email String notifyEmail) { }

public record OrderLine(@NotBlank String sku, @Positive int quantity) { }
```

If validation fails, Spring throws `MethodArgumentNotValidException`, which you turn into a 400 response in a `@RestControllerAdvice` (see Exception Handling). For `@PathVariable`/`@RequestParam` constraints, annotate the controller with `@Validated`. Since Spring 6.1, method validation on controllers is built in and raises `HandlerMethodValidationException`.

## What is the difference between a Filter and a HandlerInterceptor?

| `Filter` (Servlet) | `HandlerInterceptor` (Spring MVC) |
|---|---|
| Runs before the `DispatcherServlet` | Runs inside Spring MVC, around the controller |
| Sees every request, including static files and errors | Only requests mapped to handlers |
| Knows nothing about which controller is called | Has access to the handler method |
| Good for security, CORS, logging, compression | Good for auth checks per endpoint, timing, adding model data |

```java
@Component
class TimingInterceptor implements HandlerInterceptor {
    public boolean preHandle(HttpServletRequest req, HttpServletResponse res, Object handler) {
        req.setAttribute("start", System.nanoTime());
        return true;                     // false stops the request
    }
    public void afterCompletion(HttpServletRequest req, HttpServletResponse res, Object handler, Exception ex) {
        long ms = (System.nanoTime() - (long) req.getAttribute("start")) / 1_000_000;
        log.info("{} took {} ms", req.getRequestURI(), ms);
    }
}

@Configuration
class WebConfig implements WebMvcConfigurer {
    private final TimingInterceptor timing;
    WebConfig(TimingInterceptor timing) { this.timing = timing; }
    public void addInterceptors(InterceptorRegistry registry) {
        registry.addInterceptor(timing).addPathPatterns("/api/**");
    }
}
```

## What is the difference between PUT and PATCH, and which HTTP status codes should a REST API return?

- **PUT** replaces the whole resource and is idempotent (sending it twice has the same effect).
- **PATCH** updates only the fields sent.
- **POST** creates a resource (not idempotent); **DELETE** removes one (idempotent).

Common status codes: `200 OK`, `201 Created` (with a `Location` header), `204 No Content`, `400 Bad Request` (validation), `401 Unauthorized` (not logged in), `403 Forbidden` (no permission), `404 Not Found`, `409 Conflict` (duplicate or version conflict), `422 Unprocessable Entity`, `500 Internal Server Error`, `503 Service Unavailable`.

**In more depth:**

PUT replaces the state of a resource at a known URI, or creates it there when the API permits. The client normally sends the complete representation. PUT is defined as idempotent: repeating the same request should have the same intended effect, even though audit timestamps or logs may differ.

PATCH applies a partial modification. The payload must have defined semantics, such as JSON Merge Patch or JSON Patch, or an explicit domain-specific command. PATCH is not automatically idempotent; setting status=ACTIVE can be idempotent, while incrementBalanceBy=10 is not. Document null-versus-absent behavior carefully.

For concurrent updates, use an entity version or ETag with If-Match, then return 412 or 409 when the precondition fails. For retrying non-idempotent operations such as payment or signup submission, accept an idempotency key and store the completed result against that key. Do not assume the HTTP method alone prevents duplicate side effects.

**Key concepts:** @PutMapping, @PatchMapping, ETag, If-Match, idempotency key

> **Interview trap:** Mapping a partial DTO with null fields onto an entity can accidentally erase data. Track field presence explicitly.

**In more depth:**

PUT replaces the representation at a known URI and is intended to be idempotent. PATCH applies a partial change; whether it is idempotent depends on the patch semantics. Setting status to CLOSED is idempotent, while incrementing a balance is not unless the operation has a unique identity.

For a retried create or charge request, the client sends an idempotency key. The server stores the key with request fingerprint and result under a unique constraint. A repeated request with the same key and same payload returns the original result; the same key with a different payload is rejected.

For lost-update protection, I expose an ETag derived from the entity version and require If-Match on mutation. A stale version returns 412 Precondition Failed or, by team convention, 409 Conflict. The database still enforces @Version because HTTP checks alone do not protect non-HTTP writers.

```java
@PatchMapping("/billing-accounts/{id}")
ResponseEntity<AccountResponse> update(
    @PathVariable UUID id,
    @RequestHeader("If-Match") String etag,
    @Valid @RequestBody UpdateAccountRequest request) {

    long expectedVersion = ETags.parseVersion(etag);
    AccountResponse result = service.update(id, expectedVersion, request);
    return ResponseEntity.ok()
        .eTag(ETags.fromVersion(result.version()))
        .body(result);
}
```

**Likely follow-up questions:**

- Where is an idempotency result stored and for how long?
- What should happen if the same key arrives with a different request body?
- Why use both ETag and database optimistic locking?

> **Senior signal:** Separate HTTP idempotency, business idempotency, and optimistic concurrency. They solve related but different problems.

## How do you enable CORS in a Spring Boot REST API?

Per controller or method with `@CrossOrigin(origins = "https://app.example.com")`, or globally:

```java
@Configuration
class CorsConfig implements WebMvcConfigurer {
    public void addCorsMappings(CorsRegistry registry) {
        registry.addMapping("/api/**")
                .allowedOrigins("https://app.example.com")
                .allowedMethods("GET", "POST", "PUT", "DELETE")
                .allowCredentials(true);
    }
}
```

If Spring Security is on the classpath, also enable it in the security chain with `http.cors(Customizer.withDefaults())`, otherwise the security filters reject the preflight `OPTIONS` request first.

## How do you handle file uploads in Spring Boot?

```java
@PostMapping(path = "/documents", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
public String upload(@RequestParam("file") MultipartFile file) throws IOException {
    storage.save(file.getOriginalFilename(), file.getInputStream());
    return "Uploaded " + file.getSize() + " bytes";
}
```

Set limits with `spring.servlet.multipart.max-file-size=10MB` and `spring.servlet.multipart.max-request-size=20MB`. Never trust the original filename; sanitize it before using it as a path.

## Compare @PathVariable, @RequestParam, JAX-RS @PathParam, and @QueryParam.

In Spring MVC, @PathVariable binds a URI template segment, such as /users/{userId}. Use it for resource identity or hierarchy. @RequestParam binds query-string or form parameters, such as /users?status=ACTIVE&page=0; it is appropriate for filtering, sorting, pagination, and optional controls.

@PathParam and @QueryParam belong to JAX-RS/Jakarta REST, not Spring MVC. Their concepts are similar, but mixing annotation families in one controller is a common interview mistake. Spring's modern HTTP service interface annotations can also use @PathVariable, @RequestParam, @RequestHeader, and @RequestBody on client interface methods.

Avoid verbs and operational details in resource paths where a resource model works. Validate path and query inputs, define defaults explicitly, and cap pagination sizes to prevent expensive requests.

**Key concepts:** Spring MVC @PathVariable, @RequestParam; JAX-RS @PathParam, @QueryParam

> **Interview trap:** @PathParam is not the Spring equivalent of @PathVariable; it is from a different API stack.

```java
@GetMapping("/users/{userId}")
UserResponse getUser(
    @PathVariable UUID userId,
    @RequestParam(defaultValue = "false") boolean includeHistory) {
    return userQueryService.get(userId, includeHistory);
}
```

## Explain @RequestBody, @ResponseBody, ResponseEntity, and content negotiation.

@RequestBody asks Spring MVC to read the HTTP body and convert it to the declared Java type through configured message converters. @ResponseBody performs the reverse for a return value. @RestController applies response-body behavior at class level. ResponseEntity\<T\> additionally gives the handler explicit control over status, headers, and body.

Content negotiation uses request metadata such as Content-Type and Accept to select converters and representations. A request with unsupported content can produce 415; an unacceptable response representation can produce 406. Define the API's supported media types deliberately rather than relying on accidental converter availability.

Do not expose persistence entities directly. Use request and response DTOs so the HTTP contract is stable, validation is clear, sensitive fields are not leaked, and lazy-loading behavior does not affect serialization. For large downloads or streaming, choose a streaming response mechanism instead of loading the entire payload into memory.

**Key concepts:** @RequestBody, @ResponseBody, ResponseEntity, consumes, produces, message converters

> **Interview trap:** @RequestBody does not itself validate the object. Add @Valid or @Validated where required.

## How do you implement request validation in Spring Boot, including cross-field rules?

Put Bean Validation constraints on a transport DTO and annotate the controller parameter with @Valid. Use @Validated when validation groups or method validation are needed. Common constraints include @NotNull, @NotBlank, @Size, @Email, @Pattern, @Positive, and nested @Valid.

For a rule involving several fields, create a class-level custom constraint and validator, or validate inside the application service when the rule requires database or domain state. Keep syntax validation separate from business invariants. A valid email format does not prove the email is unique; enforce uniqueness with a database constraint and translate the resulting conflict.

Return a stable error contract containing an error code, human-readable message, correlation ID, and field violations. Never return raw exception class names or stack traces. Also validate message payloads at event boundaries; Spring Kafka listeners, JMS listeners, and SQS handlers can invoke validation when correctly configured, but business validation still belongs in the domain flow.

**Key concepts:** @Valid, @Validated, Bean Validation constraints, custom constraint, method validation

> **Interview trap:** A pre-check such as existsByEmail() is race-prone without a database uniqueness constraint.

## Explain the HTTP status codes a senior backend engineer should use correctly.

Use 200 for a successful request with a representation, 201 for creation and preferably include a Location header, 202 when work is accepted but not complete, and 204 when success has no body. A conditional request may return 304.

Use 400 for malformed input, 401 when authentication is missing or invalid, and 403 when an authenticated principal lacks permission. Use 404 when the target resource is not found, 405 for an unsupported method, 409 for a state conflict such as duplicate unique data or version conflict, 412 for a failed precondition, 415 for unsupported media type, 422 for syntactically valid but semantically unprocessable input when that convention is chosen, and 429 for rate limiting.

Use 500 for an unexpected server fault, 502 when acting as a gateway received an invalid upstream response, 503 for temporary unavailability or overload, and 504 for an upstream timeout. Maintain a consistent policy; status codes alone are not enough, so include a stable error body and retry guidance where appropriate.

**Key concepts:** 201 plus Location, 202, 401 versus 403, 409, 429, 502, 503, 504

> **Interview trap:** Do not return 200 with { "success": false } for every failure. It breaks HTTP semantics and observability.

## Implement a production-quality saveEmployee() flow from controller to repository.

Use a request DTO with validation, a thin controller, a transactional service, a mapper, and a repository. Return 201 with the created resource location. Enforce business uniqueness in the database, not only with a prior lookup. Translate duplicate-key and domain exceptions into stable API errors.

The transaction should cover the database state change. If an integration event must be emitted, write an outbox row in the same transaction and publish it asynchronously; do not perform an uncoordinated database write followed by a broker send and call that atomic.

**Key concepts:** @RestController, @PostMapping, @Valid, @Service, @Transactional, @Repository

> **Interview trap:** Avoid returning the JPA entity directly, and do not place @Transactional on the controller as the default design.

```java
public record CreateEmployeeRequest(
    @NotBlank String name,
    @Email @NotBlank String email) {}

public record EmployeeResponse(UUID id, String name, String email) {}

@RestController
@RequestMapping("/employees")
class EmployeeController {
    private final EmployeeService service;

    EmployeeController(EmployeeService service) {
        this.service = service;
    }

    @PostMapping
    ResponseEntity<EmployeeResponse> create(
        @Valid @RequestBody CreateEmployeeRequest request) {
        EmployeeResponse created = service.create(request);
        URI location = URI.create("/employees/" + created.id());
        return ResponseEntity.created(location).body(created);
    }
}

@Service
class EmployeeService {
    private final EmployeeRepository repository;
    private final OutboxRepository outboxRepository;

    @Transactional
    public EmployeeResponse create(CreateEmployeeRequest request) {
        Employee employee = repository.save(
            Employee.create(request.name(), request.email()));
        outboxRepository.save(OutboxEvent.employeeCreated(employee));
        return EmployeeMapper.toResponse(employee);
    }
}

interface EmployeeRepository extends JpaRepository<Employee, UUID> {}
```

## How would you design a REST API for billing-account state?

I start from resources and business transitions rather than database tables. A billing account might expose GET /billing-accounts/{id}, POST /billing-accounts for creation, PATCH for permitted partial updates, and explicit commands such as POST /billing-accounts/{id}/close when the action has domain rules and audit meaning.

The request and response DTOs are versioned contracts, not JPA entities. Each mutation validates authorization, current state, idempotency key where needed, and expected version. Responses use appropriate status codes, a Location header for creation, and a stable problem-details error format. Sensitive fields are minimized and logs are redacted.

For long-running external synchronization, I return 202 Accepted with an operation ID only if processing is genuinely asynchronous. The client can query operation status, while the backend persists the workflow state and emits events or outbox messages.

**Likely follow-up questions:**

- When should an operation be modeled as a subresource or command?
- How would you expose asynchronous completion?
- Why should the API not return the JPA entity directly?

> **Senior signal:** Describe contract, state transition, concurrency, idempotency, security, and asynchronous status - not only endpoint naming.

## How do you evolve REST APIs without breaking consumers?

I prefer additive changes: new optional fields, new endpoints, and tolerant readers. I avoid changing field meaning, narrowing accepted values, reusing enum values, or making an optional field required. Unknown fields should be ignored where appropriate, and consumers should not depend on undocumented ordering.

Breaking changes require an explicit versioning and deprecation plan. I identify consumers, provide a compatibility window, publish examples and contract tests, measure old-version traffic, and remove the old path only after evidence shows it is safe. For internal APIs, versioning can be in path, header, media type, or schema governance; consistency across the organization matters more than one universal choice.

Database and event changes must be coordinated with the API rollout. Expand the storage and readers first, then writers, then contract obsolete fields later.

**Likely follow-up questions:**

- Is adding an enum value always backward compatible?
- How do you identify active consumers?
- What is consumer-driven contract testing?

> **Senior signal:** Compatibility is an operational process with telemetry and a rollout sequence, not only a version number in the URL.
