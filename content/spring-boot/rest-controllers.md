---
title: REST APIs & Validation
order: 4
---

## What is the difference between @Controller and @RestController?

`@RestController` = `@Controller` + `@ResponseBody`. Every handler method's return value is written straight to the HTTP response body (usually as JSON via Jackson). With a plain `@Controller`, return values are treated as **view names** (Thymeleaf, JSP) unless the method is annotated `@ResponseBody`.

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
