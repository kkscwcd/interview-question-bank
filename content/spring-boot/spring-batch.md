---
title: Spring Batch
order: 13
---

## Explain the core Spring Batch architecture and the role of each component.

A Job is the named batch workflow and contains one or more Step instances connected by flow rules. A Step is one independently tracked unit of work. The JobRepository persists metadata such as job instances, executions, step executions, status, counts, and execution context so operations and restart are possible. A job launcher or operator starts and manages executions using JobParameters.

A JobInstance is identified by job name plus its identifying parameters. Each attempt is a JobExecution; each step attempt has a StepExecution. The ExecutionContext stores restart state, such as a reader position, but should contain small serializable metadata rather than business payloads.

Configuration is usually expressed with @Bean methods that build jobs, steps, readers, processors, and writers. @StepScope and @JobScope create late-bound components that can read job parameters or execution context. Spring Boot can auto-configure much of the infrastructure; add @EnableBatchProcessing only when the chosen Boot/Batch setup requires the explicit customization.

**Key concepts:** Job, Step, JobRepository, JobInstance, JobExecution, StepExecution, ExecutionContext

> **Interview trap:** Running the same job name with a new timestamp parameter creates a new job instance rather than restarting the failed instance.

## Compare chunk-oriented processing and a tasklet. Where is the transaction boundary?

Chunk processing repeatedly reads individual items, optionally transforms each item, writes a collection, and commits at the configured chunk or completion-policy boundary. ItemReader, ItemProcessor, and ItemWriter separate input, business transformation, and output. When a chunk fails, its transaction normally rolls back and the framework can retry or identify skippable items according to policy.

Use a tasklet for a naturally single operation or custom loop, such as moving a file, invoking a stored procedure, deleting a partition, or waiting for an external condition. The tasklet executes within the step's repeat and transaction configuration and returns a completion status.

Chunk size is a trade-off. Larger chunks reduce commit overhead and improve batch-write efficiency but increase rollback work, lock duration, memory, and recovery granularity. Match chunk size to database batch capabilities, item cost, failure rate, and transaction limits rather than using an arbitrary number.

**Key concepts:** chunk, ItemReader, ItemProcessor, ItemWriter, tasklet, commit interval, rollback granularity

> **Interview trap:** An external HTTP call inside a database chunk transaction can hold locks while waiting and cannot be rolled back by the database if the later commit fails.

## How do you design a restartable and fault-tolerant Spring Batch job?

Use stable identifying job parameters and persist checkpoints through restart-aware readers and writers, commonly ItemStream implementations. On restart, completed steps are normally not rerun unless configured, and a failed step resumes from stored state where its components support it. The input must have deterministic ordering and a stable view, or the checkpoint may refer to different records after data changes.

Make writes idempotent with upsert, a process marker, a unique business key, or a staging-and-swap design. Classify errors: retry transient deadlocks, throttling, or network failures with a small limit and backoff; skip only approved record-level data problems; fail the job for invariants, widespread corruption, or a breached skip limit. Capture rejected records with reason and source position for remediation.

Use @StepScope for a reader whose resource comes from a job parameter. Add job and step listeners for audit and notification, but do not hide failures by changing every exit status to COMPLETED. Test crash and restart at read, process, write, and commit boundaries.

**Key concepts:** checkpoint, ItemStream, @StepScope, deterministic ordering, retry, skip, idempotent writer

> **Interview trap:** A retryable exception around a non-idempotent remote write can create duplicates unless the remote operation has an idempotency key.

```java
@Bean
@StepScope
FlatFileItemReader<UserRow> userReader(
    @Value("#{jobParameters['inputFile']}") Resource inputFile) {
    return new FlatFileItemReaderBuilder<UserRow>()
        .name("userReader")
        .resource(inputFile)
        .delimited()
        .names("externalId", "name", "email")
        .targetType(UserRow.class)
        .build();
}
```

## How do you scale Spring Batch, and how can Kafka, Solace, or SQS trigger or distribute work?

Measure a simple single-threaded job first. Then choose the narrowest scaling model that removes the measured bottleneck: parallel steps for independent flows; a multi-threaded step or local chunking for thread-safe local processing; partitioning when input can be divided into stable ranges; remote chunking when a manager reads and distributes chunks to remote workers; or remote step execution for independently executable partitions.

Concurrency changes semantics. Readers, processors, and writers must meet the selected model's thread-safety rules; ordering may change; database and HTTP pools must match useful concurrency; and restart metadata must uniquely identify partitions. Remote chunking needs durable middleware and duplicate-safe workers. Partitioning divides input ownership, while remote chunking dynamically sends chunks of items - they are not the same pattern.

A Kafka, Solace, or SQS listener can validate a command and launch a job, but the message ID and business date should map to stable job parameters so redelivery does not launch duplicate instances. Acknowledge the message only after the launch decision is durably recorded. For very small per-message work, a normal event consumer is usually simpler than starting a batch job for every event.

**Key concepts:** parallel steps, multi-threaded step, local chunking, partitioning, remote chunking, stable job parameters

> **Interview trap:** Adding a TaskExecutor to a step without checking component thread safety and transaction behavior can corrupt output or make restarts unpredictable.
