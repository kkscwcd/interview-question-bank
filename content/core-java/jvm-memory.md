---
title: JVM, Class Loading & Memory
order: 10
---

## Can an object's finalize() method be invoked while it is reachable?

<!-- source: core java interview que...docx -->

An object's finalize() method cannot be invoked by the garbage collector while the object is still reachable. However, an object's finalize() method may be invoked by other objects.

## How many times may an object's finalize() method be invoked by the garbage collector?

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

An object's finalize() method may only be invoked once by the garbage collector.

## Can an object be garbage collected while it is still reachable?

<!-- source: core java interview que...docx -->

A reachable object cannot be garbage collected. Only unreachable objects may be garbage collected..

## Under what conditions is an object's finalize() method invoked by the garbage collector?

<!-- source: core java interview que...docx -->

The garbage collector invokes an object's finalize() method when it detects that the object has become unreachable.

## If an object is garbage collected, can it become reachable again?

<!-- source: core java interview que...docx -->

Once an object is garbage collected, it ceases to exist.It can no longer become reachable again.

## What is JVM

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

When we install a java package. It contains 2 things  
\* The Java Runtime Environment (JRE)  
\* The Java Development Kit (JDK)

The JRE provides runtime support for Java applications. The JDK provides the Java compiler and other development tools. The JDK includes the JRE.

Both the JRE and the JDK include a Java Virtual Machine (JVM). This is the application that executes a Java program. A Java program requires a JVM to run on a particular platform

**Another way to put it:**

JVM stands for Java Virtual Machine. It is the run time for java programs. All are java programs are running inside this JVM only. It converts java byte code to OS specific commands. In addition to governing the execution of an application's byte codes, the virtual machine handles related tasks such as managing the system's memory, providing security against malicious code, and managing multiple threads of program execution.

## When are the static variables loaded into the memory

<!-- source: core java interview que...docx -->

During the class load time

## When are the non static variables loaded into the memory

<!-- source: core java interview que...docx -->

They are loaded just before the constructor is called

## What are the Bootstrap, Extension and System class loaders?

<!-- source: Miscellaneous  Java Questions.doc -->

There three types of class loaders:-

Bootstrap Class loader also called as primordial class loader.

Extension Class loader.

System Class loader.

Let’s now try to get the fundamentals of these class loaders.

**Bootstrap Class loader**

Bootstrap class loader loads those classes those which are essential for JVM to function properly. Bootstrap class loader is responsible for loading all core java classes for instance java.lang.\*, java.io.\* etc. Bootstrap class loader finds these necessary classes from “jdk/jre/lib/rt.jar”. Bootstrap class loader cannot be instantiated from JAVA code and is implemented natively inside JVM.

**Extension Class loader**

The extension class loader also termed as the standard extensions class loader is a child of the bootstrap class loader. Its primary responsibility is to load classes from the extension directories, normally located the “jre/lib/ext” directory. This provides the ability to simply drop in new extensions, such as various security extensions, without requiring modification to the user's class path.

**System Class loader**

The system class loader also termed application class loader is the class loader responsible for loading code from the path specified by the CLASSPATH environment variable. It is also used to load an application’s entry point class that is the "static void main ()" method in a class.

## What is the difference among JVM Spec, JVM Implementation, JVM Runtime?

<!-- source: MyCoreJavaQuestion.doc -->

The JVM spec is the blueprint for the JVM generated and owned by Sun. The JVM implementation is the actual implementation of the spec by a vendor and the JVM runtime is the actual running instance of a JVM implementation

## What is difference between java.lang.Class and java.lang.ClassLoader? What is the hierarchy of ClassLoader?

<!-- source: MyCoreJavaQuestion.doc -->

Class 'java.lang.Class' represent classes and interfaces in a running Java application. JVM construct 'Class' object when class in loaded. Where as a ClassLoader is also a class which loads the class files into memory in order for the Java programs to execute properly. The hierarchy of ClassLoaders is:  
Bootstrap ClassLoaders  
Extensive ClassLoaders  
System Classpath ClassLoaders  
Application ClassLoaders

## What is phantom memory?

<!-- source: MyCoreJavaQuestion.doc -->

Phantom memory is the memory that does not exist in reality.

## What is an Object and how do you allocate memory to it?

<!-- source: MyCoreJavaQuestion.doc -->

Object is an instance of a class and it is a software unit that combines a structured set of data with a set of operations for inspecting and manipulating that data. When an object is created using new operator, memory is allocated to it.

