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

## How do you configure security in Spring Boot 3/4 (Spring Security 6/7)?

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
  <artifactId>spring-boot-starter-security-oauth2-resource-server</artifactId>  <!-- Boot 3: spring-boot-starter-oauth2-resource-server -->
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

**In more depth:**

Define a SecurityFilterChain bean. Configure public endpoints narrowly, require authentication for protected routes, enable OAuth2 resource-server JWT support, and use stateless session management. Configure the trusted issuer or JWK set through properties so Spring creates or configures a JwtDecoder and validates incoming bearer tokens.

Disable CSRF only when the API is genuinely stateless and credentials are not automatically attached by a browser, such as bearer tokens supplied in the Authorization header. Configure CORS deliberately for browser clients; it is not an authentication mechanism. Keep Actuator exposure and authorization separate from business APIs.

Production validation normally includes issuer, signature, expiry/not-before, and audience. Map token claims to application authorities with a reviewed converter rather than trusting arbitrary claim names.

**Key concepts:** SecurityFilterChain, oauth2ResourceServer, JWT, JwtDecoder, stateless session, audience validation

> **Interview trap:** permitAll() does not remove the endpoint from the filter chain; security headers, CORS, and other filters may still apply.

```java
@Configuration
@EnableMethodSecurity
class SecurityConfiguration {

    @Bean
    SecurityFilterChain apiSecurity(HttpSecurity http) throws Exception {
        return http
            .csrf(csrf -> csrf.disable())
            .sessionManagement(session -> session
                .sessionCreationPolicy(SessionCreationPolicy.STATELESS))
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/actuator/health", "/public/**").permitAll()
                .requestMatchers(HttpMethod.POST, "/admin/**").hasRole("ADMIN")
                .anyRequest().authenticated())
            .oauth2ResourceServer(oauth2 -> oauth2.jwt(Customizer.withDefaults()))
            .build();
    }
}
```

**In more depth:**

I define a SecurityFilterChain bean, disable server-side session creation for the API, configure endpoint authorization, enable OAuth 2.0 resource-server JWT support, and define safe exception responses. The issuer or JWK set is configured externally. I keep health endpoints separate and secure administrative Actuator endpoints.

The framework validates token signature and standard claims according to configuration. I add audience validation when the authorization server issues tokens for multiple APIs. I map scopes or custom role claims explicitly and use method security for use-case rules, while still enforcing object ownership in the service or repository query.

Stateless does not mean no security state exists anywhere. The authorization server still manages clients, keys, users, and token policy.

```java
@Configuration
@EnableMethodSecurity
class SecurityConfiguration {
    @Bean
    SecurityFilterChain apiSecurity(HttpSecurity http) throws Exception {
        return http
            .csrf(csrf -> csrf.disable())
            .sessionManagement(sm -> sm.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/actuator/health/liveness", "/actuator/health/readiness").permitAll()
                .requestMatchers(HttpMethod.GET, "/billing-accounts/**").hasAuthority("SCOPE_billing.read")
                .requestMatchers("/billing-accounts/**").hasAuthority("SCOPE_billing.write")
                .anyRequest().authenticated())
            .oauth2ResourceServer(oauth -> oauth.jwt(Customizer.withDefaults()))
            .build();
    }
}
```

**Likely follow-up questions:**

- When should CSRF actually be disabled?
- How do you validate audience?
- What is the difference between request authorization and method security?

> **Senior signal:** Mention issuer, signature, audience, stateless sessions, scopes, method security, and object-level authorization.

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

**In more depth:**

CORS is a browser policy controlling whether frontend code from one origin may call another origin. The server explicitly allows trusted origins, methods, and headers. It is not an authentication mechanism and does not protect non-browser clients.

CSRF exploits automatically attached browser credentials such as cookies. A server-rendered or browser application using session cookies needs CSRF protection. A stateless API that accepts bearer tokens only in the Authorization header and does not authenticate through cookies is generally not vulnerable in the same way, so CSRF may be disabled for that API.

