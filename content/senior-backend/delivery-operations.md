---
title: CI/CD, Kubernetes & Observability
order: 3
---

## How do you structure a Gradle multi-module Java or Kotlin backend build?

The root settings file declares focused modules such as domain, application, persistence, messaging, api, and service. Dependencies point inward: the domain module has no Spring or vendor SDK dependency, adapters implement ports, and the executable service assembles the application.

I use the java-library plugin so api dependencies are deliberately exposed and implementation dependencies remain internal. Shared build rules belong in convention plugins rather than a large allprojects block. A version catalog or platform aligns dependencies, dependency locking improves reproducibility, and toolchains select the JDK.

Java and Kotlin modules can coexist, but I define nullability and API boundaries carefully. Kotlin coroutines and Java CompletableFuture or blocking APIs require deliberate adapters; I do not mix execution models without ownership of cancellation and context propagation.

```kotlin
// settings.gradle.kts
rootProject.name = "billing-platform"
include("domain", "application", "persistence-jpa", "messaging", "api-graphql", "service")

// service/build.gradle.kts
plugins {
    id("org.springframework.boot")
    id("java")
}

dependencies {
    implementation(project(":application"))
    implementation(project(":persistence-jpa"))
    implementation(project(":messaging"))
    implementation(project(":api-graphql"))
    testImplementation(libs.spring.boot.starter.test)
}

tasks.test { useJUnitPlatform() }
```

**Likely follow-up questions:**

- What is the difference between api and implementation?
- When is a new module justified?
- How do convention plugins improve a large build?

> **Senior signal:** Modules should enforce architecture and ownership, not merely create directories.

## How would you design a GitLab CI/CD pipeline for this service?

I separate verify, package, security, migration validation, deploy-canary, verify-canary, promote, and rollback stages. Jobs use needs to run an efficient dependency graph, cache immutable Gradle dependencies carefully, and publish test reports, coverage, SBOM, scan results, and the built image digest as artifacts.

The same immutable image moves through environments. Protected variables and workload identity supply credentials; secrets are masked and limited to protected branches or environments. Merge requests run unit, integration, contract, static, and migration tests. Production deploys require appropriate approval and environment protection.

After canary deployment, a verification job checks health, smoke tests, Datadog gates, error ratio, latency, saturation, and business metrics. Promotion is automatic only when policy allows; rollback is a first-class job, not an improvised command.

```yaml
stages: [verify, package, deploy_canary, verify_canary, promote]

verify:
  stage: verify
  image: eclipse-temurin:21-jdk
  script:
    - ./gradlew clean test integrationTest contractTest --scan
  artifacts:
    when: always
    reports:
      junit: "**/build/test-results/*/TEST-*.xml"

package:
  stage: package
  needs: [verify]
  script:
    - ./gradlew bootBuildImage --imageName "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHA"
    - docker push "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHA"

deploy_canary:
  stage: deploy_canary
  needs: [package]
  environment: production
  script: ./ops/deploy-canary.sh "$CI_COMMIT_SHA"

verify_canary:
  stage: verify_canary
  needs: [deploy_canary]
  script:
    - ./ops/smoke-test.sh
    - ./ops/check-datadog-gate.sh "$CI_COMMIT_SHA"

promote:
  stage: promote
  needs: [verify_canary]
  script: ./ops/promote-canary.sh "$CI_COMMIT_SHA"
```

**Likely follow-up questions:**

- How do you prevent building a different artifact for production?
- Which variables must be protected and masked?
- What evidence is retained from a deployment?

> **Senior signal:** Say immutable artifact, protected credentials, explicit canary verification, promotion policy, and rollback job.

## What would you monitor in Datadog for a billing microservice?

I monitor golden signals by endpoint, operation, dependency, and environment: request or message rate, error ratio, latency percentiles, and saturation. Saturation includes CPU, memory, GC, executor queue, JDBC pool wait, broker lag or message age, and outbox backlog.

Business and correctness metrics include account transition failures, optimistic conflicts, duplicate events, reconciliation mismatches, stale workflows, external-platform error codes, and notification backlog. Tags remain low-cardinality; account IDs and event IDs belong in logs or traces, not metrics.

APM traces connect inbound API or message consumption to database and outbound calls. Structured logs use trace and correlation IDs. Dashboards support investigation, while monitors use SLO burn rates or sustained actionable thresholds with runbook links.

**Likely follow-up questions:**

- What is a high-cardinality tag?
- Which metric detects a stuck outbox?
- How do logs, metrics, and traces complement each other?

> **Senior signal:** Add correctness and backlog metrics to the normal golden signals. That is important for billing systems.

## How do Datadog monitors act as deployment quality gates in GitLab?

The pipeline marks the deployment with service, environment, version, and commit tags, then deploys a small canary. After a defined observation window, a verification job queries a Datadog Deployment Gate or relevant monitor states and service metrics.

The gate checks error ratio, latency, saturation, dependency failures, and selected business indicators against absolute thresholds or baseline comparison. A NO DATA state is handled explicitly; silently treating missing telemetry as success is unsafe. If the gate fails, the pipeline stops promotion and triggers or offers rollback while preserving diagnostic links.

I keep gate rules versioned or managed as code, test them with controlled failures, and tune them to avoid both false confidence and constant noise. Manual approval may remain for high-risk financial changes even when automated gates pass.