## Differentiate JDK, JVM, runtime environment, bytecode, interpreter, and JIT compiler.

The Java Development Kit contains the compiler, runtime, diagnostic tools, standard libraries, and other development utilities. The JVM executes class files according to the virtual-machine specification. A runtime distribution combines a JVM and libraries needed to run applications; the historical separately installed JRE is less central in modern modular deployments.

javac compiles source into platform-independent bytecode plus metadata. The JVM verifies, links, and executes it. Hot code may begin interpreted and then be compiled by tiered JIT compilers into optimized machine code using runtime profiles. Deoptimization can return execution to a less optimized form when speculative assumptions become invalid.

> **Senior signal:** Discuss startup, warmup, profiling, inlining, deoptimization, and why benchmark results before steady state can be misleading.

> **Common trap:** Saying Java is only interpreted or that bytecode itself runs directly on the CPU.

## What are the class loading, linking, and initialization phases?

Loading finds bytes and creates a Class representation. Linking includes verification, preparation of static storage with default values, and symbolic-reference resolution that may occur lazily. Initialization executes class initialization code, including static field initializers and static blocks, once under JVM synchronization.

Initialization is triggered by active use such as creating an instance, invoking a static method, or reading a non-constant static field. Compile-time constants can be inlined into callers and may not trigger initialization. Initialization failure is remembered and later uses can produce NoClassDefFoundError.

> **Senior signal:** Differentiate ClassNotFoundException, NoClassDefFoundError, and ExceptionInInitializerError, and connect constant inlining to deployment compatibility.

> **Common trap:** Treating class loading and class initialization as the same event.

## How does parent delegation work, and when are custom class loaders needed?

A typical class loader first asks its parent to load a class, preventing application code from replacing core platform classes and improving type consistency. Bootstrap, platform, and application loaders form the common hierarchy, while servers, plugin systems, test runners, and module containers may create isolated loaders.

A class identity is the pair of its binary name and defining class loader. Two loaders can load the same class name and produce incompatible types. Child-first loading can support plugins or version isolation but increases security, duplication, and linkage complexity.

> **Senior signal:** Explain type identity, context class loaders, resource loading, and why isolation boundaries must be designed rather than improvised.

> **Common trap:** Assuming identical fully qualified names guarantee assignment compatibility across class loaders.

## What causes class-loader leaks in long-running Java applications?

A class loader can be collected only when the loader, its classes, their static state, and all instances are unreachable. Leaks occur when a long-lived root outside the deployment retains a class or object from a reloadable loader. Common sources include static registries, executor threads, ThreadLocal values, JDBC drivers, logging caches, MBeans, timers, and native callbacks.

Symptoms include growing metaspace and multiple copies of application classes after redeploy. Diagnose with class-loader statistics, heap dumps, dominator trees, and paths to GC roots. Cleanup must unregister callbacks, stop owned threads, clear ThreadLocals, close resources, and avoid global caches keyed by application classes.

> **Senior signal:** Look for the retaining root outside the loader boundary; increasing MaxMetaspaceSize only postpones failure.

> **Common trap:** Calling every Metaspace OOM a need for a larger metaspace without checking redeploy or generated-class growth.

## Describe JVM memory areas and which are heap versus native memory.

The Java heap stores objects and arrays and is managed by the garbage collector. Each thread has a stack containing frames, local variables, operand state, and return information. Metaspace stores class metadata in native memory. The code cache stores compiled machine code. The JVM also uses native memory for thread stacks, GC structures, compiler data, symbols, direct buffers, JNI, and mapped files.

Process resident memory can therefore be much larger than -Xmx. A healthy heap graph does not rule out native-memory exhaustion. Use operating-system metrics and Native Memory Tracking when available, and budget memory for the heap plus non-heap consumers and safety headroom inside containers.

> **Senior signal:** Explain committed versus reserved memory and reconcile heap metrics with RSS, thread count, direct buffers, and metaspace.

> **Common trap:** Assuming -Xmx is the maximum memory the Java process can consume.

## How are objects allocated, and what are TLABs and escape analysis?

Most objects are allocated by moving a pointer in the current allocation region, which is very fast. Thread-local allocation buffers let threads allocate without contending on one global pointer. Large or exceptional allocations may take slower paths, and allocation ultimately consumes memory that the GC must reclaim.

