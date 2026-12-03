#!/usr/bin/env python3
"""Merge the questions produced by tools/import_playbooks.py into content/.

    python3 tools/merge_playbooks.py OUT_DIR/import.json

New questions are appended to their topic file. A question that duplicates
one already in the bank is merged into it: its answer is added under
"**In more depth:**" instead of creating a second copy.
Run this once; running it again would append everything a second time.
"""
import json
import re
import sys
from pathlib import Path

CONTENT = Path(__file__).resolve().parent.parent / "content"

# imported question -> existing question heading ("E", category/topic, heading)
#                   or another imported question ("I", source)
DUPES = {
    "EDP Q1": ("E", "spring-boot/auto-configuration", "What is Spring Boot and how is it different from the Spring Framework?"),
    "EDP Q2": ("E", "spring-boot/auto-configuration", "What happens when you call SpringApplication.run()?"),
    "EDP Q8": ("E", "spring-boot/auto-configuration", "How does Spring Boot auto-configuration work internally?"),
    "EDP Q9": ("E", "spring-boot/bean-loading", "How do you inject a prototype bean into a singleton bean?"),
    "EDP Q10": ("E", "spring-boot/bean-loading", "How does Spring Boot handle circular dependencies?"),
    "EDP Q13": ("E", "spring-boot/rest-controllers", "What is the difference between @Controller and @RestController?"),
    "EDP Q17": ("E", "spring-boot/exception-handling", "How do you handle exceptions globally in a Spring Boot REST API?"),
    "EDP Q19": ("E", "spring-boot/rest-controllers", "What is the difference between PUT and PATCH, and which HTTP status codes should a REST API return?"),
    "EDP Q22": ("E", "spring-boot/data-repositories", "How do pagination and sorting work? What is the difference between Page and Slice?"),
    "EDP Q24": ("E", "spring-boot/data-repositories", "What is the N+1 select problem and how do you fix it?"),
    "EDP Q25": ("E", "spring-boot/data-repositories", "How does optimistic locking work? How is it different from pessimistic locking?"),
    "EDP Q31": ("E", "event-driven/fundamentals", "What is the difference between a message queue and a publish/subscribe topic?"),
    "EDP Q32": ("E", "event-driven/fundamentals", "What are delivery guarantees: at-most-once, at-least-once and exactly-once?"),
    "EDP Q35": ("E", "event-driven/idempotency-reliability", "How do you implement an idempotent consumer in Spring Boot?"),
    "EDP Q40": ("E", "event-driven/kafka", "How do you guarantee ordering in Kafka?"),
    "EDP Q43": ("E", "event-driven/kafka", "How do you make a Kafka producer reliable and idempotent?"),
    "EDP Q45": ("E", "event-driven/kafka", "How do Kafka transactions and exactly-once semantics work in Spring?"),
    "EDP Q49": ("E", "event-driven/kafka", "What acknowledgment (commit) modes are available in Spring Kafka?"),
    "EDP Q55": ("E", "event-driven/kafka", "How do you handle \"poison pill\" messages that can't be deserialized?"),
    "EDP Q57": ("E", "event-driven/kafka", "What are non-blocking retries (@RetryableTopic)?"),
    "EDP Q63": ("E", "event-driven/kafka", "What is Kafka Streams and how does it differ from a plain consumer?"),
    "EDP Q66": ("E", "event-driven/solace", "How do you connect Spring Boot to Solace?"),
    "EDP Q82": ("E", "spring-boot/security", "How do you secure a REST API with JWT in Spring Boot?"),
    "EDP Q93": ("E", "spring-boot/rest-clients", "How do you add resilience (retry, circuit breaker, timeout) to REST calls?"),
    "JAM Q16": ("I", "EDP Q1"),
    "JAM Q17": ("I", "EDP Q2"),
    "JAM Q20": ("I", "EDP Q3"),
    "JAM Q28": ("I", "EDP Q19"),
    "JAM Q29": ("E", "spring-boot/rest-clients", "What is RestClient and how is it different from RestTemplate and WebClient?"),
    "JAM Q38": ("I", "EDP Q82"),
    "JAM Q43": ("E", "spring-boot/security", "When should you disable CSRF protection?"),
    "JAM Q53": ("I", "EDP Q26"),
    "JAM Q64": ("I", "EDP Q32"),
    "JAM Q67": ("E", "event-driven/idempotency-reliability", "What is the Transactional Outbox pattern?"),
    "JAM Q69": ("E", "event-driven/idempotency-reliability", "What is a dead letter queue/topic and how should you use it?"),
    "JAM Q73": ("I", "EDP Q75"),
    "JAM Q75": ("I", "EDP Q65"),
    "JAM Q88": ("E", "spring-boot/testing", "What is the difference between @SpringBootTest and test slices like @WebMvcTest and @DataJpaTest?"),
    "CJS Q4": ("E", "core-java/oop-concepts", "What are the differences between an abstract class and an interface?"),
    "CJS Q7": ("E", "core-java/java-basics", "Why java is said to be pass-by-value?"),
    "CJS Q8": ("E", "core-java/oop-concepts", "What is constructor chaining?"),
    "CJS Q12": ("E", "core-java/collections", "What is an immutable class?"),
    "CJS Q16": ("E", "core-java/strings-immutability", "What is the difference between String and StringBuffer"),
    "CJS Q18": ("E", "core-java/exception-handling", "What is the difference between checked and Unchecked Exceptions in Java?"),
    "CJS Q25": ("E", "core-java/collections", "When to use ArrayList or LinkedList?"),
    "CJS Q62": ("I", "JAM Q15"),
    "CJS Q105": ("I", "JAM Q57"),
    "CJS Q106": ("I", "JAM Q56"),
}

