---
title: Multithreading
order: 6
---

## Why would you use a synchronized block vs. synchronized method?

<!-- source: core java interview que...docx -->

Synchronized blocks place locks for shorter periods than synchronized methods.

## What's the difference between the methods sleep() and wait()

<!-- source: core java interview que...docx -->

The code sleep(1000); puts thread aside for exactly one second. The code wait(1000), causes a wait of up to one second. A thread could stop waiting earlier if it receives the notify() or notifyAll() call. The method wait() is defined in the class Object and the method sleep() is defined in the class Thread.

## What methods java providing for Thread communications?

<!-- source: core java interview que...docx -->

Java provides three methods that threads can use to communicate with each other: wait, notify, and notifyAll. These methods are defined for all Objects (not just Threads). The idea is that a method called by a thread may need to wait for some condition to be satisfied by another thread; in that case, it can call the wait method, which causes its thread to wait until another thread calls notify or notifyAll.

## What is the difference between notify and notify All methods?

<!-- source: core java interview que...docx -->

A call to notify causes at most one thread waiting on the same object to be notified (i.e., the object that calls notify must be the same as the object that called wait). A call to notifyAll causes all threads waiting on the same object to be notified. If more than one thread is waiting on that object, there is no way to control which of them is notified by a call to notify (so it is often better to use notifyAll than notify).

## What is Runnable interface ? Are there any other ways to make a java program as multithred java program?

<!-- source: core java interview que...docx -->

There are two ways to create new kinds of threads:

- Define a new class that extends the Thread class  
- Define a new class that implements the Runnable interface, and pass an object of that class to a Thread's constructor.  
- An advantage of the second approach is that the new class can be a subclass of any class, not just of the Thread class.

## How can i tell what state a thread is in ?

<!-- source: core java interview que...docx -->

Prior to Java 5, isAlive() was commonly used to test a threads state. If isAlive() returned false the thread was either new or terminated but there was simply no way to differentiate between the two.

Starting with the release of Tiger (Java 5) you can now get what state a thread is in by using the getState() method which returns an Enum of Thread.States. A thread can only be in one of the following states at a given point in time.

```xml
<table style="width:99%;">
<colgroup>
<col style="width: 21%" />
<col style="width: 78%" />
</colgroup>
<thead>
<tr>
```

<th style="text-align: center;"><blockquote>

```xml
<p>NEW</p>
</blockquote></th>
```

<th style="text-align: center;"><blockquote>

```xml
<p>A Fresh thread that has not yet started to execute.</p>
</blockquote></th>
</tr>
</thead>
<tbody>
<tr>
```

<td style="text-align: center;"><blockquote>

```xml
<p>RUNNABLE</p>
</blockquote></td>
```

<td style="text-align: center;"><blockquote>

```xml
<p>A thread that is executing in the Java virtual machine.</p>
</blockquote></td>
</tr>
<tr>
```

<td style="text-align: center;"><blockquote>

```xml
<p>BLOCKED</p>
</blockquote></td>
```

<td style="text-align: center;"><blockquote>

```xml
<p>A thread that is blocked waiting for a monitor lock.</p>
</blockquote></td>
</tr>
<tr>
```

<td style="text-align: center;"><blockquote>

```xml
<p>WAITING</p>
</blockquote></td>
```

<td style="text-align: center;"><blockquote>

```xml
<p>A thread that is wating to be notified by another thread.</p>
</blockquote></td>
</tr>
<tr>
```

<td style="text-align: center;"><blockquote>

```xml
<p>TIMED_WAITING</p>
</blockquote></td>
```

<td style="text-align: center;"><blockquote>

```xml
<p>A thread that is wating to be notified by another thread for a specific amount of time</p>
</blockquote></td>
</tr>
<tr>
```

<td style="text-align: center;"><blockquote>

```xml
<p>TERMINATED</p>
</blockquote></td>
```

<td style="text-align: center;"><blockquote>

```xml
<p>A thread whos run method has ended.</p>
</blockquote></td>
</tr>
</tbody>
</table>
The folowing code prints out all thread states. public class ThreadStates{ public static void main(String[] args){ Thread t = new Thread(); Thread.State e = t.getState(); Thread.State[] ts = e.values(); for(int i = 0; i < ts.length; i++){ System.out.println(ts[i]); } } }
```

## What is synchronized keyword? In what situations you will Use it?

<!-- source: core java interview que...docx -->

Synchronization is the act of serializing access to critical sections of code. We will use this keyword when we expect multiple threads to access/modify the same data. To understand synchronization we need to look into thread execution manner.

Threads may execute in a manner where their paths of execution are completely independent of each other. Neither thread depends upon the other for assistance. For example, one thread might execute a print job, while a second thread repaints a window. And then there are threads that require synchronization, the act of serializing access to critical sections of code, at various moments during their executions. For example, say that two threads need to send data packets over a single network connection. Each thread must be able to send its entire data packet before the other thread starts sending its data packet; otherwise, the data is scrambled. This scenario requires each thread to synchronize its access to the code that does the actual data-packet sending.

