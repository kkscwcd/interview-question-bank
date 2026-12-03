---
title: GraphQL & gRPC
order: 11
---

## When would you choose GraphQL instead of REST?

GraphQL is useful when clients need flexible projections across a connected domain and a single strongly typed schema reduces endpoint proliferation. It can reduce over-fetching and support frontend composition. REST is often simpler for resource-oriented commands, caching through standard HTTP semantics, file transfer, and operationally predictable endpoints.

GraphQL does not automatically reduce backend work. A poorly implemented resolver can create N+1 database or network calls, unbounded query cost, and difficult authorization. I add DataLoader batching, pagination, query depth or complexity limits, timeouts, field-level authorization where needed, and tracing by operation name.

For billing mutations, I still require idempotency, expected version, stable error codes, and audit metadata. GraphQL changes the transport contract, not the correctness requirements.

**Likely follow-up questions:**

- How do you cache GraphQL responses?
- How do you prevent expensive nested queries?
- When is REST a better choice for a mutation?

> **Senior signal:** Discuss operational trade-offs and resolver behavior. Avoid saying GraphQL is always more efficient than REST.

## How do you build a GraphQL API with Netflix DGS?

DGS is schema-first. I define GraphQL schema files, generate or map Java types, and implement data fetchers with @DgsComponent and annotations such as @DgsQuery, @DgsMutation, @DgsData, and @InputArgument. The data fetcher remains thin and delegates to an application service that owns validation, authorization, and transaction boundaries.

I test the schema and query execution, not only the service method. For compatibility, I add fields before removing old ones, deprecate with a reason, and monitor usage. I avoid exposing persistence entities directly because GraphQL field selection can trigger lazy-loading surprises and leak internal structure.

For authentication context, I propagate identity and correlation data into the DGS context and enforce authorization both at the operation boundary and, where required, for sensitive fields.

```java
@DgsComponent
class BillingAccountDataFetcher {
    private final BillingAccountQueryService service;

    BillingAccountDataFetcher(BillingAccountQueryService service) {
        this.service = service;
    }

    @DgsQuery
    BillingAccount billingAccount(@InputArgument UUID id) {
        return service.getAuthorized(id);
    }

    @DgsMutation
    BillingAccount updateBillingAccount(@InputArgument UpdateBillingAccountInput input) {
        return service.update(input.id(), input.expectedVersion(), input.status());
    }
}
```

**Likely follow-up questions:**

- What is the difference between @DgsQuery and @DgsData?
- Where should the transaction boundary be?
- How do you test a DGS data fetcher end to end?

> **Senior signal:** Say schema-first, thin data fetcher, service boundary, DataLoader, authorization, and compatibility.

## How does DataLoader solve the GraphQL N+1 problem?

Without batching, resolving a child field for N parent objects can trigger N database or network calls after the initial query. A DataLoader collects keys requested during an execution, performs one batched load, and maps results back to the original key order. It may also cache within that request.

The batch function must return results aligned with input keys or a keyed result form. Missing items and partial errors need explicit handling. DataLoader is not a global cache by default; request-scoped caching avoids leaking authorization-sensitive data between users.

I still inspect generated SQL and downstream request count. DataLoader cannot fix an unbounded top-level query, so pagination and query-cost controls remain necessary.

```java
@DgsDataLoader(name = "accountsByCustomer")
class AccountsByCustomerLoader implements MappedBatchLoader<UUID, List<BillingAccount>> {
    private final BillingAccountRepository repository;

    public CompletionStage<Map<UUID, List<BillingAccount>>> load(Set<UUID> customerIds) {
        return CompletableFuture.supplyAsync(
            () -> repository.findByCustomerIdIn(customerIds).stream()
                .collect(Collectors.groupingBy(BillingAccount::customerId)));
    }
}

@DgsData(parentType = "Customer", field = "billingAccounts")
CompletableFuture<List<BillingAccount>> accounts(DgsDataFetchingEnvironment dfe) {
    Customer customer = dfe.getSource();
    return dfe.<UUID, List<BillingAccount>>getDataLoader("accountsByCustomer")
        .load(customer.id());
}
```

**Likely follow-up questions:**

- What is the cache scope of a DataLoader?
- How do you handle missing keys while preserving order?
- Why can security context be lost in an asynchronous loader?

> **Senior signal:** Explain batching, per-request cache scope, key/result alignment, and authorization context propagation.

## How would you consume GraphQL with Apollo Java or Kotlin?

Apollo generates strongly typed operation models from the schema and query documents. I configure one client with the server URL, authentication interceptor, connection and response timeouts, correlation headers, and normalized error mapping. Each operation defines only the fields it needs, and variables are used instead of string concatenation.

I distinguish transport errors, GraphQL protocol errors, and partial data with errors. A 200 HTTP response can still contain GraphQL errors, so checking only the status code is insufficient. Retries are normally safer for queries than mutations; mutation retries require an idempotency key or operation identity.

I keep generated models at the adapter boundary and map them into domain types. Schema changes are validated in CI by code generation and contract tests.

**Likely follow-up questions:**

- Can GraphQL return data and errors together?
- How do you authenticate each Apollo request?
- When is retrying a mutation safe?

> **Senior signal:** Mention generated types, three error categories, mutation idempotency, and keeping generated models out of the domain.

## Explain gRPC service design, protobuf compatibility, deadlines, and interceptors.

gRPC defines services and messages in Protocol Buffers and generates client and server stubs. It supports unary, server-streaming, client-streaming, and bidirectional-streaming RPCs. I use it for strongly typed service-to-service communication where low overhead and streaming are useful.

Protobuf evolution is tag-based: never reuse a removed field number, reserve removed numbers and names, add fields with compatible defaults, and avoid changing a field to an incompatible type. Every client call should set a deadline. Servers should stop expensive work when the context is cancelled, and retries should follow service policy only for safe operations.

Interceptors handle cross-cutting concerns such as authentication, trace propagation, metrics, and logging. Business errors map to deliberate gRPC status codes with safe details; UNKNOWN is not an acceptable default for expected outcomes.

```protobuf
syntax = "proto3";
package billing.v1;

service BillingAccountService {
    rpc GetAccount(GetAccountRequest) returns (BillingAccountReply);
    rpc WatchAccount(WatchAccountRequest) returns (stream BillingAccountReply);
}

message GetAccountRequest { string account_id = 1; }
message BillingAccountReply {
    string account_id = 1;
    int64 version = 2;
    string status = 3;
    reserved 4;
}
```

```java
// Java client
BillingAccountReply reply = blockingStub
    .withDeadlineAfter(750, TimeUnit.MILLISECONDS)
    .getAccount(request);
```

**Likely follow-up questions:**

- Why should a client always set a deadline?
- Which protobuf changes are unsafe?
- How do you propagate JWT or mTLS identity through gRPC?

> **Senior signal:** Protocol choice is only part of the answer. Include evolution rules, deadlines, cancellation, status mapping, and observability.

SECTION 05 \| QUESTIONS 37-45