NEW_CATEGORIES = {
    "sql": ("SQL", 6, "SQL theory and the practical queries interviewers ask: joins, Nth highest salary, duplicates, window functions, indexes and transactions."),
    "senior-backend": ("Senior Backend & System Design", 8,
                       "Production ownership, data consistency across systems, CI/CD, Kubernetes, observability and whiteboard design scenarios."),
}
NEW_TOPICS = {
    "core-java/modern-java": "Lambdas, Streams & Modern Java",
    "event-driven/aws-sqs": "AWS SQS with Spring Cloud AWS",
    "spring-boot/whats-new": "What's New in Spring Boot 3 & 4",
    "spring-boot/spring-batch": "Spring Batch",
    "spring-boot/graphql-grpc": "GraphQL & gRPC",
    "sql/querying-analytics": "Querying, Joins & Data Modeling",
    "sql/transactions-indexing": "Transactions, Indexing & Performance",
    "senior-backend/ownership-behavioural": "Ownership & Behavioural",
    "senior-backend/billing-consistency": "Billing Correctness & Data Consistency",
    "senior-backend/delivery-operations": "CI/CD, Kubernetes & Observability",
    "senior-backend/whiteboard-scenarios": "Whiteboard Scenarios",
}

# Code samples whose indentation could not be recovered automatically (YAML / Gradle).
FIXES = {
    "JAM Q93": '''```kotlin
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
```''',
    "JAM Q94": '''```yaml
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
```''',
    "JAM Q98": '''```yaml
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
```''',
}


def apply_fix(item):
    fix = FIXES.get(item["source"])
    if not fix:
        return item["a"]
    a = item["a"]
    blocks = list(re.finditer(r"```\w*\n.*?```", a, re.S))
    start, end = blocks[0].start(), blocks[-1].end()
    return a[:start] + fix + a[end:]


def main():
    items = json.loads(Path(sys.argv[1]).read_text())
    files = {}            # "cat/topic" -> text

    def load(key):
        if key not in files:
            p = CONTENT / f"{key}.md"
            if p.exists():
                files[key] = p.read_text().rstrip() + "\n"
            else:
                files[key] = f"---\ntitle: {NEW_TOPICS[key]}\norder: 99\n---\n"
        return files[key]

    placed = {}           # source -> (key, heading) where its answer lives
    stats = {"new": 0, "merged": 0}
    for it in items:
        answer = apply_fix(it)
        dup = DUPES.get(it["source"])
        if dup and dup[0] == "I":
            dup = ("E",) + placed[dup[1]]
        if dup:
            key, heading = dup[1], dup[2]
            text = load(key)
            m = re.search(r"(?m)^## " + re.escape(heading) + r"\s*$", text)
            if not m:
                sys.exit(f"heading not found for {it['source']}: {key} :: {heading}")
            nxt = re.search(r"(?m)^## ", text[m.end():])
            cut = m.end() + nxt.start() if nxt else len(text)
            block = text[:cut].rstrip() + "\n\n**In more depth:**\n\n" + answer + "\n\n"
            files[key] = block + text[cut:]
            placed[it["source"]] = (key, heading)
            stats["merged"] += 1
        else:
            key = f"{it['cat']}/{it['topic']}"
            text = load(key)
            files[key] = text.rstrip() + f"\n\n## {it['q']}\n\n{answer}\n"
            placed[it["source"]] = (key, it["q"])
            stats["new"] += 1

    for slug, (title, order, desc) in NEW_CATEGORIES.items():
        idx = CONTENT / slug / "_index.md"
        if not idx.exists():
            idx.parent.mkdir(parents=True, exist_ok=True)
            idx.write_text(f"---\ntitle: {title}\norder: {order}\ndescription: {desc}\n---\n")
    for key, text in files.items():
        p = CONTENT / f"{key}.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(re.sub(r"\n{3,}", "\n\n", text).rstrip() + "\n")
    print(stats, "files touched:", len(files))


if __name__ == "__main__":
    main()