If you feel a method is very critical for business that needs to be executed by only one thread at a time (to prevent data loss or corruption), then we need to use synchronized keyword.

**EXAMPLE**

Some real-world tasks are better modeled by a program that uses threads than by a normal, sequential program. For example, consider a bank whose accounts can be accessed and updated by any of a number of automatic teller machines (ATMs). Each ATM could be a separate thread, responding to deposit and withdrawal requests from different users simultaneously. Of course, it would be important to make sure that two users did not access the same account simultaneously. This is done in Java using synchronization, which can be applied to individual methods, or to sequences of statements.

One or more methods of a class can be declared to be synchronized. When a thread calls an object's synchronized method, the whole object is locked. This means that if another thread tries to call any synchronized method of the same object, the call will block until the lock is released (which happens when the original call finishes). In general, if the value of a field of an object can be changed, then all methods that read or write that field should be synchronized to prevent two threads from trying to write the field at the same time, and to prevent one thread from reading the field while another thread is in the process of writing it.

Here is an example of a BankAccount class that uses synchronized methods to ensure that deposits and withdrawals cannot be performed simultaneously, and to ensure that the account balance cannot be read while either a deposit or a withdrawal is in progress. (To keep the example simple, no check is done to ensure that a withdrawal does not lead to a negative balance.)

```java
public class BankAccount { private double balance; // constructor: set balance to given amount public BankAccount( double initialDeposit ) { balance = initialDeposit; } public synchronized double Balance( ) { return balance; } public synchronized void Deposit( double deposit ) { balance += deposit; } public synchronized void Withdraw( double withdrawal ) { balance -= withdrawal; } }
```

Note: that the BankAccount's constructor is not declared to be synchronized. That is because it can only be executed when the object is being created, and no other method can be called until that creation is finished.

There are cases where we need to synchronize a group of statements, we can do that using synchrozed statement.

```java
Java Code Example synchronized ( B ) { if ( D > B.Balance() ) { ReportInsuffucientFunds(); } else { B.Withdraw( D ); } }
```

## Why do threads block on I/O?

<!-- source: core java interview que...docx -->

Threads block on i/o (that is enters the waiting state) so that other threads may execute while the i/o Operation is performed.

## What is synchronization and why is it important?

<!-- source: core java interview que...docx -->

With respect to multithreading, synchronization is the capability to control the access of multiple threads to shared resources. Without synchronization, it is possible for one thread to modify a shared object while another thread is in the process of using or updating that object's value. This often leads to significant errors.

## Can a lock be acquired on a class?

<!-- source: core java interview que...docx -->

Yes, a lock can be acquired on a class. This lock is acquired on the class's Class object.

## What state does a thread enter when it terminates its processing?

<!-- source: core java interview que...docx -->

When a thread terminates its processing, it enters the dead state.

## When a thread blocks on I/O, what state does it enter?

<!-- source: core java interview que...docx -->

A thread enters the waiting state when it blocks on I/O.

## When a thread is created and started, what is its initial state?

<!-- source: core java interview que...docx -->

A thread is in the ready state after it has been created and started.

## What invokes a thread's run() method?

<!-- source: core java interview que...docx -->

After a thread is started, via its start() method or that of the Thread class, the JVM invokes the thread's run() method when the thread is initially executed.

## What method is invoked to cause an object to begin executing as a separate thread?

<!-- source: core java interview que...docx -->

The start() method of the Thread class is invoked to cause an object to begin executing as a separate thread.

## What is the purpose of the wait(), notify(), and notifyAll() methods?

<!-- source: core java interview que...docx -->

The wait(),notify(), and notifyAll() methods are used to provide an efficient way for threads to wait for a shared resource. When a thread executes an object's wait() method, it enters the waiting state. It only enters the ready state after another thread invokes the object's notify() or notifyAll() methods.

## What are the high-level thread states?

<!-- source: core java interview que...docx -->

The high-level thread states are ready, running, waiting, and dead.

## What is an object's lock and which object's have locks?

<!-- source: core java interview que...docx -->

An object's lock is a mechanism that is used by multiple threads to obtain synchronized access to the object. A thread may execute a synchronized method of an object only after it has acquired the object's lock. All objects and classes have locks. A class's lock is acquired on the class's Class object.

## What happens when a thread cannot acquire a lock on an object?

<!-- source: core java interview que...docx -->

If a thread attempts to execute a synchronized method or synchronized statement and is unable to acquire an object's lock, it enters the waiting state until the lock becomes available.

## How does multithreading take place on a computer with a single CPU?

<!-- source: core java interview que...docx -->

The operating system's task scheduler allocates execution time to multiple tasks. By quickly switching between executing tasks, it creates the impression that tasks execute sequentially.

## What happens when you invoke a thread's interrupt method while it is sleeping or waiting?

<!-- source: core java interview que...docx -->

When a task's interrupt() method is executed, the task enters the ready state. The next time the task enters the running state, an InterruptedException is thrown.