The decision depends on the credential transport. If a JWT is stored in a cookie and automatically sent, CSRF risk returns. CORS must use specific origins when credentials are allowed; wildcard plus credentials is unsafe.

**Likely follow-up questions:**

- Why does CORS not protect curl or another server?
- Is a JWT in a cookie immune to CSRF?
- What is a preflight request?

> **Senior signal:** Tie CSRF to automatic credential attachment and CORS to browser-origin enforcement.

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

Use the OAuth2 **client credentials** flow. With `spring-boot-starter-security-oauth2-client` (`spring-boot-starter-oauth2-client` before Boot 4), register the client in properties and let Spring fetch and refresh tokens:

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

## Explain authentication, authorization, and the Spring Security filter chain.

Authentication establishes who or what is calling, for example by validating a bearer token, session, client certificate, or username and password. Authorization decides whether that authenticated principal may perform the requested operation. Keep the two decisions separate: a valid identity does not imply permission.

In a servlet application, Spring Security applies a SecurityFilterChain through the servlet filter infrastructure. Authentication filters extract credentials and create an Authentication; an authentication manager/provider validates them; the authenticated object is stored in the SecurityContext; authorization filters evaluate request rules. Exception translation turns unauthenticated failures into an authentication challenge and access denials into forbidden responses.

Use request-level rules as the outer boundary and method-level rules for business operations. Avoid putting all authorization only in controllers because the same service may later be called from messaging, batch, or another entry point.

**Key concepts:** authentication, authorization, SecurityFilterChain, Authentication, SecurityContext, defense in depth

> **Interview trap:** A JWT being syntactically decodable is not authentication; its signature, issuer, audience, time claims, and policy must be validated.

## How are JWT scopes, roles, and custom claims mapped to Spring authorities?

Spring authorization ultimately evaluates GrantedAuthority values. Resource-server JWT support commonly maps a space-delimited scope claim to authorities with a prefix such as SCOPE\_. hasRole("ADMIN") normally checks for ROLE_ADMIN, while hasAuthority("sales:write") checks the exact value. Know the prefix behavior so a valid token is not accidentally denied or over-authorized.

When an identity provider uses custom claims such as roles, permissions, tenant, or groups, provide a JwtAuthenticationConverter and a reviewed authorities converter. Validate claim type, allowed values, issuer, and audience. Do not concatenate untrusted strings into SpEL expressions or treat every group from a large enterprise directory as an application permission.

Prefer permissions for fine-grained business actions and roles as managed bundles of permissions. Include tenant or resource ownership in authorization when a role alone is insufficient.

**Key concepts:** GrantedAuthority, SCOPE\_, ROLE\_, JwtAuthenticationConverter, claim mapping

> **Interview trap:** hasRole("ADMIN") and hasAuthority("ADMIN") are not equivalent under the default role prefix.

## Compare RBAC, permission-based authorization, and ABAC. How would you model them?

Role-based access control assigns users or service principals to roles such as SALES_AGENT or ADMIN, and each role grants a set of capabilities. It is easy to administer but can create role explosion when every contextual rule becomes a new role. Permission-based checks express the actual action, such as lead:read or lead:update, and roles can remain bundles of these permissions.

Attribute-based access control adds context: tenant, region, data classification, ownership, transaction amount, device, or time. In Spring, simple checks can use @PreAuthorize with method arguments and a policy bean, for example @PreAuthorize("hasAuthority('lead:read') and @leadAuth.canRead(#leadId, authentication)"). More complex policy may belong in a dedicated authorization service.

Enforce deny-by-default, least privilege, separation of duties, and auditable role-to-permission mappings. Cache policy carefully and define what happens when the policy service is unavailable.

**Key concepts:** RBAC, permission, ABAC, ownership, policy bean, least privilege

> **Interview trap:** Hiding a button in the UI is not authorization; the backend must enforce the rule at every entry point.

## How do @EnableMethodSecurity and @PreAuthorize work, and when can method security be bypassed?

