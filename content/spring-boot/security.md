---
title: Security
order: 6
---

## How does Spring Security work internally?

Spring Security is a chain of servlet filters:

1. `DelegatingFilterProxy` is registered with the servlet container and hands requests to Spring's `FilterChainProxy`.
2. `FilterChainProxy` picks the matching **`SecurityFilterChain`** for the request and runs its filters in order. Important ones: `CorsFilter`, `CsrfFilter`, `UsernamePasswordAuthenticationFilter` or `BearerTokenAuthenticationFilter`, `ExceptionTranslationFilter`, `AuthorizationFilter`.
3. An authentication filter extracts credentials and calls the **`AuthenticationManager`**, which delegates to an **`AuthenticationProvider`** (for example `DaoAuthenticationProvider` using a `UserDetailsService` and `PasswordEncoder`).
4. On success, the `Authentication` object is stored in the **`SecurityContextHolder`** (thread-local) for the rest of the request.
5. `AuthorizationFilter` checks whether the authenticated user may access the URL. Failures go to `ExceptionTranslationFilter`, which returns 401 (not authenticated) or 403 (not allowed).

## How do you configure security in Spring Boot 3 / Spring Security 6?

`WebSecurityConfigurerAdapter` was removed. Declare a `SecurityFilterChain` bean instead:

```java
@Configuration
@EnableWebSecurity
@EnableMethodSecurity
public class SecurityConfig {

    @Bean
    SecurityFilterChain api(HttpSecurity http) throws Exception {
        http
            .csrf(csrf -> csrf.disable())                         // stateless REST API with tokens
            .cors(Customizer.withDefaults())
            .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/actuator/health", "/api/public/**").permitAll()
                .requestMatchers(HttpMethod.DELETE, "/api/**").hasRole("ADMIN")
                .requestMatchers("/api/**").authenticated()
                .anyRequest().denyAll())
            .oauth2ResourceServer(oauth -> oauth.jwt(Customizer.withDefaults()));
        return http.build();
    }

    @Bean
    PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }
}
```

Rules are checked top to bottom and the first match wins, so put specific rules before general ones.

## What is the difference between authentication and authorization?

- **Authentication**: *who are you?* Verifying identity with a password, token or certificate. Failure → **401 Unauthorized**.
- **Authorization**: *what are you allowed to do?* Checking roles or permissions after login. Failure → **403 Forbidden**.

## How do you load users from a database?

Implement `UserDetailsService`. Spring Security's `DaoAuthenticationProvider` uses it together with the `PasswordEncoder`:

```java
@Service
@RequiredArgsConstructor
class DbUserDetailsService implements UserDetailsService {
    private final UserRepository users;

    public UserDetails loadUserByUsername(String username) {
        AppUser u = users.findByEmail(username)
                .orElseThrow(() -> new UsernameNotFoundException(username));
        return User.withUsername(u.getEmail())
                .password(u.getPasswordHash())        // stored BCrypt hash
                .roles(u.getRoles().toArray(String[]::new))
                .build();
    }
}
```

Never store plain-text passwords. Use `BCryptPasswordEncoder` (or Argon2/SCrypt), or `PasswordEncoderFactories.createDelegatingPasswordEncoder()` which supports `{bcrypt}`-prefixed hashes and future algorithm changes.

## How do you secure a REST API with JWT in Spring Boot?

The standard approach is an **OAuth2 resource server**. Tokens are issued by an identity provider (Keycloak, Okta, Auth0, Azure AD) and your service only validates them.

```xml
<dependency>
  <groupId>org.springframework.boot</groupId>
  <artifactId>spring-boot-starter-oauth2-resource-server</artifactId>
</dependency>
```

```yaml
spring:
  security:
    oauth2:
      resourceserver:
        jwt:
          issuer-uri: https://auth.example.com/realms/acme
```

With `.oauth2ResourceServer(o -> o.jwt(Customizer.withDefaults()))` in the filter chain, Spring downloads the provider's public keys (JWKS), checks the signature, expiry and issuer, and builds an `Authentication` from the claims. Scopes become authorities like `SCOPE_orders.read`. To map a custom `roles` claim, register a `JwtAuthenticationConverter`.

Writing your own JWT filter is possible, but a resource server is less code and less risk.

## How do you secure individual methods?

Enable method security with `@EnableMethodSecurity`, then:

```java
@Service
class OrderService {

    @PreAuthorize("hasRole('ADMIN')")
    public void cancelAll() { }

    @PreAuthorize("hasAuthority('SCOPE_orders.read') and #customerId == authentication.name")
    public List<Order> ordersFor(String customerId) { return List.of(); }

    @PostAuthorize("returnObject.ownerId == authentication.name")
    public Order get(Long id) { return repository.findById(id).orElseThrow(); }
}
```

`@PreAuthorize` checks before the call and `@PostAuthorize` after (using the return value). `@Secured("ROLE_ADMIN")` and `@RolesAllowed` are simpler alternatives without SpEL. Like `@Transactional`, these work through proxies, so self-invocation is not secured.

## What is the difference between hasRole() and hasAuthority()?

Both check the user's granted authorities. `hasRole("ADMIN")` automatically adds the `ROLE_` prefix and looks for `ROLE_ADMIN`; `hasAuthority("ROLE_ADMIN")` matches the exact string. Use roles for coarse groups (`ROLE_ADMIN`) and authorities for fine-grained permissions (`orders:write`, `SCOPE_orders.read`).

## When should you disable CSRF protection?

CSRF attacks abuse cookies that browsers send automatically. Keep CSRF **enabled** for browser apps using session cookies (form login). It's safe to disable it for **stateless APIs** that authenticate with an `Authorization: Bearer` header, because browsers don't attach that header automatically. If an SPA uses cookies, keep CSRF on and use `CookieCsrfTokenRepository`.

## How do you get the currently logged-in user?

```java
// In a controller
@GetMapping("/me")
public Profile me(@AuthenticationPrincipal Jwt jwt) {            // or UserDetails for form login
    return profileService.load(jwt.getSubject());
}

// Anywhere in the request thread
Authentication auth = SecurityContextHolder.getContext().getAuthentication();
String username = auth.getName();
```

The `SecurityContext` is thread-local, so it is **not** visible in `@Async` methods or new threads by default. Use `DelegatingSecurityContextExecutor`, or set `SecurityContextHolder.setStrategyName(MODE_INHERITABLETHREADLOCAL)` with care.

## How do you return custom 401 and 403 responses?

```java
http.exceptionHandling(ex -> ex
    .authenticationEntryPoint((req, res, e) -> {                 // 401: not authenticated
        res.setStatus(HttpStatus.UNAUTHORIZED.value());
        res.setContentType(MediaType.APPLICATION_JSON_VALUE);
        res.getWriter().write("{\"error\":\"Login required\"}");
    })
    .accessDeniedHandler((req, res, e) -> {                      // 403: not allowed
        res.setStatus(HttpStatus.FORBIDDEN.value());
        res.setContentType(MediaType.APPLICATION_JSON_VALUE);
        res.getWriter().write("{\"error\":\"Access denied\"}");
    }));
```

These are needed because security exceptions happen in filters, outside `@RestControllerAdvice`.

## How do you secure Actuator endpoints?

Expose only what you need and protect the rest:

```yaml
management:
  endpoints:
    web:
      exposure:
        include: health,info,prometheus
  endpoint:
    health:
      show-details: when-authorized
```

```java
@Bean
@Order(1)
SecurityFilterChain actuator(HttpSecurity http) throws Exception {
    http.securityMatcher(EndpointRequest.toAnyEndpoint())
        .authorizeHttpRequests(a -> a
            .requestMatchers(EndpointRequest.to(HealthEndpoint.class)).permitAll()
            .anyRequest().hasRole("OPS"))
        .httpBasic(Customizer.withDefaults());
    return http.build();
}
```

Running Actuator on a separate internal port (`management.server.port=9090`) is another common safeguard.

## How do you call another service with a token (service-to-service security)?

Use the OAuth2 **client credentials** flow. With `spring-boot-starter-oauth2-client`, register the client in properties and let Spring fetch and refresh tokens:

```yaml
spring:
  security:
    oauth2:
      client:
        registration:
          inventory:
            provider: acme
            client-id: order-service
            client-secret: ${INVENTORY_CLIENT_SECRET}
            authorization-grant-type: client_credentials
            scope: inventory.read
        provider:
          acme:
            issuer-uri: https://auth.example.com/realms/acme
```

Then attach the token to outgoing calls with an `OAuth2AuthorizedClientManager` (for `WebClient`, `ServletOAuth2AuthorizedClientExchangeFilterFunction`; since Spring Security 6.4, `OAuth2ClientHttpRequestInterceptor` for `RestClient`). Mutual TLS is an alternative inside a trusted network.