## What state is a thread in when it is executing?

<!-- source: core java interview que...docx -->

An executing thread is in the running state.

## How can a dead thread be restarted?

<!-- source: core java interview que...docx -->

A dead thread cannot be restarted.

## What are three ways in which a thread can enter the waiting state?

<!-- source: core java interview que...docx -->

A thread can enter the waiting state by invoking its sleep() method, by blocking on I/O, by unsuccessfully attempting to acquire an object's lock, or by invoking an object's wait() method. It can also enter the waiting state by invoking its (deprecated) suspend() method.

## What method must be implemented by all threads?

<!-- source: core java interview que...docx -->

All tasks must implement the run() method, whether they are a subclass ofThread or implement the Runnable interface.

## What are synchronized methods and synchronized statements?

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

Synchronized methods are methods that are used to control access to an object. A thread only executes a synchronized method after it has acquired the lock for the method's object or class. Synchronized statements are similar to synchronized methods. A synchronized statement can only be executed after a thread has acquired the lock for the object or class referenced in the synchronized statement.

## What are the two basic ways in which classes that can be run as threads may be defined?

<!-- source: core java interview que...docx -->

A thread class may be declared as a subclass of Thread, or it may implement the Runnable interface.

## What are volatile variables

<!-- source: core java interview que...docx -->

It indicates that these variables can be modified asynchronously

### Conversion Casting and Promotion

## Where does java thread support reside

<!-- source: core java interview que...docx -->

It resides in three places

The java.lang.Thread class (Most of the support resides here)  
The java.lang.Object class  
The java language and virtual machine

## What happens when you call the start() method of the thread

<!-- source: core java interview que...docx -->

This registers the thread with a piece of system code called thread scheduler  
The schedulers determines which thread is actually running

## Does calling start () method of the thread causes it to run

<!-- source: core java interview que...docx -->

No it merely makes it eligible to run. The thread still has to wait for the CPU time along with the other threads, then at some time in future, the scheduler will permit the thread to run

## When the thread gets to execute, what does it execute

<!-- source: core java interview que...docx -->

The thread executes a method call run(). It can execute run() method of either of the two choices given below :  
The thread can execute it own run() method.  
The thread can execute the run() method of some other objects  
For the first case you need to subclass the Thread class and give your subclass a run() method  
For the second method you need to have a class implement the interface runnable. Define your run method. Pass this object as an argument to the Thread constructor

## How many methods are declared in the interface runnable

<!-- source: core java interview que...docx -->

The runnable method declares only one method :

```java
public void run();
```

## Which way would you prefer to implement threading , by extending Thread class or implementing Runnable interface

<!-- source: core java interview que...docx -->

The preferred way will be to use Interface Runnable, because by subclassing the Thread class you have single inheritance i.e you wont be able to extend any other class

## What are the different states of the thread

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

They are as follows:

Running: The state that all thread aspire to be  
Various waiting states : Waiting, Sleeping, Suspended and Bloacked  
Ready : Waiting only for the CPU  
Dead : All done

**Another way to put it:**

The different thread states are born,runnable,running,wait/block,dead

## What is Thread priority

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

Every thread has a priority, the higher priorit thread gets preference over the lower priority thread by the thread scheduler

**Another way to put it:**

Thread Priority is an integer value that identifies the relative order in which it should be executed with respect to others. The thread priority values ranging from 1- 10 and the default value is 5. But if a thread have higher priority doesn't means that it will execute first. The thread scheduling depends on the OS.

## What is the default priority of the thread

<!-- source: core java interview que...docx -->

The default priority is 5

## What happens when you call Thread.yield()

<!-- source: core java interview que...docx -->

It caused the currently executing thread to move to the ready state if the scheduler is willing to run any other thread in place of the yielding thread. Yield is a static method of class Thread

## What happens when you call Thread.sleep()

<!-- source: core java interview que...docx -->

It passes time without doing anything and without using the CPU. A call to sleep method requests the currently executing thread to cease executing for a specified amount of time.

## Does the thread method start executing as soon as the sleep time is over

<!-- source: core java interview que...docx -->

No, after the specified time is over the thread enters into ready state and will only execute when the scheduler allows it to do so.

## What do you mean by thread blocking

<!-- source: core java interview que...docx -->

If a method needs to wait an indeterminable amount of time until some I/O occurrence takes place, then a thread executing that method should graciously step out of the Running state. All java I/O methods behave this way. A thread that has graciously stepped out in this way is said to be blocked.

## What threading related methods are there in object class

<!-- source: core java interview que...docx -->

wait(), notify() and notifyAll() are all part of Object class and they have to be called from synchronized code only

## What are the two ways of synchronizing the code

<!-- source: core java interview que...docx -->

Synchronizing an entire method by putting the synchronized modifier in the methods declaration. To execute the method, a thread must acquire the lock of the object that owns the method.