@EnableMethodSecurity activates method authorization for Spring-managed beans. @PreAuthorize evaluates before invocation; @PostAuthorize evaluates after a result is returned; filtering annotations can inspect collections but may be expensive. Method security is implemented using Spring AOP interceptors, so proxy rules matter.

A call from one method to another method on this may bypass the proxy, just like proxy-based transactions and async execution. A manually constructed object is not secured. Private or otherwise non-interceptable methods are poor security boundaries. Place authorization on public application-service methods reached through the Spring proxy, and test denied as well as allowed paths.

Request authorization and method authorization solve different problems. URL rules protect the HTTP route; method rules protect business operations invoked from HTTP, messages, jobs, or internal orchestration.

**Key concepts:** @EnableMethodSecurity, @PreAuthorize, Spring AOP, self-invocation, service-layer boundary

> **Interview trap:** Do not rely on a controller-only check when the same service method is also called by a Kafka, Solace, or SQS listener.

```java
@Service
class LeadService {

    @PreAuthorize("hasAuthority('lead:update') and " +
        "@leadAuthorization.canModify(#leadId, authentication)")
    public Lead updateLead(UUID leadId, UpdateLead command) {
        // transactional business operation
        return null;
    }
}
```

## Explain 401 vs 403, CORS vs CSRF, and common API security mistakes.

Return 401 Unauthorized when valid authentication is missing or cannot be established, typically with a challenge such as WWW-Authenticate. Return 403 Forbidden when the caller is authenticated but lacks permission. Do not turn authorization failures into 404 by habit; use 404 only when resource-hiding is an explicit, consistent policy.

CORS is a browser policy controlling whether frontend code from one origin may call another origin. The server must allow the intended origins, methods, headers, and credentials, and preflight requests must be handled. CSRF exploits credentials automatically attached by the browser, such as cookies. A stateless bearer-token API may disable CSRF, while a cookie-authenticated browser application generally needs CSRF protection.

Common mistakes include wildcard origins with credentials, accepting tokens without audience validation, logging tokens, exposing verbose authentication errors, weak password hashing, trusting client-supplied roles, and allowing administrative Actuator endpoints publicly.

**Key concepts:** 401, 403, CORS, preflight, CSRF, bearer token, cookie credentials

> **Interview trap:** CORS is not a server-to-server access control. Non-browser clients can call the endpoint regardless of browser CORS policy.

## How should one microservice securely call another over HTTP?

For machine-to-machine calls, use OAuth2 client credentials when the authorization model fits. Configure the service as an OAuth2 client, obtain and cache access tokens through Spring Security's authorized-client support, and attach them through a configured RestClient interceptor or WebClient exchange filter. Avoid hand-written token refresh logic and never embed client secrets in source code.

Validate the target service's TLS certificate and use mTLS when both client and server identity at the transport layer is required. Use separate credentials and narrow scopes per workload, short token lifetimes, rotation, and a secret manager. Propagate the end-user identity only when the downstream authorization decision genuinely requires delegation; otherwise use the service identity and carry an auditable actor reference.

Set connection, response, and overall timeouts; bound retries; prevent token leakage in logs; and distinguish an upstream 401/403 from availability failures. A circuit breaker must not mask authorization errors as retryable outages.

**Key concepts:** OAuth2 client credentials, OAuth2AuthorizedClientManager, RestClient/WebClient integration, mTLS, scoped service identity

> **Interview trap:** Forwarding the incoming user bearer token to every downstream service creates excessive trust and audience confusion.

## How do you secure Kafka, Solace, SQS, and the events themselves?

Secure transport and broker access separately from event-level data governance. Kafka commonly uses TLS plus SASL or mTLS and topic/group ACLs. Solace uses TLS, client authentication, message-VPN/client-profile controls, and publish/subscribe ACLs. SQS uses IAM roles, queue policies, TLS, encryption, and optionally private VPC endpoints. Grant each service only the destinations and operations it requires.