```bash
#!/usr/bin/env bash
set -euo pipefail

VERSION="$1"
SERVICE="billing-account-service"

# Pseudocode: trigger a Datadog deployment-gate evaluation using
# service, environment, version, and the configured gate ID.
evaluation_id=$(./ops/datadog-gate trigger --service "$SERVICE" --env production --version "$VERSION")

./ops/datadog-gate wait --evaluation "$evaluation_id" --timeout 15m --fail-on "BLOCK,ERROR,NO_DATA"
```

**Likely follow-up questions:**

- How long should the canary observation window be?
- What should NO DATA mean?
- Which business metric could block a billing deployment?

> **Senior signal:** A gate is an automated decision with explicit telemetry, time window, no-data policy, and rollback behavior.

## How do canary releases, feature flags, and rollback reduce deployment risk?

A canary sends a small, controlled share of traffic or workload to the new version. I verify technical and business metrics against the stable version before increasing exposure. Stateful migrations must remain compatible with both versions throughout the rollout.

Feature flags separate code deployment from feature activation. Flags have owners, expiration dates, safe defaults, and audit. A kill switch can disable an external integration or new workflow without redeploying, but flags do not replace tests and can create combinatorial complexity.

Rollback is safe only when schema and events remain backward compatible. If data has been irreversibly transformed, the plan may be roll-forward with a fix rather than deploying old code. I define automatic abort criteria before deployment.

**Likely follow-up questions:**

- Why can a database migration make code rollback unsafe?
- How do you route a consistent user or account to the canary?
- What is the lifecycle of a feature flag?

> **Senior signal:** Connect application version, schema compatibility, traffic routing, metrics, and rollback feasibility.

## How do you deploy a Spring Boot service safely on Kubernetes?

The Deployment uses readiness, liveness, and startup probes with different semantics. The application handles SIGTERM, becomes unready, stops polling new work, drains in-flight operations, and exits before the termination grace period. Resource requests and limits are based on measured JVM behavior.

A rolling update controls maxUnavailable and maxSurge. A PodDisruptionBudget protects availability during voluntary disruptions, and topology spread avoids concentrating replicas. The Horizontal Pod Autoscaler uses a useful signal such as CPU plus queue age or custom throughput metrics, while downstream limits still cap concurrency.

Configuration and secrets are externalized, service accounts have least privilege, network policies restrict traffic, and image tags are immutable. For Java, container-aware heap settings, GC behavior, and startup time are observed under real limits.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: billing-account-service
spec:
  replicas: 4
  strategy:
    rollingUpdate:
      maxUnavailable: 0
      maxSurge: 1
  template:
    spec:
      terminationGracePeriodSeconds: 45
      containers:
        - name: app
          image: registry.example/billing-account@sha256:IMAGE_DIGEST
          ports:
            - containerPort: 8080
          startupProbe:
            httpGet: { path: /actuator/health/liveness, port: 8080 }
            failureThreshold: 30
            periodSeconds: 2
          readinessProbe:
            httpGet: { path: /actuator/health/readiness, port: 8080 }
            periodSeconds: 5
          livenessProbe:
            httpGet: { path: /actuator/health/liveness, port: 8080 }
            periodSeconds: 10
```

**Likely follow-up questions:**

- Why should maxUnavailable sometimes be zero?
- What should a message consumer do during SIGTERM?
- Why can CPU-only autoscaling fail for a queue consumer?

> **Senior signal:** Show coordination between Kubernetes lifecycle, Spring shutdown, broker acknowledgement, JVM resources, and downstream capacity.

## How do SLOs, error budgets, and incident response guide reliability work?

An SLI measures user-relevant behavior such as successful account updates within a latency threshold or event synchronization completed within a time window. An SLO sets the target over a period. The error budget is the allowed unreliability and guides whether the team can take delivery risk or should prioritize stability.

I alert on fast and slow burn rates rather than every isolated error. The runbook identifies impact, dashboards, recent deployments, dependency checks, safe mitigation, rollback, data-reconciliation steps, and escalation. During an incident, I establish a coordinator, communicate facts and uncertainty, stop risky changes, mitigate customer impact, and preserve evidence.

The post-incident review is blameless but specific: timeline, contributing conditions, why defenses failed, corrective actions with owners and due dates, and verification that actions work. Financial incidents also require data correction and audit evidence.

**Likely follow-up questions:**

- What is the difference between an SLA and an SLO?
- Why use burn-rate alerts?
- What makes a corrective action effective?

> **Senior signal:** Connect reliability targets to delivery decisions and include data correction, not only service restoration.

## How do you use GitHub Copilot, Claude, or another AI coding assistant responsibly?

I treat AI output as an untrusted draft. I provide no production secrets, customer data, tokens, or proprietary code beyond approved policy. I review every change for correctness, security, licensing, performance, transaction behavior, and consistency with local architecture.

For generated code, I run formatting, compilation, unit and integration tests, static analysis, dependency scanning, and targeted adversarial tests. I inspect SQL, concurrency, error handling, and API compatibility rather than accepting plausible-looking code. For a migration or security change, human domain review is mandatory.

I use AI effectively for boilerplate, test-case ideas, documentation, and explaining unfamiliar code, but I remain accountable for the result. In a merge request, I can explain the design and every important line without referring to the assistant as authority.

**Likely follow-up questions:**

- What information must never be pasted into an AI tool?
- How do you validate an AI-generated schema migration?
- What do you do when generated tests only confirm the generated implementation?

> **Senior signal:** The required message is independent validation and personal accountability. Productivity never transfers responsibility to the tool.