Synchronize a subset of a method by surrounding the desired lines of code with curly brackets and inserting the synchronized expression before the opening curly. This allows you to synchronize the block on the lock of any object at all, not necessarily the object that owns the code

## What happens when the wait() method is called

<!-- source: core java interview que...docx -->

The calling thread gives up CPU  
The calling thread gives up the lock  
The calling thread goes into the monitor's waiting pool

## What happens when the notify() method is called

<!-- source: core java interview que...docx -->

One thread gets moved out of monitors waiting pool and into the ready state  
The thread that was notified ust reacquire the monitors locl before it can proceed

## Using notify () method how you can specify which thread should be notified

<!-- source: core java interview que...docx -->

You cannot specify which thread is to be notified, hence it is always better to call notifyAll() method

### java.lang & java.util Packages

## What is the difference between notify and notifyAll method?

<!-- source: MyCoreJavaQuestion.doc -->

notify wakes up a single thread that is waiting for object's monitor. If any threads are waiting on this object, one of them is chosen to be awakened. The choice is arbitrary and occurs at the discretion of the implementation. notifyAll Wakes up all threads that are waiting on this object's monitor. A thread waits on an object's monitor by calling one of the wait methods.

## What does wait method do?

<!-- source: MyCoreJavaQuestion.doc -->

It causes current thread to wait until either another thread invokes notify or notifyAll method of the current object, or a specified amount of time has elapsed.

## What are the different ways in which a thread can enter into waiting state?

<!-- source: MyCoreJavaQuestion.doc -->

There are three ways for a thread to enter into waiting state. By invoking its sleep() method, by blocking on I/O, by unsuccessfully attempting to acquire an object's lock, or by invoking an object's wait() method.

## How can we create a thread?

<!-- source: MyCoreJavaQuestion.doc -->

A thread can be created by extending Thread class or by implementing Runnable interface. Then we need to override the method public void run().

## What is deadlock?

<!-- source: MyCoreJavaQuestion.doc -->

A Deadlock is a situation when two threads are waiting on each other to release a resource. Each thread waiting for a resource which is held by the other waiting thread.

## What is the difference between creating a thread by extending Thread class and by implementing Runnable interface? Which one should prefer?

<!-- source: MyCoreJavaQuestion.doc -->

When creating a thread by extending the Thread class, it is not mandatory to override the run method (If we are not overriding the run method , it is useless), because Thread class have already given a default implementation for run method. But if we are implementing Runnable , it is mandatory to override the run method. The preferred way to create a thread is by implementing Runnable interface, because it give loose coupling.

## What is daemon thread?

<!-- source: MyCoreJavaQuestion.doc -->

Theards which are running on the background are called deamon threads. daemon thread is a thread which doesn't give any chance to run other threads once it enters into the run state it doesn't give any chance to run other threads. Normally it will run forever, but when all other non-daemon threads are dead, daemon thread will be killed by JVM

## What is a green thread?

<!-- source: MyCoreJavaQuestion.doc -->

Native threads can switch between threads preemptively. Green threads switch only when control is explicitly given up by a thread ( Thread.yield(), Object.wait(), etc.) or a thread performs a blocking operation (read(), etc.). On multi-CPU machines, native threads can run more than one thread simultaneously by assigning different threads to different CPUs. Green threads run on only one CPU. Native threads create the appearance that many Java processes are running: each thread takes up its own entry in the process table. One clue that these are all threads of the same process is that the memory size is identical for all the threads - they are all using the same memory. The process table is not infinitely large, and processes can only create a limited number of threads before running out of system resources or hitting configured limits.

## What is volatile variable?

<!-- source: MyCoreJavaQuestion.doc -->

A volatile variable is not allowed to have a local copy of a variable that is different from the value currently held in "main" memory. Volatile modifier requests the JVM to always access the shared copy of the variable so the its most current value is always read.

## How would you implement a thread pool?

<!-- source: MyCoreJavaQuestion.doc -->

The ThreadPool class is a generic implementation of a thread pool, which takes the following input   Size of the pool to be constructed and name of the class which implements Runnable (which has a visible default constructor) and constructs a thread pool with active threads that are waiting for activation. once the threads have finished processing they come back and wait once again in the pool.

## Explain the Java Memory Model, happens-before, volatile, synchronized, and atomics.

The Java Memory Model defines when writes by one thread are guaranteed to be visible to another and what reorderings are allowed. A happens-before relationship provides that guarantee. Examples include releasing and later acquiring the same monitor, writing and later reading the same volatile variable, thread start, and successful thread join.

volatile provides visibility and ordering for reads and writes of that variable, but a compound operation such as count++ is still not atomic. synchronized provides mutual exclusion plus visibility. Atomic classes provide lock-free atomic operations such as compare-and-set for specific state transitions.

I choose the simplest mechanism that protects the invariant. A volatile boolean is suitable for a stop flag. AtomicLong works for an independent counter. Multiple fields that must change together usually need a lock, immutable state swapped atomically, or confinement to one thread. Database concurrency is separate; Java locks do not protect data across service instances.

