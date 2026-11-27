---
title: RestTemplate, WebClient & RestClient
order: 10
---

## What are the options for calling REST APIs from Spring Boot?

| Client | Style | Status |
|---|---|---|
| `RestTemplate` | Synchronous, template methods | In maintenance mode: works, but no new features |
| `WebClient` | Reactive, non-blocking, fluent (WebFlux) | Recommended for reactive apps and high concurrency |
| `RestClient` (Spring 6.1 / Boot 3.2) | Synchronous, fluent API like WebClient | Recommended replacement for RestTemplate |
| HTTP interfaces (`@HttpExchange`) | Declarative Java interface | Built on RestClient or WebClient |
| OpenFeign (Spring Cloud) | Declarative interface | Popular in Spring Cloud projects |

For a new blocking (Spring MVC) app, use `RestClient`. For a WebFlux app, or when making many calls in parallel, use `WebClient`.

## How do you use RestTemplate? Show GET, POST and exchange.

Build it from the auto-configured `RestTemplateBuilder` so message converters and metrics are applied:

```java
@Configuration
class ClientConfig {
    @Bean
    RestTemplate inventoryRestTemplate(RestTemplateBuilder builder) {
        return builder
                .rootUri("https://inventory.example.com")
                .connectTimeout(Duration.ofSeconds(2))     // setConnectTimeout(...) before Boot 3.4
                .readTimeout(Duration.ofSeconds(5))
                .defaultHeader("X-Client", "order-service")
                .build();
    }
}

@Service
@RequiredArgsConstructor
class InventoryClient {
    private final RestTemplate restTemplate;

    StockDto getStock(String sku) {
        return restTemplate.getForObject("/api/stock/{sku}", StockDto.class, sku);
    }

    ReservationDto reserve(ReserveRequest request) {
        ResponseEntity<ReservationDto> response =
                restTemplate.postForEntity("/api/reservations", request, ReservationDto.class);
        return response.getBody();
    }

    List<StockDto> getAll(String token) {
        HttpHeaders headers = new HttpHeaders();
        headers.setBearerAuth(token);
        ResponseEntity<List<StockDto>> response = restTemplate.exchange(
                "/api/stock", HttpMethod.GET, new HttpEntity<>(headers),
                new ParameterizedTypeReference<List<StockDto>>() { });   // generic types need this
        return response.getBody();
    }
}
```

By default RestTemplate throws `HttpClientErrorException` for 4xx and `HttpServerErrorException` for 5xx. Catch them, or register a custom `ResponseErrorHandler`.

## How do you use WebClient? Show GET, POST, error handling and timeouts.

Add `spring-boot-starter-webflux`, then build clients from the auto-configured `WebClient.Builder`:

```java
@Configuration
class WebClientConfig {
    @Bean
    WebClient inventoryWebClient(WebClient.Builder builder) {
        HttpClient httpClient = HttpClient.create()
                .option(ChannelOption.CONNECT_TIMEOUT_MILLIS, 2000)
                .responseTimeout(Duration.ofSeconds(5));
        return builder
                .baseUrl("https://inventory.example.com")
                .clientConnector(new ReactorClientHttpConnector(httpClient))
                .defaultHeader(HttpHeaders.ACCEPT, MediaType.APPLICATION_JSON_VALUE)
                .build();
    }
}

@Service
@RequiredArgsConstructor
class InventoryClient {
    private final WebClient webClient;

    Mono<StockDto> getStock(String sku) {
        return webClient.get()
                .uri("/api/stock/{sku}", sku)
                .retrieve()
                .onStatus(status -> status.value() == 404,
                          resp -> Mono.error(new ProductNotFoundException(sku)))
                .onStatus(HttpStatusCode::is5xxServerError,
                          resp -> resp.bodyToMono(String.class)
                                      .map(body -> new InventoryUnavailableException(body)))
                .bodyToMono(StockDto.class)
                .retryWhen(Retry.backoff(3, Duration.ofMillis(300))
                                .filter(ex -> ex instanceof InventoryUnavailableException))
                .timeout(Duration.ofSeconds(6));
    }

    Mono<ReservationDto> reserve(ReserveRequest request) {
        return webClient.post()
                .uri("/api/reservations")
                .bodyValue(request)
                .retrieve()
                .bodyToMono(ReservationDto.class);
    }

    Flux<StockDto> getAll() {
        return webClient.get().uri("/api/stock").retrieve().bodyToFlux(StockDto.class);
    }
}
```

- `retrieve()` is the simple path; `exchangeToMono()` gives full access to the response (status, headers) when you need it.
- `bodyToMono` is for one object and `bodyToFlux` for a stream or list.
- Nothing happens until something **subscribes** (returned from a WebFlux controller, or `.subscribe()`/`.block()`).

## Can you use WebClient in a Spring MVC (blocking) application?

Yes. You can call `.block()` to wait for the result:

```java
StockDto stock = inventoryClient.getStock("SKU-1").block(Duration.ofSeconds(5));
```

A real advantage in MVC apps is running calls **in parallel** and blocking once:

```java
Mono<StockDto> stock = inventoryClient.getStock(sku);
Mono<PriceDto> price = pricingClient.getPrice(sku);
Mono<ReviewSummary> reviews = reviewClient.getSummary(sku);

ProductPage page = Mono.zip(stock, price, reviews)
        .map(t -> new ProductPage(t.getT1(), t.getT2(), t.getT3()))
        .block(Duration.ofSeconds(5));     // total time ≈ the slowest call, not the sum
```

Never call `.block()` inside a WebFlux (reactive) application; it blocks the event-loop threads.

## What is RestClient and how is it different from RestTemplate and WebClient?

`RestClient` (Spring Framework 6.1, Spring Boot 3.2) is a **synchronous** client with WebClient's fluent API, without needing the reactive stack:

```java
@Bean
RestClient inventoryRestClient(RestClient.Builder builder) {
    return builder.baseUrl("https://inventory.example.com").build();
}

StockDto stock = restClient.get()
        .uri("/api/stock/{sku}", sku)
        .retrieve()
        .onStatus(HttpStatusCode::is4xxClientError, (req, resp) -> {
            throw new ProductNotFoundException(sku);
        })
        .body(StockDto.class);

ResponseEntity<Void> created = restClient.post()
        .uri("/api/reservations")
        .contentType(MediaType.APPLICATION_JSON)
        .body(new ReserveRequest(sku, 2))
        .retrieve()
        .toBodilessEntity();
```

- vs **RestTemplate**: same blocking model, but a modern fluent API; RestTemplate gets no new features.
- vs **WebClient**: RestClient blocks the calling thread. Combined with virtual threads (Java 21, `spring.threads.virtual.enabled=true`) that is cheap, and you get simple, readable code.

## What are HTTP interface clients (@HttpExchange)?

You declare a Java interface and Spring generates the client, similar to Feign:

```java
@HttpExchange("/api/stock")
public interface InventoryApi {
    @GetExchange("/{sku}")
    StockDto getStock(@PathVariable String sku);

    @PostExchange("/reservations")
    ReservationDto reserve(@RequestBody ReserveRequest request);
}

@Configuration
class InventoryApiConfig {
    @Bean
    InventoryApi inventoryApi(RestClient.Builder builder) {
        RestClient client = builder.baseUrl("https://inventory.example.com").build();
        return HttpServiceProxyFactory.builderFor(RestClientAdapter.create(client))
                .build()
                .createClient(InventoryApi.class);
    }
}
```

Use `WebClientAdapter` instead to get reactive return types like `Mono<StockDto>`.

## How do you add resilience (retry, circuit breaker, timeout) to REST calls?

1. **Always set timeouts** (connect and read). Without them, one slow dependency can tie up all your threads.
2. **Retry** only safe, idempotent calls (GET, or POST with an idempotency key), with exponential backoff and a limit: `retryWhen(Retry.backoff(...))` in WebClient, or Spring Retry's `@Retryable`.
3. **Circuit breaker** with Resilience4j stops calling a failing service for a while and returns a fallback:

```java
@CircuitBreaker(name = "inventory", fallbackMethod = "stockFallback")
@Retry(name = "inventory")
public StockDto getStock(String sku) {
    return restClient.get().uri("/api/stock/{sku}", sku).retrieve().body(StockDto.class);
}

private StockDto stockFallback(String sku, Throwable ex) {
    return StockDto.unknown(sku);           // degrade gracefully
}
```

```yaml
resilience4j:
  circuitbreaker:
    instances:
      inventory:
        sliding-window-size: 20
        failure-rate-threshold: 50
        wait-duration-in-open-state: 30s
  retry:
    instances:
      inventory:
        max-attempts: 3
        wait-duration: 500ms
```

## How do you log or modify every outgoing request (for example to add a correlation ID)?

- **RestTemplate / RestClient**: add a `ClientHttpRequestInterceptor`.
- **WebClient**: add an `ExchangeFilterFunction`.

```java
@Bean
RestClient restClient(RestClient.Builder builder) {
    return builder.requestInterceptor((request, body, execution) -> {
        request.getHeaders().add("X-Correlation-Id", MDC.get("correlationId"));
        return execution.execute(request, body);
    }).build();
}

@Bean
WebClient webClient(WebClient.Builder builder) {
    return builder.filter((request, next) -> next.exchange(
            ClientRequest.from(request).header("X-Correlation-Id", MDC.get("correlationId")).build()))
        .build();
}
```

With Micrometer Tracing on the classpath, Spring Boot propagates trace headers (`traceparent`) automatically for clients built from the auto-configured builders.

## How do you test code that calls REST APIs?

- `@RestClientTest(InventoryClient.class)` with **`MockRestServiceServer`** for RestTemplate and RestClient:

```java
@RestClientTest(InventoryClient.class)
class InventoryClientTest {
    @Autowired InventoryClient client;
    @Autowired MockRestServiceServer server;

    @Test
    void returnsStock() {
        server.expect(requestTo("/api/stock/SKU-1"))
              .andRespond(withSuccess("{\"sku\":\"SKU-1\",\"available\":5}", MediaType.APPLICATION_JSON));
        assertThat(client.getStock("SKU-1").available()).isEqualTo(5);
    }
}
```

- **WireMock** or **MockWebServer** (OkHttp) to simulate a real HTTP server for WebClient and integration tests.