Escape analysis lets the JIT prove that some objects do not escape a method or thread. It may eliminate an allocation, replace fields with scalar values, or remove locks. These are optimizations, not language guarantees. Object pooling can make performance worse by retaining data, adding synchronization, and defeating generational collection.

> **Senior signal:** Measure allocation rate and retained size separately; a high rate of short-lived objects may be acceptable until CPU or pause targets are missed.

> **Common trap:** Claiming every local object is allocated on the stack or manually pooling ordinary small objects without evidence.

## Stack versus heap: what determines placement, and what causes StackOverflowError?

The language specification does not promise a simple rule that primitives live on the stack and objects live on the heap. Local variables and references are represented in frames, while ordinary objects are logically heap allocated, but JIT optimization may eliminate or scalar-replace allocations. Focus on observable semantics rather than a fixed physical model.

StackOverflowError occurs when a thread exhausts its stack, often due to unbounded recursion, very deep legitimate recursion, or unusually large frames. Increasing stack size may help a known deep algorithm but reduces the number of platform threads that fit in native memory and can hide a recursion bug.

> **Senior signal:** Use a thread dump and repeating stack pattern to find recursion; explain the native-memory trade-off of -Xss.

> **Common trap:** Diagnosing every StackOverflowError by increasing -Xss without finding the recursive cycle.

## What are GC roots, reachability, and strong, soft, weak, and phantom references?

The collector starts from GC roots such as live thread stacks, static fields of loaded classes, JNI references, and JVM internal roots, then traces reachable objects. Strongly reachable objects are retained. Weakly reachable objects can be cleared promptly when no strong or soft path remains. Soft references are cleared according to memory-sensitive policy and are unsuitable as a predictable cache. Phantom references are enqueued after final reachability processing and support post-mortem cleanup coordination with ReferenceQueue.

Reachable does not mean useful. A memory leak in Java is usually unwanted reachability from a long-lived root. Prefer explicit lifecycle and bounded caches. Use Cleaner or phantom-reference infrastructure only when deterministic close cannot be guaranteed, never as the primary resource-management path.

> **Senior signal:** Trace a retained object to its GC root and distinguish object lifetime from resource lifetime.

> **Common trap:** Saying the GC collects objects when they go out of scope or using SoftReference as a production cache policy.

## Explain the generational hypothesis and young, old, minor, major, and full collections.

Many workloads create large numbers of objects that die young. Generational collectors exploit this by allocating most objects in a young generation and collecting it frequently, copying or promoting survivors. Longer-lived data resides in an old generation and is collected less often or concurrently depending on the collector.

Terms such as minor, major, mixed, and full GC are collector- and tool-dependent. A full GC generally means a stop-the-world collection of most or all managed heap and can include compaction and class unloading. Read the actual GC event name and collector documentation rather than relying only on generic terminology.

> **Senior signal:** Relate allocation rate, survival, promotion, live-set size, and remembered-set work to pause and throughput behavior.

> **Common trap:** Assuming an old-generation event is always a full GC or that all collectors divide memory identically.

## How does G1 work, and which problems should you recognize?

G1 divides the heap into equal-sized regions rather than fixed contiguous young and old spaces. It performs young evacuations, concurrent marking, and mixed collections that evacuate selected old regions with high reclaimable space. Remembered sets track cross-region references, and the collector aims to meet a pause-time goal with good throughput rather than guaranteeing a hard deadline.

Watch for allocation pressure, to-space exhaustion, evacuation failure, long remark or cleanup phases, remembered-set cost, and humongous objects that occupy one or more special regions. Start with a sensible heap and pause goal, inspect unified GC logs, and reduce problematic allocation or live data before adding many low-level flags.

> **Senior signal:** Explain why setting a tighter pause target can increase collection frequency and CPU cost, and why fixed young-generation flags can interfere with G1 ergonomics.

> **Common trap:** Treating MaxGCPauseMillis as a guaranteed SLA or copying dozens of G1 flags from another workload.

## How do you choose among Serial, Parallel, G1, ZGC, and Shenandoah collectors?

Serial GC is simple and suitable for very small heaps or constrained single-processor-style workloads. Parallel GC prioritizes throughput using multiple stop-the-world workers. G1 is a balanced mostly concurrent collector and the common HotSpot default on server-class configurations. ZGC targets very low pauses with concurrent work and needs heap headroom. Shenandoah also targets low pauses but availability and behavior depend on the JDK distribution and platform.