**Likely follow-up questions:**

- Why is double-checked locking safe only with volatile?
- What is the ABA problem?
- Can ConcurrentHashMap make a multi-step read-modify-write atomic?

> **Senior signal:** State the invariant first, then choose the primitive. Interviewers often reject answers that choose volatile without explaining atomicity.

## How do you size executors and prevent thread-pool overload?

For CPU-bound work, the useful parallelism is near the available cores. For blocking I/O, more concurrency can help, but the limit must respect downstream capacity, memory, database connections, and latency objectives. I measure instead of relying on one formula.

Every executor needs an explicit queue policy, rejection policy, naming, metrics, and shutdown behavior. An unbounded queue hides overload until latency and memory grow. A bounded queue plus rejection or caller-runs behavior creates backpressure. Separate pools are useful when one dependency must not starve unrelated work.

I monitor active threads, queue depth, rejection count, task latency, and downstream saturation. Increasing threads is not a fix when the database pool has 20 connections or an external API allows 50 requests per second.

```java
@Bean(destroyMethod = "shutdown")
ExecutorService salesExecutor(MeterRegistry registry) {
    ThreadPoolExecutor executor = new ThreadPoolExecutor(
        8, 16, 60, TimeUnit.SECONDS,
        new ArrayBlockingQueue<>(500),
        new ThreadFactoryBuilder().setNameFormat("sales-call-%d").build(),
        new ThreadPoolExecutor.CallerRunsPolicy());

    ExecutorServiceMetrics.monitor(registry, executor, "sales.executor");
    return executor;
}
```

**Likely follow-up questions:**

- What happens with an unbounded LinkedBlockingQueue?
- When is CallerRunsPolicy useful and when is it dangerous?
- How should executor size relate to the JDBC connection pool?

> **Senior signal:** Thread pools are capacity controls, not merely performance knobs. Discuss queues, rejection, metrics, and dependent resources.

## How do you compose asynchronous work with CompletableFuture safely?

I use thenCompose for dependent asynchronous stages, thenCombine for independent stages, and exceptionally or handle for deliberate error mapping. I pass an explicit executor for production work rather than silently using the common pool.

Each remote stage needs a timeout, and cancellation or deadline information should propagate where possible. I preserve the original exception and distinguish a business failure from an infrastructure timeout. I also avoid blocking with join inside request threads unless that is an intentional boundary, because it can defeat the asynchronous design.

CompletableFuture does not automatically make a workflow transactional. If two stages update different systems, I use a state machine, outbox, compensation, or reconciliation rather than pretending the futures form one atomic unit.

```java
CompletableFuture<Account> accountFuture =
CompletableFuture.supplyAsync(() -> accountClient.load(accountId), ioExecutor)
    .orTimeout(800, TimeUnit.MILLISECONDS);

CompletableFuture<CreditProfile> creditFuture =
CompletableFuture.supplyAsync(() -> creditClient.load(customerId), ioExecutor)
    .orTimeout(800, TimeUnit.MILLISECONDS);

return accountFuture.thenCombine(creditFuture, BillingView::new)
    .handle((view, error) -> {
        if (error != null) throw mapDependencyFailure(error);
        return view;
});
```

**Likely follow-up questions:**

- What is the difference between thenApply and thenCompose?
- Does cancelling a CompletableFuture always stop the underlying I/O?
- How do you carry MDC or security context to another executor?

> **Senior signal:** Mention explicit executors, timeouts, context propagation, cancellation limitations, and cross-system consistency.

## When would you use virtual threads, and what problems do they not solve?

Virtual threads are useful for high-throughput workloads that spend most of their time waiting on blocking I/O. They let code keep the straightforward thread-per-request style without allocating one operating-system thread per task.

They do not make CPU work faster and do not create unlimited downstream capacity. I still bound database connections, external calls, queue consumers, and memory. I avoid using ThreadLocal as an unbounded per-thread cache because a system can create many virtual threads. I monitor pinning caused by long or frequent blocking while holding a monitor or entering native code, and I test the libraries used by the service.

For deadlock prevention, virtual and platform threads follow the same principles: consistent lock order, minimal lock scope, time-bounded lock acquisition where appropriate, no remote calls while holding locks, and thread-dump analysis. For cancellation, I preserve interruption and do not swallow InterruptedException.

**Likely follow-up questions:**

- What is virtual-thread pinning?
- Should a virtual-thread executor have a fixed pool size?
- Why must JDBC pool size still be bounded?

> **Senior signal:** Say that virtual threads improve scalability of blocking code, not the capacity of scarce dependencies.

SECTION 03 \| QUESTIONS 16-26

**In more depth:**

Virtual threads are lightweight Java threads scheduled by the runtime. They make thread-per-task or thread-per-request code scale to much higher concurrency when tasks spend most of their time blocked on supported I/O. They improve throughput and code simplicity; they do not make CPU-bound work execute faster.

