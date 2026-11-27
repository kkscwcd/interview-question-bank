---
title: Multithreading
order: 5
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

<!-- source: core java interview que...docx -->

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

<!-- source: core java interview que...docx -->

They are as follows:

Running: The state that all thread aspire to be  
Various waiting states : Waiting, Sleeping, Suspended and Bloacked  
Ready : Waiting only for the CPU  
Dead : All done

## What is Thread priority

<!-- source: core java interview que...docx -->

Every thread has a priority, the higher priorit thread gets preference over the lower priority thread by the thread scheduler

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