An authenticated producer can still publish invalid or overexposed data. Validate schemas and event type/version, authorize administrative and replay operations, avoid sensitive fields unless necessary, tokenize or encrypt selected fields when required, and apply retention to topics, queues, DLQs, and payload-offload stores. Never put credentials or bearer tokens in message headers.

End-user authorization usually cannot be replayed from a stale event. Include stable actor and tenant identifiers for audit, but let the consuming domain enforce current policy for privileged commands. Signatures are useful only when the threat model requires end-to-end producer authenticity beyond broker trust and key lifecycle is manageable.

**Key concepts:** TLS, SASL/mTLS, ACL, IAM, queue policy, schema validation, PII minimization, replay authorization

> **Interview trap:** A DLQ often contains the most sensitive failed payloads and stack context; secure and retain it as carefully as the main destination.

## What is the difference between authentication, authorization, JWT, OAuth 2.0, and OpenID Connect?

Authentication establishes who the caller is. Authorization decides what that identity may do. OAuth 2.0 is an authorization framework for delegated access; it defines flows and access tokens but does not require JWT. JWT is a signed token format that can carry claims. OpenID Connect adds identity concepts and an ID token on top of OAuth 2.0.

In a backend API, the service commonly acts as an OAuth 2.0 resource server. It receives a bearer access token, validates signature, issuer, audience, time claims, and policy, then maps scopes or roles into authorities. An ID token is intended for the client to understand the user session and should not automatically be treated as an API access token.

JWT validation proves token integrity and selected claims; it does not prove that every request is authorized for the specific account object. Object-level authorization is still required.

**Likely follow-up questions:**

- Can OAuth use opaque tokens instead of JWTs?
- What is the difference between an access token and an ID token?
- Why is a valid token insufficient for billing-account access?

> **Senior signal:** Be precise: OAuth is not authentication by itself, JWT is not OAuth, and RBAC does not replace object-level checks.

## Which JWT claims must a resource server validate?

At minimum, I validate the signature using trusted keys, issuer, expiration, not-before where used, and the intended audience. I also validate algorithm policy rather than accepting whatever the token declares. The subject identifies the principal, while scopes, roles, tenant, and client ID are inputs to authorization.

Clock skew should be small and intentional. Key rotation uses the authorization server's JWK set and cached keys with refresh behavior. I do not log the raw token because it is a bearer credential. I also limit token lifetime and data content; a signed JWT is not encrypted by default.

Claims from an untrusted source or a token for another audience must not be used just because decoding succeeded.

**Likely follow-up questions:**

- What is the difference between signing and encryption?
- How does JWK key rotation work?
- Why should the alg header not determine your accepted algorithm policy?

> **Senior signal:** A strong answer includes audience and algorithm policy, which are frequently omitted.

## How do you implement RBAC and ABAC with Spring method security?

RBAC grants permissions through roles such as BILLING_SUPPORT or BILLING_ADMIN. ABAC uses attributes such as tenant, account ownership, region, amount, or account state. I use coarse-grained scopes or roles at the endpoint and method boundary, then enforce object-level rules against trusted data inside the service.

@PreAuthorize can express method rules, but complex authorization belongs in a dedicated policy component that is unit tested. Repository queries can include tenant or owner constraints so unauthorized rows are never loaded. I do not rely on a tenant ID supplied in the request body without comparing it to the authenticated claim.

The default should be deny. Administrative overrides are explicit, audited, and narrow.

```java
@PreAuthorize("hasAuthority('SCOPE_billing.write') and @accountPolicy.canUpdate(authentication, #accountId)")
public BillingAccountResponse update(UUID accountId, UpdateAccountCommand command) {
    return mapper.toResponse(applicationService.update(accountId, command));
}

@Component("accountPolicy")
class AccountPolicy {
    boolean canUpdate(Authentication auth, UUID accountId) {
        String tenant = ((Jwt) auth.getPrincipal()).getClaimAsString("tenant_id");
        return repository.existsByIdAndTenantId(accountId, tenant);
    }
}
```

**Likely follow-up questions:**