Do not pool virtual threads to limit concurrency. Create one per task and use semaphores or downstream bulkheads to protect scarce resources. Watch for long CPU-bound tasks, native calls, and pinning situations that can hold a carrier thread. ThreadLocal-heavy designs may also become expensive when thread counts are very high.

```java
try (ExecutorService executor =
    Executors.newVirtualThreadPerTaskExecutor()) {
    List<Future<Response>> futures = requests.stream()
        .map(req -> executor.submit(() -> client.call(req)))
        .toList();
}
```

> **Senior signal:** Explain resource limits independently from thread limits and monitor carrier pinning, downstream concurrency, latency, and memory.

> **Common trap:** Claiming virtual threads remove the need for timeouts, connection pools, backpressure, or synchronization.

## Thread, Runnable, or Callable: what is the correct abstraction for application work?

Thread is the execution mechanism. Runnable represents work with no return value and no checked exception in its signature. Callable\<V\> returns a value and may throw an exception. Application code should normally submit tasks to an ExecutorService rather than construct and manage platform threads directly.

Separating tasks from threads lets the executor control queueing, concurrency, naming, lifecycle, instrumentation, and rejection. A Thread instance can be started only once. Calling run() directly is an ordinary method call and does not start concurrent execution.

```java
try (ExecutorService pool = Executors.newFixedThreadPool(8)) {
    Future<Report> future = pool.submit(() -> reportService.generate(id));
    Report report = future.get(2, TimeUnit.SECONDS);
}
```

> **Senior signal:** Discuss task ownership, executor lifecycle, thread naming, uncaught failures, and why framework-managed pools should not be shut down by arbitrary components.

> **Common trap:** Extending Thread for every task or calling run() and believing a new thread was created.

## How should interruption and cooperative cancellation be handled?

Interrupting a thread sets its interrupt status and causes certain blocking operations to throw InterruptedException. It is a cooperative request, not a forced kill. A task should stop at safe points, clean up owned resources, and either propagate InterruptedException or restore the flag with Thread.currentThread().interrupt() when it cannot rethrow.

Cancellation must be part of the API contract. Define what happens to partial work, transactions, locks, and downstream calls. Some operations are not interruptible, so also use timeouts, bounded I/O, and idempotent compensation where needed.

```java
try {
    while (!Thread.currentThread().isInterrupted()) {
        process(queue.take());
    }
} catch (InterruptedException ex) {
    Thread.currentThread().interrupt();
    // exit after cleanup
}
```

> **Senior signal:** Explain who owns cancellation, how partial effects are contained, and why swallowing InterruptedException can prevent graceful shutdown.

> **Common trap:** Catching InterruptedException and continuing without restoring the interrupt status.

## How do you size and configure an ExecutorService for CPU-bound and I/O-bound tasks?

CPU-bound pools are usually near the number of available processors, adjusted for runtime contention. I/O-bound workloads may use more concurrent tasks because many wait, but the real limits are downstream capacity, memory per task, connection pools, and latency objectives. A sizing formula is only a starting hypothesis that must be load-tested.

Prefer a bounded queue and an explicit rejection policy. An unbounded queue can hide overload until latency and memory explode; an unbounded thread count can exhaust native memory and downstream systems. Expose active count, queue depth, task latency, rejection count, and saturation metrics.

```java
ThreadPoolExecutor executor = new ThreadPoolExecutor(
    8, 16,
    30, TimeUnit.SECONDS,
    new ArrayBlockingQueue<>(500),
    new NamedThreadFactory("pricing"),
    new ThreadPoolExecutor.CallerRunsPolicy());
```

> **Senior signal:** Tie pool size to downstream bulkheads and Little's Law; describe what CallerRunsPolicy means for request latency and backpressure.

> **Common trap:** Using Executors.newCachedThreadPool for unbounded external work or copying a CPU-count formula without measuring wait time.

## Future versus CompletableFuture: what changes?

Future represents a pending result that can be queried, cancelled, or waited for, but composition usually requires blocking. CompletableFuture is both a Future and a CompletionStage; it supports dependent stages, combining results, asynchronous execution, explicit completion, and structured error handling.

Non-Async continuation methods may execute on the thread that completes the previous stage. Async variants use the common pool unless an executor is supplied. For backend services, pass an owned executor so blocking work, CPU work, and request context are controlled.

> **Senior signal:** Explain execution-thread selection and distinguish non-blocking composition from simply moving a blocking call into another pool.

> **Common trap:** Calling join immediately after creating each CompletableFuture, which serializes the workflow.

## Explain thenApply, thenCompose, thenCombine, allOf, and anyOf.

thenApply transforms one completed value. thenCompose flattens an asynchronous function returning another CompletionStage, analogous to flatMap. thenCombine joins two independent stages and combines their values. allOf completes when all supplied stages complete but returns Void, so results must be gathered from the original stages. anyOf completes with the first completed result, including exceptional completion.

Start independent operations before combining them. Preserve deadlines across the entire graph rather than giving each call a full fresh timeout. Also decide whether one failure should cancel siblings or whether partial results are valid.