Choose from workload goals: acceptable tail latency, throughput, heap and live-set size, CPU budget, allocation rate, startup, and operational maturity. Begin with the runtime default unless requirements justify change, then compare collectors under representative load and identical resource limits.

> **Senior signal:** Present evidence from p99 latency, throughput, CPU, pause distribution, footprint, and failure behavior - not collector popularity.

> **Common trap:** Calling one collector universally best or comparing it with different heap sizes and container limits.

## What are safepoints and stop-the-world pauses, and why can a pause occur outside a major GC?

A safepoint is a JVM state where threads can be brought to locations suitable for global runtime operations. Stop-the-world means application threads are paused while the JVM performs work. GC phases are common causes, but deoptimization, biased-lock legacy operations on older runtimes, class redefinition, heap inspection, or other VM operations can also require safepoints.

Observed pause time includes time to reach the safepoint plus work performed there. Long time-to-safepoint can come from problematic native code or rare execution patterns. Correlate application latency with safepoint and GC logs instead of assuming every pause is a full collection.

> **Senior signal:** Break latency into request time, scheduler delay, safepoint reach time, GC work, and downstream waiting.

> **Common trap:** Looking only at total GC time and missing a few long pauses that dominate p99 latency.

## What Java memory leaks and OutOfMemoryError variants should you recognize?

A heap leak is unwanted retention, often from unbounded caches, static collections, listener registries, queues, session maps, or oversized batch graphs. Java heap space indicates allocation cannot be satisfied. GC overhead limit indicates excessive collection with little recovery under collectors that enforce it. Metaspace points to class metadata pressure. Unable to create native thread often means native memory, process limits, or thread-count exhaustion. Direct buffer memory and native allocation failures occur outside the ordinary heap.

Also distinguish a large legitimate live set from a leak. Compare heap occupancy after full or concurrent-cycle completion, allocation rate, class histograms over time, and retained paths. Container termination by the operating system may produce no Java OOM at all.

> **Senior signal:** Map each failure to the relevant memory pool, evidence source, and containment action before changing a limit.

> **Common trap:** Increasing -Xmx for native-thread or direct-memory failures, or taking only one heap snapshot and declaring a leak.

## How do you investigate high CPU, memory growth, long GC pauses, or a hung JVM?

Preserve evidence before restarting. Confirm the runtime version, flags, container limit, process RSS, heap usage, allocation rate, thread count, file descriptors, and downstream health. Capture several thread dumps for CPU or hangs, a class histogram and heap dump for retention, GC and safepoint logs for pauses, Native Memory Tracking for native growth, and a Java Flight Recording for correlated CPU, allocation, locks, I/O, and GC events.

For GC tuning, first correct unbounded retention, excessive allocation, humongous buffers, thread leaks, or undersized containers. Set a realistic heap with native headroom. Compare pause distribution, throughput, and post-cycle occupancy. Change one major variable at a time and validate with production-like load.

```bash
jcmd <pid> VM.version
jcmd <pid> VM.flags
jcmd <pid> Thread.print -l
jcmd <pid> GC.class_histogram
jcmd <pid> JFR.start name=diag settings=profile duration=5m filename=diag.jfr

# Useful startup evidence
-Xlog:gc*,safepoint:file=gc.log:time,uptime,level,tags
-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/dumps
```

> **Senior signal:** Form a hypothesis from correlated evidence and define the success metric before changing JVM flags.

> **Common trap:** Running System.gc(), clearing caches blindly, or tuning from a single average-pause number.

## How do you benchmark and optimize Java code without being misled?

Begin with a user-visible objective and profile the complete workload. Microbenchmarks are vulnerable to JIT warmup, dead-code elimination, constant folding, allocation elimination, timer noise, CPU scaling, and GC interference. Use JMH for microbenchmarks because it manages warmup, forks, measurement iterations, state scope, and result consumption.

A faster micro-operation may not improve end-to-end latency when the bottleneck is I/O, lock contention, database work, cache misses, or allocation elsewhere. Compare distributions, not only averages; keep test data realistic; and validate changes under concurrency with the same runtime and resource limits as production.

```java
@Benchmark
public long sumOrders(BenchmarkState state) {
    return state.orders.stream()
        .mapToLong(Order::amountInCents)
        .sum();
}
```

> **Senior signal:** State the baseline, confidence, allocation rate, CPU profile, and end-to-end impact; keep benchmark code in version control.

> **Common trap:** Timing a loop once with System.nanoTime and publishing the result as proof.