- Why not trust tenant_id from the URL?
- When should authorization be enforced in a repository query?
- How do you test method-security rules?

> **Senior signal:** Combine role/scope checks with object-level data checks and audit privileged overrides.

## How do services authenticate to each other?

For machine-to-machine calls, OAuth 2.0 client credentials is common. The calling workload authenticates as a client, receives a short-lived access token for the target audience and scopes, and sends it over TLS. mTLS can additionally authenticate workload identity at the transport layer.

I give each service its own identity and minimum scopes, avoid shared long-lived secrets, rotate credentials, and cache tokens only until safely before expiration. For Kubernetes, workload identity or a service mesh can reduce static secret handling.

Authentication is complemented by authorization and network policy. A client certificate or token proves a workload identity; the target still decides whether that service may mutate a particular billing account.

**Likely follow-up questions:**

- What is the difference between client credentials and authorization code flow?
- How do you avoid a token request for every API call?
- Does mTLS replace application authorization?

> **Senior signal:** Mention distinct workload identities, audience, least privilege, rotation, token caching, and TLS.

## How do refresh tokens, revocation, logout, and key rotation work with JWTs?

Access tokens should be short lived. Refresh tokens are longer-lived credentials used by an authorized client to obtain new access tokens and normally belong at the authorization server, not in each resource API. Rotation and reuse detection reduce replay risk.

Self-contained JWT access tokens cannot always be instantly revoked without additional state. Options include short expiration, token introspection with opaque tokens, a revocation list for high-risk cases, user or client version claims checked against state, and key rotation for broader compromise response. Logging out of a client session does not magically erase every already issued token.

Signing-key rotation publishes new keys, keeps old public keys available until old tokens expire, and then retires them. Emergency rotation is different and may invalidate active sessions.

**Likely follow-up questions:**

- Why are short-lived access tokens important?
- When would you choose opaque tokens and introspection?
- What happens if an old signing key is removed too early?

> **Senior signal:** Do not promise instant stateless JWT revocation. Explain the trade-off between offline validation and centralized control.

## How do you prevent cross-tenant data leakage?

Tenant identity comes from a trusted authentication claim or workload context, not from an unverified request field. Every data access path includes the tenant boundary, ideally in repository queries and database constraints rather than as an optional service filter.

I use composite unique keys that include tenant where appropriate, tenant-aware cache keys, tenant-aware event keys, and separate authorization checks for administrative access. Background jobs and message consumers must establish tenant context explicitly; there is no HTTP filter to do it for them.

Tests attempt horizontal privilege escalation by requesting another tenant's ID, using guessed identifiers, loading through alternate endpoints, and replaying events with mismatched tenant data. Logs and metrics avoid exposing sensitive tenant details while retaining audit evidence.

**Likely follow-up questions:**

- Where can tenant context be lost in async code?
- How should cache keys include tenant?
- Would you use one database, one schema, or one database per tenant?

> **Senior signal:** Call out non-HTTP paths, caches, unique constraints, and negative authorization tests.

## What security controls are essential for a financial backend API?

I apply defense in depth: TLS, strong workload or user authentication, least-privilege authorization, object-level access checks, input validation, output minimization, parameterized queries, secrets management, dependency and container scanning, secure headers where relevant, rate limiting, and audit logging.

I protect against mass assignment by mapping explicit DTO fields, against injection by using parameter binding and safe SDKs, and against SSRF by allow-listing outbound destinations and blocking untrusted URLs. Logs redact tokens, account numbers, and personal data. Administrative operations require stronger authorization and are auditable.

Operational controls matter as much as code: key rotation, patching, anomaly monitors, access reviews, backup and restore testing, incident playbooks, and evidence retention. A secure design also minimizes data collection and retention.

**Likely follow-up questions:**

- How do you prevent mass assignment in a PATCH endpoint?
- How can an outbound integration become an SSRF path?
- Which data should never appear in logs?

> **Senior signal:** Give a layered answer covering identity, application code, dependencies, data, operations, and incident response.

SECTION 06 \| QUESTIONS 46-62