```java
CompletableFuture<Customer> customer = loadCustomer(id);
CompletableFuture<List<Order>> orders = loadOrders(id);

CompletableFuture<CustomerSummary> summary = customer.thenCombine(
    orders, CustomerSummary::new);

CompletableFuture<Receipt> receipt = summary.thenCompose(
    paymentService::chargeAsync);
```

> **Senior signal:** Draw the dependency graph, identify which calls can run in parallel, and define cancellation and partial-failure semantics.

> **Common trap:** Using thenApply when the function already returns CompletableFuture, creating nested futures.

## How do you handle exceptions, timeouts, and cancellation in CompletableFuture pipelines?

exceptionally recovers from failure with another value, handle observes success or failure and returns a new value, and whenComplete performs a side effect while preserving the original outcome unless it throws. CompletionException often wraps the underlying cause. orTimeout completes exceptionally after a duration; completeOnTimeout supplies a fallback value.

Timeout completion does not guarantee that the underlying remote operation stops. Propagate a real deadline to clients, configure connect/read timeouts, and cancel or abandon work safely. Avoid default fallbacks that turn dependency failure into silent stale or incorrect data.

```java
return service.callAsync(request)
    .orTimeout(800, TimeUnit.MILLISECONDS)
    .whenComplete((value, error) -> metrics.record(error))
    .exceptionally(error -> fallbackFor(classify(error)));
```

> **Senior signal:** Distinguish observation from recovery, preserve root causes, and explain whether the fallback is semantically safe and measurable.

> **Common trap:** Using exceptionally to return null for every failure or assuming a timeout kills the remote request.

## What guarantees does synchronized provide?

synchronized provides mutual exclusion for a monitor and establishes memory-visibility guarantees. Entering a monitor happens after the previous successful exit of the same monitor, so writes before unlock become visible to the next lock holder. Instance synchronized methods lock this; static synchronized methods lock the Class object.

Locks are reentrant, meaning a thread holding a monitor can acquire it again. Keep critical sections small but complete, protect every access to the invariant with the same lock, and avoid calling slow or untrusted external code while holding it.

```java
final class Inventory {
    private final Object lock = new Object();
    private int available;

    boolean reserve(int units) {
        synchronized (lock) {
            if (available < units) return false;
            available -= units;
            return true;
        }
    }
}
```

> **Senior signal:** Name the protected invariant and lock object; discuss contention, lock scope, safe publication, and visibility.

> **Common trap:** Synchronizing writes but reading the same state without the lock or volatile semantics.

## When do ReentrantLock, ReadWriteLock, or StampedLock improve on synchronized?

ReentrantLock adds timed and interruptible acquisition, fairness options, multiple Condition objects, and explicit lock polling. It requires unlock in finally. ReadWriteLock can allow multiple readers, but it helps only when reads are long and frequent enough to offset coordination overhead and write contention.

StampedLock provides write, read, and optimistic-read modes but is not reentrant and is easier to misuse. Optimistic reads must be validated and may need to fall back to a read lock. Use these tools for demonstrated requirements, not as automatic performance upgrades.

```sql
  lock.lockInterruptibly();
  try {
updateInvariant();
  } finally {
  lock.unlock();
  }
```

> **Senior signal:** Explain fairness trade-offs, interruptibility, lock upgrade problems, and benchmark under the real read/write mix.

> **Common trap:** Forgetting unlock in finally or assuming a read-write lock is faster for tiny critical sections.

## What does volatile guarantee, and what does it not guarantee?

A write to a volatile variable happens-before a subsequent read of that same variable. Volatile provides visibility and ordering around the access; reads and writes of the variable are atomic. It is suitable for status flags, immutable snapshot references, and some single-writer state machines.

Volatile does not make compound actions such as count++ atomic because that is a read-modify-write sequence. It also does not protect invariants spanning multiple variables unless a protocol establishes one atomic publication point.

```java
private volatile Config current = Config.empty();

void reload(Config next) {
    current = next; // safely publishes an immutable snapshot
}

Config currentConfig() {
    return current;
}
```

> **Senior signal:** State the exact invariant and whether one volatile reference publishes a complete immutable state transition.

> **Common trap:** Declaring every shared field volatile or using volatile int with ++ and expecting atomic increments.

## How do CAS, atomic classes, LongAdder, and the ABA problem relate?

Compare-and-set updates a value only if it still equals an expected value, enabling lock-free algorithms and atomic classes. AtomicInteger and AtomicReference support individual atomic state transitions. LongAdder spreads contention across cells and is excellent for high-update metrics, but sum is not an atomic snapshot and it is not a replacement for a transactional counter.

ABA means a value changes from A to B and back to A, so a CAS sees A and cannot detect the intervening change. Versioned references, AtomicStampedReference, or a different algorithm can address it when the transition history matters.

```java
AtomicReference<State> state = new AtomicReference<>(State.NEW);
boolean started = state.compareAndSet(State.NEW, State.RUNNING);

LongAdder requests = new LongAdder();
requests.increment();
```

> **Senior signal:** Explain progress guarantees, contention, retries, and why lock-free does not mean wait-free or automatically faster.

> **Common trap:** Using LongAdder where an exact read-modify-write business balance is required.

## What is happens-before, and which relationships should you remember?

Happens-before is the ordering relation that guarantees visibility and constrains legal observations between actions. Program order applies within one thread. A monitor unlock happens-before a later lock of the same monitor. A volatile write happens-before a later read of that variable. Thread.start publishes prior actions to the started thread, and successful Thread.join makes the terminated thread's actions visible to the joining thread.

Executor submission, Future completion, concurrent collection operations, and other library contracts also define visibility. Without a happens-before path, a data race permits stale or surprising observations even if the code seems to work in testing.

> **Senior signal:** Build a concrete visibility chain from producer writes to consumer reads rather than saying the CPU cache will eventually synchronize.

> **Common trap:** Equating happens-before with wall-clock order or assuming sleep creates a memory barrier.

## Differentiate race condition, data race, deadlock, livelock, and starvation.

A race condition is any outcome that depends incorrectly on timing. A data race is concurrent conflicting access to the same variable without an ordering guarantee, with at least one write. Deadlock is a cycle of threads waiting permanently for resources. Livelock means threads keep reacting and changing state but make no progress. Starvation means a thread waits indefinitely because resources or scheduling repeatedly favor others.

The remedies differ: atomic protocols for data races, global lock ordering for deadlocks, randomized backoff or reduced politeness for livelock, and fairness or work partitioning for starvation. Thread dumps help diagnose blocked states, but application-level progress metrics are needed for livelock and starvation.

> **Senior signal:** Name the progress property violated and show how the monitoring signal differs for blocked versus spinning systems.

> **Common trap:** Calling every concurrency bug a deadlock or expecting volatile to fix a multi-variable race.

## How do you prevent and diagnose deadlocks?

Prevent deadlocks by enforcing a global lock acquisition order, avoiding nested locks, keeping lock scope narrow, using tryLock with bounded waiting when appropriate, and avoiding callbacks or remote calls under locks. Design ownership so one component controls each mutable resource.

For diagnosis, capture multiple thread dumps with jcmd Thread.print -l or equivalent tools. Look for a cycle of blocked threads and monitor owners, correlate it with lock-order paths in code, and inspect whether pool starvation or database locks create a distributed form of deadlock.

```java
static void transfer(Account a, Account b, Money amount) {
    Account first = a.id().compareTo(b.id()) < 0 ? a : b;
    Account second = first == a ? b : a;
    synchronized (first) {
        synchronized (second) {
            a.debit(amount);
            b.credit(amount);
        }
    }
}
```

> **Senior signal:** Include database, connection-pool, and executor dependencies in the resource graph, not only Java monitors.

> **Common trap:** Fixing one observed lock order without establishing and documenting a system-wide rule.

## What are ThreadLocal and InheritableThreadLocal risks in pooled or asynchronous systems?

ThreadLocal associates a value with a thread and can simplify request context or reusable buffers, but thread-pool workers outlive requests. Failing to remove a value can leak memory, credentials, tenant context, or trace data into later tasks. Always scope and clean up in finally, preferably behind framework-managed context propagation.

InheritableThreadLocal copies values only when a child thread is created, which does not match pooled thread reuse. CompletableFuture and reactive pipelines may execute on different threads, so implicit context can disappear or become incorrect. Pass explicit context or use supported propagation mechanisms.

```java
try {
    RequestContextHolder.set(context);
    handle(request);
} finally {
    RequestContextHolder.clear();
}
```

> **Senior signal:** Discuss class-loader retention through ThreadLocal values and how context behaves across executors and virtual threads.

> **Common trap:** Storing security context in a ThreadLocal without guaranteed cleanup or assuming it automatically follows async stages.

## When do you use CountDownLatch, CyclicBarrier, Phaser, Semaphore, and BlockingQueue?

CountDownLatch lets threads wait for a one-time count to reach zero. CyclicBarrier lets a fixed set meet repeatedly at phases. Phaser supports dynamic registration and multiple phases. Semaphore limits concurrent access to a resource. BlockingQueue coordinates producers and consumers with blocking put/take and can impose a capacity boundary.

Select the primitive that directly represents the coordination rule. A bounded BlockingQueue is both a data channel and a backpressure mechanism. Ensure shutdown is designed with interruption, poison messages, queue draining, or executor termination rather than leaving consumers blocked forever.

At the monitor level, wait releases the owned monitor and must always be used in a while loop that rechecks the condition predicate; notify or notifyAll only signals waiters and does not itself transfer state. Prefer the higher-level primitive when it directly models the workflow.

> **Senior signal:** Explain capacity, timeout, fairness, cancellation, and what happens during partial failure or shutdown.

> **Common trap:** Using sleep-based polling or an unbounded queue because it avoids rejection handling.
