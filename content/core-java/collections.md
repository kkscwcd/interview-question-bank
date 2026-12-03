---
title: Collections
order: 4
---

## What is difference between ArrayList and vector?

<!-- source: Collections .docx; Collections 2.docx; core java interview que...docx; MyCoreJavaQuestion.doc -->

1\) Synchronization - ArrayList is not thread-safe whereas Vector is thread-safe. In Vector class each method like add(), get(int i) is surrounded with a synchronized block and thus making Vector class thread-safe.

2\) Data growth - Internally, both the ArrayList and Vector hold onto their contents using an Array. When an element is inserted into an ArrayList or a Vector, the object will need to expand its internal array if it runs out of room. A Vector defaults to doubling the size of its array, while the ArrayList increases its array size by 50 percent.

**Another way to put it:**

Vector is synchronized, ArrayList is not. Vector is having a constructor to specify the incremental capacity. But ArrayList don't have. By default Vector grows by 100% but ArrayList grows by 50% only.

## How can Arraylist be synchronized without using Vector?

<!-- source: Collections .docx; Collections 2.docx -->

Arraylist can be synchronized using:

```java
Collection.synchronizedList(List list)
```

Other collections can be synchronized:

```java
Collection.synchronizedMap(Map map)
Collection.synchronizedCollection(Collection c)
```

## If an Employee class is present and its objects are added in an arrayList. Now I want the list to be sorted on the basis of the employeeID of Employee class. What are the steps?

<!-- source: Collections .docx; Collections 2.docx -->

1) Implement Comparable interface for the Employee class and override the compareTo(Object obj) method in which compare the employeeID

2\) Now call Collections.sort() method and pass list as an argument.

*Now consider that Employee class is a jar file.*

1\) Since Comparable interface cannot be implemented, create Comparator and override the compare(Object obj, Object obj1) method .

2\) Call Collections.sort() on the list and pass comparator as an argument.

## What is difference between HashMap and HashTable?

<!-- source: Collections .docx; Collections 2.docx; core java interview que...docx; MyCoreJavaQuestion.doc -->

Both collections implements Map. Both collections store value as key-value pairs. The key differences between the two are

1\. Hashmap is not synchronized in nature but hshtable is.

2\. Another difference is that iterator in the HashMap is fail-safe while the enumerator for the Hashtable isn't.  
**Fail-safe** - “if the Hashtable is structurally modified at any time after the iterator is created, in any way except through the iterator's own remove method, the iterator will throw a ConcurrentModificationException”?

3\. HashMap permits null values and only one null key, while Hashtable doesn't allow key or value as null.

## What are the classes implementing List interface?

<!-- source: Collections .docx; Collections 2.docx -->

There are three classes that implement List interface:

1) **ArrayList** : It is a resizable array implementation. The size of the ArrayList can be increased dynamically also operations like add,remove and get can be formed once the object is created. It also ensures that the data is retrieved in the manner it was stored. The ArrayList is not thread-safe.

2) **Vector**: It is thread-safe implementation of ArrayList. The methods are wrapped around a synchronized block.

3) **LinkedList**: the LinkedList also implements Queue interface and provide FIFO(First In First Out) operation for add operation. It is faster if than ArrayList if it performs insertion and deletion of elements from the middle of a list.

## Which all classes implement Set interface?

<!-- source: Collections .docx; Collections 2.docx -->

A Set is a collection that contains no duplicate elements. More formally, sets contain no pair of elements e1 and e2 such that e1.equals(e2), and at most one null element. **HashSet,SortedSet and TreeSet** are the commnly used class which implements Set interface.

**SortedSet** - It is an interface which extends Set. A the name suggest , the interface allows the data to be iterated in the ascending order or sorted on the basis of Comparator or Comparable interface. All elements inserted into the interface must implement Comparable or Comparator interface.

**TreeSet** - It is the implementation of SortedSet interface.This implementation provides guaranteed log(n) time cost for the basic operations (add, remove and contains). The class is not synchronized.

**HashSet:** This class implements the Set interface, backed by a hash table (actually a HashMap instance). It makes no guarantees as to the iteration order of the set; in particular, it does not guarantee that the order will remain constant over time. This class permits the null element. This class offers constant time performance for the basic operations (add, remove, contains and size), assuming the hash function disperses the elements properly among the buckets

## What is difference between List and a Set?

<!-- source: Collections .docx; Collections 2.docx -->

1) List can contain duplicate values but Set doesnt allow. Set allows only to unique elements.  
2) List allows retrieval of data to be in same order in the way it is inserted but Set doesnt ensures the sequence in which data can be retrieved.(Except HashSet)

## What is difference between Arrays and ArrayList?

<!-- source: Collections .docx; Collections 2.docx -->

Arrays are created of fix size whereas ArrayList is of not fix size. It means that once array is declared as :

1.  int \[\] intArray= new int\[6\];

2.  intArray\[7\]   // will give ArraysOutOfBoundException.

Also the size of array cannot be incremented or decremented. But with arrayList the size is variable.

2.  Once the array is created elements cannot be added or deleted from it. But with ArrayList the elements can be added and deleted at runtime.

```java
List list = new ArrayList();
list.add(1);
list.add(3);
```

list.remove(0) // will remove the element from the 1st location.

3.  ArrayList is one dimensional but array can be multidimensional.

```java
int[][][] intArray= new int[3][2][1];   // 3 dimensional array
```

4.  To create an array the size should be known or initalized to some value. If not initialized carefully there could me memory wastage. But arrayList is all about dynamic creation and there is no wastage of memory.

## When to use ArrayList or LinkedList?

<!-- source: Collections .docx; Collections 2.docx -->

Adding new elements is pretty fast for either type of list. For the ArrayList, doing  random lookup using "get" is fast, but for LinkedList, it's slow. It's slow because there's no efficient way to index into the middle of a linked list. When removing elements, using ArrayList is slow. This is because all remaining elements in the underlying array of Object instances must be shifted down for each remove operation. But here LinkedList is fast, because deletion can be done simply by changing a couple of links. So an ArrayList works best for cases where you're doing random access on the list, and a LinkedList works better if you're doing a lot of editing in the middle of the list.

Source : Read More - from java.sun

**In more depth:**

ArrayList stores references in a contiguous array. Random access is O(1), appending is amortized O(1), and insertion or removal in the middle shifts elements. Its locality and low per-element overhead usually make it faster for iteration and general-purpose lists.

LinkedList stores a node per element with previous and next references. Index access is O(n), node allocation increases memory and GC pressure, and poor locality hurts CPU caches. It is useful mainly when code already has a list iterator positioned at the insertion point or needs deque operations; even then ArrayDeque is often better.

> **Senior signal:** Discuss Big-O together with cache locality, allocation rate, and the actual access pattern measured by a benchmark.

> **Common trap:** Choosing LinkedList because inserts are O(1) while ignoring the O(n) traversal needed to reach the position.

## Consider a scenario. If an ArrayList has to be iterate to read data only, what are the possible ways and which is the fastest?

<!-- source: Collections .docx; Collections 2.docx -->

It can be done in two ways, using for loop or using iterator of ArrayList. The first option is faster than using iterator. Because value stored in arraylist is indexed access. So while accessing the value is accessed directly as per the index.

## Now another question with respect to above question is if accessing through iterator is slow then why do we need it and when to use it.

<!-- source: Collections .docx; Collections 2.docx -->

For loop does not allow the updation in the array(add or remove operation) inside the loop whereas Iterator does. Also Iterator can be used where there is no clue what type of collections will be used because all collections have iterator.

## Which design pattern Iterator follows?

<!-- source: Collections .docx; Collections 2.docx -->

It follows Iterator design pattern. Iterator Pattern is a type of behavioral pattern. The Iterator pattern is one, which allows you to navigate through a collection of data using a common interface without knowing about the underlying implementation. Iterator should be implemented as an interface. This allows the user to implement it anyway its easier for him/her to return data. The benefits of Iterator are about their strength to provide a common interface for iterating through collections without bothering about underlying implementation.

Example of Iteration design pattern - Enumeration The class java.util.Enumeration is an example of the Iterator pattern. It represents and abstract means of iterating over a collection of elements in some sequential order without the client having to know the representation of the collection being iterated over. It can be used to provide a uniform interface for traversing collections of all kinds.

## Is it better to have a HashMap with large number of records or n number of small hashMaps?

<!-- source: Collections .docx -->

It depends on the different scenario one is working on:  
1) If the objects in the hashMap are same then there is no point in having different hashmap as the traverse time in a hashmap is invariant to the size of the Map.  
2) If the objects are of different type like one of Person class , other of Animal class etc then also one can have single hashmap but different hashmap would score over it as it would have better readability.

## Why is it preferred to declare: List<String> list = new ArrayList<String>(); instead of ArrayList<String> = new ArrayList<String>();

<!-- source: Collections .docx -->

It is preferred because:

1.  If later on code needs to be changed from ArrayList to Vector then only at the declaration place we can do that.

2.  The most important one – If a function is declared such that it takes list. E.g void showDetails(List list);  
    When the parameter is declared as List to the function it can be called by passing any subclass of List like ArrayList,Vector,LinkedList making the function more flexible

## What is difference between iterator access and index access?

<!-- source: Collections .docx -->

Index based access allow access of the element directly on the basis of index. The cursor of the datastructure can directly goto the 'n' location and get the element. It doesnot traverse through n-1 elements.

In Iterator based access, the cursor has to traverse through each element to get the desired element.So to reach the 'n'th element it need to traverse through n-1 elements.

Insertion,updation or deletion will be faster for iterator based access if the operations are performed on elements present in between the datastructure.

Insertion,updation or deletion will be faster for index based access if the operations are performed on elements present at last of the datastructure.

Traversal or search in index based datastructure is faster.

ArrayList is index access and LinkedList is iterator access.

## How to sort list in reverse order?

<!-- source: Collections .docx -->

To sort the elements of the List in the reverse natural order of the strings, get a reverse Comparator from the Collections class with reverseOrder(). Then, pass the reverse Comparator to the sort() method.

```java
List list = new ArrayList();
Comparator comp = Collections.reverseOrder();
```

Collections.sort(list, comp)

## Can a null element added to a Treeset or HashSet?

<!-- source: Collections .docx -->

A null element can be added only if the set contains one element because when a second element is added then as per set defination a check is made to check duplicate value and comparison with null element will throw NullPointerException.  
HashSet is based on hashMap and can contain null element.

## How to sort list of strings - case insensitive?

<!-- source: Collections .docx -->

```java
using Collections.sort(list, String.CASE_INSENSITIVE_ORDER);
```

## How to make a List (ArrayList,Vector,LinkedList) read only?

<!-- source: Collections .docx -->

A list implemenation can be made read only using **Collections.unmodifiableList(list)**. This method returns a new list. If a user tries to perform add operation on the new list; UnSupportedOperationException is thrown.

## What is ConcurrentHashMap?

<!-- source: Collections .docx -->

A concurrentHashMap is thread-safe implementation of Map interface. In this class put and remove method are synchronized but not get method. This class is different from Hashtable in terms of locking; it means that hashtable use object level lock but this class uses bucket level lock thus having better performance.

## Which is faster to iterate LinkedHashSet or LinkedList?

<!-- source: Collections .docx -->

LinkedList.

## Which data structure HashSet implements

<!-- source: Collections .docx -->

HashSet implements hashmap internally to store the data. The data passed to hashset is stored as key in hashmap with null as value.

## Arrange in the order of speed - HashMap,HashTable, Collections.synchronizedMap,concurrentHashmap

<!-- source: Collections .docx -->

HashMap is fastest, ConcurrentHashMap,Collections.synchronizedMap,HashTable.

## What is identityHashMap?

<!-- source: Collections .docx -->

The IdentityHashMap uses == for equality checking instead of equals(). This can be used for both performance reasons, if you know that two different elements will never be equals and for preventing spoofing, where an object tries to imitate another.

## What is WeakHashMap?

<!-- source: Collections .docx -->

A hashtable-based Map implementation with weak keys. An entry in a WeakHashMap will automatically be removed when its key is no longer in ordinary use. More precisely, the presence of a mapping for a given key will not prevent the key from being discarded by the garbage collector, that is, made finalizable, finalized, and then reclaimed. When a key has been discarded its entry is effectively removed from the map, so this class behaves somewhat differently than other Map implementations.

## What is an immutable class?

<!-- source: Collections .docx; Immutable.docx -->

Immutable class is a class which once created, it’s contents can not be changed. Immutable objects are the objects whose state can not be changed once constructed. e.g. String class

**In more depth:**

Make the class final or otherwise prevent unsafe subclassing, keep fields private and final, validate all invariants during construction, expose no mutators, and never leak a mutable internal object. Take defensive copies of mutable input and return immutable views or fresh copies. Ensure construction does not publish this before all final fields are assigned.

Immutability is transitive only when referenced objects are also immutable or isolated. List.copyOf creates an unmodifiable snapshot of the list structure, but it does not deep-copy mutable elements. Decide and document whether the value object owns a deep graph or only its direct container.

```java
public final class CustomerSnapshot {
    private final String id;
    private final List<String> tags;

    public CustomerSnapshot(String id, List<String> tags) {
        this.id = Objects.requireNonNull(id);
        this.tags = List.copyOf(tags);
    }

    public String id() { return id; }
    public List<String> tags() { return tags; }
}
```

> **Senior signal:** State the ownership policy for nested mutable values and explain why immutable objects simplify caching, sharing, and concurrency.

> **Common trap:** Adding final to fields while returning a mutable list or Date reference directly.

## How to create an immutable class?

<!-- source: Collections .docx; Immutable.docx -->

To create an immutable class following steps should be followed:

1.  Create a final class.

2.  Set the values of properties using constructor only.

3.  Make the properties of the class final and private

4.  Do not provide any setters for these properties.

5.  If the instance fields include references to mutable objects, don't allow those objects to be changed:

    1.  Don't provide methods that modify the mutable objects.

    2.  Don't share references to the mutable objects. Never store references to external, mutable objects passed to the constructor; if necessary, create copies, and store references to the copies. Similarly, create copies of your internal mutable objects when necessary to avoid returning the originals in your methods.

E.g.

```java
public final class FinalPersonClass {
      private final String name;
      private final int age;
      public FinalPersonClass(final String name, final int age) {
            super();
            this.name = name;
            this.age = age;
      }
      public int getAge() {
            return age;
      }
      public String getName() {
            return name;
      }
}
```

## Immutable objects are automatically thread-safe –true/false?

<!-- source: Collections .docx; Immutable.docx -->

True. Since the state of the immutable objects can not be changed once they are created they are automatically synchronized/thread-safe.

## Which classes in java are immutable?

<!-- source: Collections .docx; Immutable.docx -->

All wrapper classes in java.lang are immutable –  
String, Integer, Boolean, Character, Byte, Short, Long, Float, Double, BigDecimal, BigInteger

## What are the advantages of immutability?

<!-- source: Collections .docx; Immutable.docx -->

The advantages are:  
1) Immutable objects are automatically thread-safe, the overhead caused due to use of synchronisation is avoided.  
2) Once created the state of the immutable object can not be changed so there is no possibility of them getting into an inconsistent state.  
3) The references to the immutable objects can be easily shared or cached without having to copy or clone them as there state can not be changed ever after construction.  
4) The best use of the immutable objects is as the keys of a map.

## What is Association?

<!-- source: Collections .docx; OOPS Concept.docx -->

Association **is a** relationship between two classes. In this relationship the object of one instance perform an action on behalf of the other class. The typical behaviour can be invoking the method of other class and using the member of the other class.

```java
public class MyMainClass{
public void init(){
new OtherClass.init();
}
}
```

## What is Aggregation?

<!-- source: Collections .docx -->

Aggregation **has a** relationship between two classes. In this relationship the object of one class is a member of the other class. Aggregation always insists for a direction.

```java
public class MyMainClass{
OtherClass otherClassObj = new OtherClass();
}
```

## What is Composition?

<!-- source: Collections .docx; OOPS Concept.docx -->

Composition is a special type of aggregation relationship with a difference that its the compulsion for the **OtherClass** object (in previous example) to exist for the existence of **MyMainClass**.

## What is Serialization?

<!-- source: Collections .docx; Serialization.docx; core java interview que...docx; MyCoreJavaQuestion.doc -->

Serializable is a marker interface. When an object has to be transferred over a network ( typically through rmi or EJB) or persist the state of an object to a file, the object Class needs to implement Serializable interface. Implementing this interface will allow the object converted into bytestream and transfer over a network.

**Another way to put it:**

Serialization is the process of writing complete state of java object into output stream, that stream can be file or byte array or stream associated with TCP/IP socket.

**Another way to put it:**

Serialization is the process of saving the state of an object in to disk in form of  bytes.So it can be recreated with the same state in later some point of the program

## What is use of serialVersionUID?

<!-- source: Collections .docx; Serialization.docx -->

During object serialization, the default Java serialization mechanism writes the metadata about the object, which includes the class name, field names and types, and superclass. This class definition is stored as a part of the serialized object. This stored metadata enables the deserialization process to reconstitute the objects and map the stream data into the class attributes with the appropriate type  
Everytime an object is serialized the java serialization mechanism automatically computes a hash value. ObjectStreamClass's *computeSerialVersionUID*() method passes the class name, sorted member names, modifiers, and interfaces to the secure hash algorithm (SHA), which returns a hash value.The serialVersionUID is also called *suid*.  
So when the serilaize object is retrieved , the JVM first evaluates the *suid* of the serialized class and compares the *suid* value with the one of the object. If the suid values match then the object is said to be compatible with the class and hence it is de-serialized. If not *InvalidClassException* exception is thrown.

Changes to a serializable class can be compatible or incompatible. Following is the list of changes which are compatible:

- Add fields

- Change a field from static to non-static

- Change a field from transient to non-transient

- Add classes to the object tree

List of incompatible changes:

- Delete fields

- Change class hierarchy

- Change non-static to static

- Change non-transient to transient

- Change type of a primitive field

So, if no suid is present , inspite of making compatible changes, jvm generates new *suid* thus resulting in an exception if prior release version object is used .  
The only way to get rid of the exception is to recompile and deploy the application again.

If we explicitly metion the suid using the statement:

```java
private final static long serialVersionUID = <integer value>
```

then if any of the metioned compatible changes are made the class need not to be recompiled. But for incompatible changes there is no other way than to compile again.

## What is the need of Serialization?

<!-- source: Collections .docx; Serialization.docx -->

The serialization is used :-

- To send state of one or more object’s state over the network through a socket.

- To save the state of an object in a file.

- An object’s state needs to be manipulated as a stream of bytes.

## Other than Serialization what are the different approach to make object Serializable?

<!-- source: Collections .docx; Serialization.docx -->

Besides the Serializable interface, at least three alternate approaches can serialize Java objects:

1)For object serialization, instead of implementing the Serializable interface, a developer can implement the Externalizable interface, which extends Serializable. By implementing Externalizable, a developer is responsible for implementing the writeExternal() and readExternal() methods. As a result, a developer has sole control over reading and writing the serialized objects.  
2)XML serialization is an often-used approach for data interchange. This approach lags runtime performance when compared with Java serialization, both in terms of the size of the object and the processing time. With a speedier XML parser, the performance gap with respect to the processing time narrows. Nonetheless, XML serialization provides a more malleable solution when faced with changes in the serializable object.  
3)Finally, consider a "roll-your-own" serialization approach. You can write an object's content directly via either the ObjectOutputStream or the DataOutputStream. While this approach is more involved in its initial implementation, it offers the greatest flexibility and extensibility. In addition, this approach provides a performance advantage over Java serialization.

## Do we need to implement any method of Serializable interface to make an object serializable?

<!-- source: Collections .docx; Serialization.docx -->

No. Serializable is a Marker Interface. It does not have any methods.

## What happens if the object to be serialized includes the references to other serializable objects?

<!-- source: Collections .docx; Serialization.docx -->

If the object to be serialized includes the references to other objects whose class implements serializable then all those object’s state also will be saved as the part of the serialized state of the object in question. The whole object graph of the object to be serialized will be saved during serialization automatically provided all the objects included in the object’s graph are serializable.

## What is a Thread?

<!-- source: Collections .docx; Thread.docx -->

In Java, "thread" means two different things:

- An instance of class java.lang.Thread.

- A thread of execution.

An instance of Thread is just…an object. Like any other object in Java, it has variables and methods, and lives and dies on the heap. But a thread of execution is an individual process (a "lightweight" process) that has its own call stack. In Java, there is one thread per call stack—or, to think of it in reverse, one call stack per thread. Even if you don't create any new threads in your program, threads are back there running.

The main() method, that starts the whole ball rolling, runs in one thread, called (surprisingly) the main thread. If you looked at the main call stack (and you can, any time you get a stack trace from something that happens after main begins, but not within another thread), you'd see that main() is the first method on the stack— the method at the bottom. But as soon as you create a new thread, a new stack materializes and methods called from that thread run in a call stack that's separate from the main() call stack.

## What is difference between thread and process?

<!-- source: Collections .docx; Thread.docx; core java interview que...docx; MyCoreJavaQuestion.doc -->

Differences between threads and processes are:-**  
1. Threads share the address space of the process that  created it; processes have their own address.

2\. Threads have direct access to the data segment of its process; processes have their own copy of the data segment of the parent process.

3\. Threads can directly communicate with other threads of its process; processes must use interprocess communication to communicate with sibling processes.

4\. Threads have almost no overhead; processes have considerable overhead.

5\. New threads are easily created; new processes require duplication of the parent process.

6\. Threads can exercise considerable control over threads of the same process; processes can only exercise control over child processes.

7\. Changes to the main thread (cancellation, priority change, etc.) may affect the behavior of the other threads of the process; changes to the parent process do not affect child processes.

**Another way to put it:**

Threads run inside process and they share data.  
One process can have multiple threads, if the process is killed all the threads inside it are killed, they dont share data

**Another way to put it:**

A process runs in its own address space. No two processes share their address space. Threads will run in the same address space of the process that owns them.

## What are the advantages or usage of threads?

<!-- source: Collections .docx; Thread.docx -->

**Threads support concurrent operations. For example,  **  
• Multiple requests by a client on a server can be handled as an individual client thread.  
• Long computations or high-latency disk and network operations can be handled in the background without disturbing foreground computations or screen updates.

**Threads often result in simpler programs.  **  
• In sequential programming, updating multiple displays normally requires a big while-loop that performs small parts of each display update. Unfortunately, this loop basically simulates an operating system scheduler. In Java, each view can be assigned a thread to provide continuous updates.  
• Programs that need to respond to user-initiated events can set up service routines to handle the events without having to insert code in the main routine to look for these events.

**Threads provide a high degree of control.  **  
• Imagine launching a complex computation that occasionally takes longer than is satisfactory. A "watchdog" thread can be activated that will "kill" the computation if it becomes costly, perhaps in favor of an alternate, approximate solution. Note that sequential programs must muddy the computation with termination code, whereas, a Java program can use thread control to non-intrusively supervise any operation.

**Threaded applications exploit parallelism.  **  
• A computer with multiple CPUs can literally execute multiple threads on different functional units without having to simulating multi-tasking ("time sharing").  
• On some computers, one CPU handles the display while another handles computations or database accesses, thus, providing extremely fast user interface response times.

## What are the two ways of creating thread?

<!-- source: Collections .docx; Thread.docx -->

There are two ways to create a new thread.

1)**Extend the Thread class** and override the run() method in your class. Create an instance of the subclass and invoke the start() method on it, which will create a new thread of execution. e.g.

```java
public class NewThread extends Thread{
public void run(){
```

// the code that has to be executed in a separate new thread goes here

```java
}
public static void main(String [] args){
NewThread c = new NewThread();
c.start();
}
}
```

2)**Implements the Runnable interface.**The class will have to implement the run() method in the Runnable interface. Create an instance of this class. Pass the reference of this instance to the Thread constructor a new thread of execution will be created. e.g. class

```java
public class NewThread implements Runnable{
public void run(){
```

// the code that has to be executed in a separate new thread goes here

```java
}
public static void main(String [] args){
NewThread c = new NewThread();
Thread t = new Thread(c);
t.start();
}
}
```

## What are the different states of a thread's lifecycle?

<!-- source: Collections .docx; Thread.docx -->

The different states of threads are as follows:

1\) **New** – When a thread is instantiated it is in New state until the start() method is called on the thread instance. In this state the thread is not considered to be alive.

2) **Runnable** – The thread enters into this state after the start method is called in the thread instance. The thread may enter into the Runnable state from Running state. In this state the thread is considered to be alive.

3) **Running** – When the thread scheduler picks up the thread from the Runnable thread’s pool, the thread starts running and the thread is said to be in Running state.

4) **Waiting/Blocked/Sleeping** – In these states the thread is said to be alive but not runnable. The thread switches to this state because of reasons like wait method called or sleep method has been called on the running thread or thread might be waiting for some i/o resource so blocked. 5)      Dead – When the thread finishes its execution i.e. the run() method execution completes, it is said to be in dead state. A dead state can not be started again. If a start() method is invoked on a dead thread a runtime exception will occur.

## What is use of synchronized keyword?

<!-- source: Collections .docx; Thread.docx -->

synchronized keyword can be applied to static/non-static methods or a block of code. Only one thread at a time can access synchronized methods and if there are multiple threads trying to access the same method then other threads have to wait for the execution of method by one thread. Synchronized keyword provides a lock on the object and thus prevents race condition. E.g.

```java
public void synchronized method(){}
public void synchronized staticmethod(){}
public void myMethod(){
            synchronized (this){             // synchronized keyword on block of  code
            }
}
```

## What is the difference when the synchronized keyword is applied to a static method or to a non static method?

<!-- source: Collections .docx; Thread.docx -->

When a synch non static method is called a lock is obtained on the object. When a synch static method is called a lock is obtained on the class and not on the object. The lock on the object and the lock on the class don’t interfere with each other. It means, a thread accessing a synch non static method, then the other thread can access the synch static method at the same time but can’t access the synch non static method.

## What is a volatile keyword?

<!-- source: Collections .docx; Thread.docx -->

In general each thread has its own copy of variable, such that one thread is not concerned with the value of same variable in the other thread. But sometime this may not be the case. Consider a scenario in which the count variable is holding the number of times a method is called for a given class irrespective of any thread calling, in this case irrespective of thread access the count has to be increased so the count variable is declared as volatile. The copy of volatile variable is stored in the main memory, so every time a thread access the variable even for reading purpose the local copy is updated each time from the main memory. The volatile variable also have performance issues.

## What is the difference between yield() and sleep()?

<!-- source: Collections .docx; Thread.docx -->

yield() allows the current the thread to release its lock from the object and scheduler gives the lock of the object to the other thread with same priority.  
sleep() allows the thread to go to sleep state for x milliseconds. When a thread goes into sleep state it doesn’t release the lock.

## What is the difference between wait() and sleep()?

<!-- source: Collections .docx; Thread.docx -->

1\) wait() is a method of Object class. sleep() is a method of Object class.

2\) sleep() allows the thread to go to sleep state for x milliseconds. When a thread goes into sleep state it doesn’t release the lock. wait() allows thread to release the lock and goes to suspended state. The thread is only active when a notify() or notifAll() method is called for the same object.

## What is difference between notify() and notfiyAll()?

<!-- source: Collections .docx; Thread.docx -->

notify( ) wakes up the first thread that called wait( ) on the same object.  
notifyAll( ) wakes up all the threads that called wait( ) on the same object. The  
highest priority thread will run first.

## What happens if a start method is not invoked and the run method is directly invoked?

<!-- source: Collections .docx; Thread.docx -->

If a thread has been instantiated but not started its is said to be in new state. Unless until a start() method is invoked on the instance of the thread, it will not said to be alive. If you do not call a start() method on the newly created thread instance thread is not considered to be alive. If the start() method is not invoked and the run() method is directly called on the Thread instance, the code inside the run() method will not run in a separate new thread but it will start running in the existing thread.

## What happens when start() is called?

<!-- source: Collections .docx; Thread.docx -->

A new thread of execution with a new call stack starts. The state of thread changes from new to runnable. When the thread gets chance to execute its target run() method starts to run.

## If code running is a thread creates a new thread what will be the initial priority of the newly created thread?

<!-- source: Collections .docx; Thread.docx -->

When a code running in a thread creates a new thread object , the priority of the new thread is set equal to the priority of the thread which has created it.

## When jvm starts up, which thread will be started up first?

<!-- source: Collections .docx; Thread.docx -->

When jvm starts up the thread executing main method is started.

## What are the daemon threads?

<!-- source: Collections .docx; Thread.docx -->

Daemon thread are service provider threads run in the background,these not used to run the application code generally.When all user threads(non-daemon threads) complete their execution the jvm exit the application whatever may be the state of the daemon threads. Jvm does not wait for the daemon threads to complete their execution if all user threads have completed their execution.

To create Daemon thread set the daemon value of Thread using setDaemon(boolean value) method. By default all the threads created by user are user thread. To check whether a thread is a Daemon thread or a user thread use isDaemon() method.

Example of the Daemon thread is the Garbage Collector run by jvm to reclaim the unused memory by the application. The Garbage collector code runs in a Daemon thread which terminates as all the user threads are done with their execution.

## What all constructors are present in the Thread class?

<!-- source: Collections .docx; Thread.docx -->

```java
Thread()
 Thread(Runnable target)
```

Thread(Runnable target, String name)

```java
Thread(String name)
```

## Can the variables or classes be Synchronized?

<!-- source: Collections .docx; Thread.docx -->

No. Only methods can be synchronized.

## How many locks does an object have?

<!-- source: Collections .docx; Thread.docx -->

Each object has only one lock.

## Can a class have both Synchronized and non-synchronized methods?

<!-- source: Collections .docx; Thread.docx -->

Yes a class can have both synchronized and non-synchronized methods.

## If a class has a synchronised method and non-synchronised method, can multiple threads execute the non-synchronised methods?

<!-- source: Collections .docx; Thread.docx -->

Yes. If a class has a synchronised and non-synchronised methods, multiple threads can access the non-synchronised methods.

## If a thread goes to sleep does it hold the lock?

<!-- source: Collections .docx; Thread.docx -->

Yes when a thread goes to sleep it does not release the lock.

## Can a thread hold multiple locks at the same time?

<!-- source: Collections .docx; Thread.docx -->

Yes. A thread can hold multiple locks at the same time. Once a thread acquires a lock and enters into the synchronized method / block, it may call another synchronized method and acquire a lock on another object.

## Can a thread call multiple synchronized methods on the object of which it hold the lock?

<!-- source: Collections .docx; Thread.docx -->

Yes. Once a thread acquires a lock in some object, it may call any other synchronized method of that same object using the lock that it already holds.

## Can static methods be synchronized?

<!-- source: Collections .docx; Thread.docx; MyCoreJavaQuestion.doc -->

Yes. As static methods are class methods and have only one copy of static data for the class, only one lock for the entire class is required. Every class in java is represented by java.lang.Class instance. The lock on this instance is used to synchronize the static methods.

**Another way to put it:**

Both are synchronized methods. One is instance method, the other is class method. Method with static modifier is a class method. That means the method belongs to class itself and can be accessed directly with class name and is also called Singleton design. The method without static modifier is an instance method. That means the instance method belongs to its object. Every instance of the class gets its own copy of its instance method.

## Can two threads call two different static synchronized methods of the same class?

<!-- source: Collections .docx; Thread.docx -->

No. The static synchronized methods of the same class always block each other as only one lock per class exists. So no two static synchronized methods can execute at the same time.

## Does a static synchronized method block a non-static synchronized method?

<!-- source: Collections .docx; Thread.docx -->

No As the thread executing the static synchronized method holds a lock on the class and the thread executing the non-satic synchronized method holds the lock on the object on which the method has been called, these two locks are different and these threads do not block each other.

## Once a thread has been started can it be started again?

<!-- source: Collections .docx; Thread.docx -->

No. Only a thread can be started only once in its lifetime. If you try starting a thread which has been already started once an IllegalThreadStateException is thrown, which is a runtime exception. A thread in runnable state or a dead thread can not be restarted.

## When does deadlock occur and how to avoid it?

<!-- source: Collections .docx; Thread.docx -->

When a locked object tries to access a locked object which is trying to access the first locked object. When the threads are waiting for each other to release the lock on a particular object, deadlock occurs .

## What is a better way of creating multithreaded application? Extending Thread class or implementing Runnable?

<!-- source: Collections .docx; Thread.docx -->

If a class is made to extend the thread class to have a multithreaded application then this subclass of Thread can not extend any other class and the required application will have to be added to this class as it can not be inherited from any other class. If a class is made to implement Runnable interface, then the class can extend other class or implement other interface.

## Can the start() method of the Thread class be overridden? If yes should it be overridden?

<!-- source: Collections .docx; Thread.docx -->

Yes the start() method can be overridden. But it should not be overridden as it’s implementation in thread class has the code to create a new executable thread and is specialised.

## What are the methods of the thread class used to schedule the threads?

<!-- source: Collections .docx; Thread.docx -->

The methods are as follows:

- public static void sleep(long millis) throws InterruptedException

- public static void yield()

- public final void join() throws InterruptedException

- public final void setPriority(int priority)

- public final void wait() throws InterruptedException

- public final void notify()

- public final void notifyAll()

## Which thread related methods are available in Object class?

<!-- source: Collections .docx; Thread.docx -->

The methods are:

- public final void wait() throws Interrupted exception

- public final void notify()

- public final void notifyAll()

## Which thread related methods are available in Thread class?

<!-- source: Collections .docx; Thread.docx -->

Methods which are mainly used :

- public static void sleep(long millis) throws Interrupted exception

- public static void yield() public final void join() throws Interrupted exception

- public final void setPriority(int priority)

- public void start()

- public void interrupt()

- public final void join()

- public void run()

- public void resume()

## List the methods which when called the thread does not release the locks held?

<!-- source: Collections .docx; Thread.docx -->

Following are the methods.

- notify()

- join()

- sleep()

- yield()

## List the methods which when called on the object the thread releases the locks held on that object?

<!-- source: Collections .docx; Thread.docx -->

```java
wait()
```

## Does each thread has its own thread stack?

<!-- source: Collections .docx; Thread.docx -->

Yes each thread has its own call stack. For eg

```java
Thread t1 = new Thread();
Thread t2 = new Thread();
Thread t3 = t1;
```

In the above example t1 and t3 will have the same stack and t2 will have its own independent stack.

## What is thread starvation?

<!-- source: Collections .docx; Thread.docx -->

In a multi-threaded environment thread starvation occurs if a low priority thread is not able to run or get a lock on the resoruce because of presence of many high priority threads. This is mainly possible by setting thread priorities inappropriately.

## What is threadLocal variable?

<!-- source: Collections .docx; Thread.docx -->

ThreadLocal is a class. If a variable is declared as threadLocal then each thread will have a its own copy of variable and would not interfere with the other's thread copy. Typical scenario to use this would be giving JDBc connection to each thread so that there is no conflict.

**ThreadLocal class by JAVA API**

```java
public class ThreadLocal {
  public Object get();
  public void set(Object newValue);
  public Object initialValue();
}
```

**Implementation of ThreadLocal**

```java
public class ConnectionDispenser {
  private static class ThreadLocalConnection extends ThreadLocal {
    public Object initialValue() {
      return DriverManager.getConnection(ConfigurationSingleton.getDbUrl());
    }
  }
  private static ThreadLocalConnection conn = new ThreadLocalConnection();
    public static Connection getConnection() {
      return (Connection) conn.get();
    }
  }
```

## What is the difference between custom JSP tags and JavaBeans?

<!-- source: Collections .docx -->

In the context of a JSP page, both accomplish similar goals but the differences are:

| **Custom Tags** | **JavaBeans** |
|----|----|
| Can manipulate JSP content. | Can't manipulate JSP content. |
| Custom tags can simplify the complex operations much better than the bean can. But require a bit more work to set up. | Easier to set up. |
| Used only in JSPs in a relatively self-contained manner. | Can be used in both Servlets and JSPs. You can define a bean in one Servlet and use them in another Servlet or a JSP page. |

JavaBeans declaration and usage example:

```xml
<jsp:useBean id="identifier" class="packageName.className"/>
<jsp:setProperty name="identifier" property="classField" value="someValue" />
<jsp:getProperty name="identifier" property="classField" />
```

\<%=identifier.getclassField() %\>

## What is a Expression?

<!-- source: Collections .docx -->

An expression tag contains a scripting language expression that is evaluated, converted to a String, and inserted where the expression appears in the JSP file. Because the value of an expression is converted to a String, you can use an expression within text in a JSP file. Like  
\<%= someexpression %\>  
\<%= (new java.util.Date()).toLocaleString() %\>  
You cannot use a semicolon to end an expression.

## Difference between forward and sendRedirect?

<!-- source: Collections .docx -->

When you invoke a forward request, the request is sent to another resource on the server, without the client being informed that a different resource is going to process the request. This process occurs completly with in the web container. When a sendRedirtect method is invoked, it causes the web container to return to the browser indicating that a new URL should be requested. Because the browser issues a completly new request any object that are stored as request attributes before the redirect occurs will be lost. This extra round trip a redirect is slower than forward.

## What are implicit objects? List them?

<!-- source: Collections .docx -->

Certain objects that are available for the use in JSP documents without being declared first. These objects are parsed by the JSP engine and inserted into the generated servlet. The implicit objects are listed below:

request  
response  
pageContext  
session  
application  
out  
config  
page  
exception

## How do I prevent the output of my JSP or Servlet pages from being cached by the browser?

<!-- source: Collections .docx -->

You will need to set the appropriate HTTP header attributes to prevent the dynamic content output by the JSP page from being cached by the browser. Just execute the following scriptlet at the beginning of your JSP pages to prevent them from being cached at the browser. You need both the statements to take care of some of the older browser versions.

\<% response.setHeader("Cache-Control","no-store"); //HTTP 1.1

```java
response.setHeader("Pragma\,"no-cache"); //HTTP 1.0
```

response.setDateHeader ("Expires", 0); //prevents caching at the proxy server  
%\>

## How to implement a thread-safe JSP page? What are the advantages and Disadvantages of using it?

<!-- source: Collections .docx -->

JSPs can be thread-safe by having them implement the SingleThreadModel interface. This is done by adding the directive

\<%@ page isThreadSafe="false" %\>

within your JSP page. With this, instead of a single instance of the servlet generated for your JSP page loaded in memory, you will have N instances of the servlet loaded and initialized, with the service method of each instance effectively synchronized. You can typically control the number of instances (N) that are instantiated for all servlets implementing SingleThreadModel through the admin screen for your JSP engine. More importantly, avoid using the tag for variables. If you do use this tag, then you should set isThreadSafe to true, as mentioned above. Otherwise, all requests to that page will access those variables, causing a nasty race condition. SingleThreadModel is not recommended for normal use. There are many pitfalls, including the example above of not being able to use \<%! %\>. You should try really hard to make them thread-safe the old fashioned way: by making them thread-safe .

## Why to use the HttpServlet Init method to perform expensive operations that need only be done once?

<!-- source: Collections .docx -->

Because the servlet init() method is invoked when servlet instance is loaded, it is the perfect location to carry out expensive operations that need only be performed during initialization. By definition, the init() method is thread-safe. The results of operations in the HttpServlet.init() method can be cached safely in servlet instance variables, which become read-only in the servlet service method.

## Why is it not a good practice to create HttpSessions in JSPs by default?

<!-- source: Collections .docx -->

By default, JSP files create HttpSessions. This is in compliance with J2EETM to facilitate the use of JSP implicit objects, which can be referenced in JSP source and tags without explicit declaration. HttpSession is one of those objects. If you do not use HttpSession in your JSP files then you can save some performance overhead with the following JSP page directive:  
\<%@ page session="false"%\>

## What are the standard actions available in JSP?

<!-- source: Collections .docx -->

The standard actions available in JSP are as follows:  
\<jsp:include\>: It includes a response from a servlet or a JSP page into the current page. It differs from an include directive in that it includes a resource at request processing time, whereas the include directive includes a resource at translation time.  
\<jsp:forward\>: It forwards a response from a servlet or a JSP page to another page.  
\<jsp:useBean\>: It makes a JavaBean available to a page and instantiates the bean.  
\<jsp:setProperty\>: It sets the properties for a JavaBean.  
\<jsp:getProperty\>: It gets the value of a property from a JavaBean component and adds it to the response.  
\<jsp:param\>: It is used in conjunction with \<jsp:forward\>;, \<jsp:, or plugin\>; to add a parameter to a request. These parameters are provided using the name-value pairs.  
\<jsp:plugin\>: It is used to include a Java applet or a JavaBean in the current JSP page.

## What's the difference between a queue and a stack?

<!-- source: core java interview que...docx -->

Stacks works by last-in-first-out rule (LIFO), while queues use the FIFO rule

## You are planning to do an indexed search in a list of objects. Which of the two Java collections should you use: ArrayList or LinkedList?

<!-- source: core java interview que...docx -->

ArrayList

## How can you minimize the need of garbage collection and make the memory use more effective?

<!-- source: core java interview que...docx -->

Use object pooling and weak object references.

## How you can force the garbage collection?

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

Garbage collection automatic process and can't be forced. We can call garbage collector in Java by calling System.gc() and Runtime.gc(), JVM tries to recycle the unused objects, but there is no guarantee when all the objects will garbage collected.

**Another way to put it:**

You cannot force Garbage Collection, but you can request for it by calling the method System.gc().  But it doesn't mean that Garbage Collection will start immediately. The garbage collection is a low priority thread of JVM.

## What is a collection?

<!-- source: core java interview que...docx -->

Collection is a group of objects. java.util package provides important types of collections. There are two fundamental types of collections they are Collection and Map. Collection types hold a group of objects, Eg. Lists and Sets where as Map types hold group of objects as key, value pairs Eg. HashMap and Hashtable.

## Explain garbage collection?

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

Garbage collection is an important part of Java's security strategy. Garbage collection is also called automatic memory management as JVM automatically removes the unused variables/objects from the memory. The name "garbage collection" implies that objects that are no longer needed by the program are "garbage" and can be thrown away. A more accurate and up-to-date metaphor might be "memory recycling." When an object is no longer referenced by the program, the heap space it occupies must be recycled so that the space is available for subsequent new objects. The garbage collector must somehow determine which objects are no longer referenced by the program and make available the heap space occupied by such unreferenced objects. In the process of freeing unreferenced objects, the garbage collector must run any finalizers of objects being freed

**Another way to put it:**

Garbage collection is the process of releasing memory used by unreferenced objects. It relieves the programmer from the process of manually releasing the memory used by objects

## What is the Collections API?

<!-- source: core java interview que...docx -->

The Collections API is a set of classes and interfaces that support operations on collections of objects.

## What is the List interface?

<!-- source: core java interview que...docx -->

The List interface provides support for ordered collections of objects.

## What is the Vector class?

<!-- source: core java interview que...docx -->

The Vector class provides the capability to implement a growable array of objects

## What is an Iterator interface?

<!-- source: core java interview que...docx -->

The Iterator interface is used to step through the elements of a Collection.

## Which method of the Component class is used to set the position and size of a component?

<!-- source: core java interview que...docx -->

```java
setBounds()
```

## Does garbage collection guarantee that a program will not run out of memory?

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

Garbage collection does not guarantee that a program will not run out of memory. It is possible for programs to use up memory resources faster than they are garbage collected. It is also possible for programs to create objects that are not subject to garbage collection

## What is the Map interface?

<!-- source: core java interview que...docx -->

The Map interface replaces the JDK 1.1 Dictionary class and is used associate keys with values.

## What is the Set interface?

<!-- source: core java interview que...docx -->

The Set interface provides methods for accessing the elements of a finite mathematical set. Sets do not allow duplicate elements.

## What is the purpose of garbage collection?

<!-- source: core java interview que...docx -->

The purpose of garbage collection is to identify and discard objects that are no longer needed by a program so that their resources may be reclaimed and reused.

## When is an object subject to garbage collection?

<!-- source: core java interview que...docx -->

An object is subject to garbage collection when it becomes unreachable to the program in which it is used.

## How many number of non-public class definitions can a source file have A source file can contain unlimited number of non-public class definitions List primitive data types, there size and there range (min, max)

<!-- source: core java interview que...docx -->

| **Data Type** | **Bytes** | **bits** | **min** | **max** |
|:-------------:|:---------:|:--------:|:-------:|:-------:|
|    boolean    |    \-     |    1     |   \-    |   \-    |
|     char      |     2     |    16    |    0    | 2^16-1  |
|     byte      |     1     |    8     |  -2^7   |  2^7-1  |
|     short     |     2     |    16    |  -2^15  | 2^15-1  |
|      int      |     4     |    32    |  -2^31  | 2^31-1  |
|     long      |     8     |    64    |  -2^63  | 2^63-1  |
|     float     |     4     |    32    |   \-    |   \-    |
|    double     |     8     |    64    |   \-    |   \-    |

## Does System.gc and Runtime.gc() guarantee garbage collection

<!-- source: core java interview que...docx -->

No

### Operators and assignment

## What is Collection API

<!-- source: core java interview que...docx -->

The Collection API is a set of classes and interfaces that support operation on collections of objects. These classes and interfaces are more flexible, more powerful, and more regular than the vectors, arrays, and hashtables if effectively replaces.  
Example of classes: HashSet, HashMap, ArrayList, LinkedList, TreeSet and TreeMap.  
Example of interfaces: Collection, Set, List and Map.

## What are different types of collections

<!-- source: core java interview que...docx -->

A collection has no special order and does not reject duplicates  
A list is ordered and does not reject duplicates  
A set has no special order but rejects duplicates  
A map supports searching on a key field, values of which must be unique

## Iterator a Class or Interface? What is its use?

<!-- source: core java interview que...docx -->

Iterator is an interface which is used to step through the elements of a Collection

## What is hashCode?

<!-- source: MyCoreJavaQuestion.doc -->

The hashcode of a Java Object is simply a number (32-bit signed int) that allows an object to be managed by a hash-based data structure. A hashcode should be, equal for equal object (this is mandatory!) ,  fast to compute based on all or most of the internal state of an object, use all or most of the space of 32-bit integers in a fairly uniform way , and likely to be different even for objects that are very similar. If you are overriding hashCode you need to override equals method also.

## What is the difference between Iterator and Enumeration?

<!-- source: MyCoreJavaQuestion.doc -->

Iterator differ from enumeration in two ways Iterator allow the caller to remove elements from the underlying collection during the iteration with well-defined semantics. And , method names have been improved.

## What are the advantages and disadvantages of reference counting in garbage collection?

<!-- source: MyCoreJavaQuestion.doc -->

An advantage of this scheme is that it can run in small chunks of time closely linked with the execution of the program. These characteristic makes it particularly suitable for real-time environments where the program can't be interrupted for very long time. A disadvantage of reference counting is that it does not detect cycles. A cycle is two or more objects that refer to one another. Another disadvantage is the overhead of incrementing and decrementing the reference count each time. Because of these disadvantages, reference counting currently is out of favor.

## What is the difference between List, Set and Map?

<!-- source: MyCoreJavaQuestion.doc -->

A Set is a collection that has no duplicate elements.  A List is a collection that has an order associated with its elements.   A map is a way of storing key/value pairs. The way of storing a Map is similar to two-column table.

## Comparable or Comparator: what contracts and production pitfalls matter?

Comparable defines a type's natural ordering through compareTo. Comparator defines an external or alternative ordering and can be composed with comparing, thenComparing, nullsFirst, and reversed. Comparison should be antisymmetric, transitive, and consistent enough to define a stable ordering.

Sorted sets and maps use comparison, not equals, to determine uniqueness. If compare returns zero for objects that are not equal, one entry may replace or suppress another. Choose all tie-breakers needed for deterministic ordering, especially for pagination and distributed processing.

```java
Comparator<Employee> bySalaryThenId =
Comparator.comparing(Employee::salary)
    .reversed()
    .thenComparing(Employee::id);
```

> **Senior signal:** Mention consistency with equals, deterministic tie-breakers, null policy, and overflow-safe comparisons instead of subtracting integers.

> **Common trap:** Implementing compare as a - b, which can overflow, or forgetting tie-breakers in TreeSet and pagination.

## How does ArrayList grow, and how do capacity and size differ?

Size is the number of logical elements. Capacity is the length of the backing array. When an addition exceeds capacity, ArrayList allocates a larger array and copies references. The growth factor is an implementation detail, so code should not depend on an exact multiplier.

If a reliable upper bound is known, construct with an initial capacity or call ensureCapacity to reduce copying. Do not over-allocate very large lists by default because unused capacity still consumes memory. trimToSize can release excess backing storage but may cause churn if the list grows again.

```java
List<Order> batch = new ArrayList<>(expectedBatchSize);
for (Order order : source) {
    batch.add(order);
}
```

> **Senior signal:** Relate resizing to latency spikes, temporary duplicate arrays, and memory headroom during large batch construction.

> **Common trap:** Confusing capacity with size or assuming ensureCapacity changes the number of elements.

## Explain HashMap internals at a senior level.

HashMap uses an array of buckets. A spread hash selects a bucket, and entries in the bucket are compared by hash and equals. Capacity is normally a power of two, allowing an index mask. Resizing occurs when size crosses a threshold derived from capacity and load factor, then entries are redistributed into the new table.

In modern JDKs, heavily collided buckets may become balanced tree bins when implementation thresholds and capacity conditions are met, improving worst-case lookup. Average operations are O(1) with a good hash distribution, but that is not a guarantee. HashMap permits one null key and null values and is not thread-safe.

> **Senior signal:** Explain bucket selection, equality, resize cost, collision quality, and why implementation thresholds must not become application assumptions.

> **Common trap:** Saying HashMap always provides O(1), or describing only hashCode without the equals check.

## Why are mutable HashMap keys dangerous, and what makes a good key?

A key must keep the fields used by hashCode and equals stable for the entire time it is stored. If those fields mutate, lookup uses a new hash while the entry remains in its original bucket. remove and containsKey may fail, creating a logically unreachable entry.

A good key is immutable, compact, has a stable and well-distributed hash, and represents the intended identity. Records and dedicated identifier value objects are often suitable. Arrays are poor keys unless wrapped because their default equality is identity-based.

```java
record CacheKey(String tenantId, String customerId) {
    CacheKey {
        Objects.requireNonNull(tenantId);
        Objects.requireNonNull(customerId);
    }
}
```

> **Senior signal:** Also mention denial-of-service concerns from adversarial collisions and the need to bound externally controlled maps.

> **Common trap:** Using a mutable entity as a key and later changing fields that participate in equality.

## How does ConcurrentHashMap differ from HashMap and Collections.synchronizedMap?

ConcurrentHashMap supports high-concurrency reads and updates without one global monitor around every operation. Reads are generally non-blocking, updates coordinate at finer granularity, and its iterators are weakly consistent rather than fail-fast. It rejects null keys and values so null can represent absence unambiguously.

A synchronizedMap serializes each individual operation on one lock. Compound actions such as check-then-act still require external synchronization on the map. ConcurrentHashMap offers atomic operations such as putIfAbsent, compute, merge, and replace, which should replace unsafe read-modify-write sequences.

```java
counts.merge(event.type(), 1L, Long::sum);

Customer existing = customers.computeIfAbsent(
    id, key -> loadCustomer(key));
```

> **Senior signal:** Warn that compute functions should be short, side-effect controlled, and must not recursively update incompatible keys in ways that deadlock or duplicate work.

> **Common trap:** Using containsKey followed by put and assuming the pair is atomic because the map is concurrent.

## When do you choose HashSet, LinkedHashSet, or TreeSet?

HashSet provides expected O(1) membership with no iteration-order guarantee. LinkedHashSet maintains insertion order through additional links and is useful for stable deduplication. TreeSet maintains comparator order with O(log n) operations and uses comparison equality to decide uniqueness.

Choose based on required semantics, not only speed. If deterministic output matters, relying on HashSet's incidental iteration order creates flaky tests and inconsistent APIs. For a dense enum domain, EnumSet is usually faster and more compact than all three.

> **Senior signal:** Discuss ordering guarantees, memory overhead, comparator consistency, and deterministic behavior across runs.

> **Common trap:** Assuming HashSet iteration order is random but stable enough to expose as an API contract.

## What should you know about TreeMap and comparator consistency?

TreeMap is a sorted map implemented with a balanced search tree. It provides O(log n) get, put, and remove and supports range views such as subMap, headMap, and tailMap. Key uniqueness is determined by compare returning zero, not by equals.

The comparator must be stable and transitive. It must not depend on mutable key state or volatile external data. If comparison is inconsistent with equals, document that behavior because callers may lose entries they consider distinct.

```java
NavigableMap<Instant, Job> schedule = new TreeMap<>();
Map.Entry<Instant, Job> next = schedule.ceilingEntry(Instant.now());
```

> **Senior signal:** Use NavigableMap operations for range and nearest-key queries instead of manually scanning sorted entries.

> **Common trap:** Using a comparator that compares only a non-unique field and silently drops otherwise distinct keys.

## Queue, Deque, PriorityQueue, or ArrayDeque: how do you choose?

Queue models FIFO-style processing through offer, poll, and peek. Deque supports both ends and can implement a queue or stack; ArrayDeque is usually the preferred in-memory implementation because it avoids node allocations and disallows null. PriorityQueue returns the smallest element under its ordering, not insertion order, and iteration is not sorted.

PriorityQueue operations are O(log n) for insertion and removal of the head, with O(1) peek. It is not thread-safe; use a concurrent or blocking alternative when coordination is required. A priority queue also needs a stable comparator and a strategy for starvation of low-priority work.

> **Senior signal:** Discuss backpressure and bounded queues when the structure connects producers to slower consumers.

> **Common trap:** Iterating a PriorityQueue and expecting sorted order, or using Stack instead of ArrayDeque.

## When is CopyOnWriteArrayList the right choice?

CopyOnWriteArrayList copies its entire backing array on every structural update. Iteration uses an immutable snapshot and therefore needs no iterator lock and does not throw ConcurrentModificationException. This is excellent for small collections that are read very frequently and changed rarely, such as listener registries or configuration snapshots.

It is a poor choice for large lists or write-heavy workloads because each update allocates and copies O(n) references. Snapshot iterators do not observe later changes, which is a feature but must be understood.

> **Senior signal:** Quantify read/write ratios and element count; compare against immutable snapshot publication through an AtomicReference.

> **Common trap:** Using CopyOnWriteArrayList as a general concurrent list without considering write amplification and stale snapshots.

## What are fail-fast, snapshot, and weakly consistent iterators?

Many ordinary collection iterators are fail-fast: they make a best-effort check for unexpected structural modification and may throw ConcurrentModificationException. This is a bug detector, not a thread-safety guarantee, and concurrent modification may not always be detected.

Copy-on-write collections provide snapshot iterators that view a fixed array. Concurrent collections often provide weakly consistent iterators that tolerate concurrent updates and may reflect some, all, or none of the changes while never exposing corrupt structure. Choose semantics based on whether a point-in-time view is required.

> **Senior signal:** Explain that iteration consistency is an API contract separate from mutation safety and business-level snapshot consistency.

> **Common trap:** Catching ConcurrentModificationException and retrying as a concurrency strategy.

## What is the difference between an unmodifiable view and an immutable copy?

Collections.unmodifiableList wraps a backing list and blocks mutation through the wrapper, but changes made through another reference are still visible. List.copyOf creates an unmodifiable snapshot of the list structure at that moment. Neither operation deep-copies mutable elements.

For configuration or cache publication, prefer an immutable snapshot whose ownership is clear. For a live read-only view, the wrapper may be intentional, but callers must understand that values can change underneath them.

```java
List<String> source = new ArrayList<>(List.of("A"));
List<String> view = Collections.unmodifiableList(source);
List<String> snapshot = List.copyOf(source);
source.add("B");
// view sees B; snapshot does not
```

> **Senior signal:** Discuss structural versus deep immutability and safe publication of the snapshot reference.

> **Common trap:** Calling an unmodifiable wrapper immutable while retaining and mutating the original collection.

## How would you implement an LRU cache with LinkedHashMap, and what production concerns remain?

LinkedHashMap can maintain access order and override removeEldestEntry to evict the least recently accessed entry after insertion. This is suitable for a small, single-process, single-threaded or externally synchronized cache.

A production cache also needs thread safety, maximum weight rather than only entry count, expiration, load coalescing, negative-cache policy, metrics, and protection from unbounded key cardinality. Libraries such as Caffeine generally provide better algorithms and operational behavior than a hand-written cache.

```java
final class LruCache<K, V> extends LinkedHashMap<K, V> {
    private final int maxEntries;

    LruCache(int maxEntries) {
        super(16, 0.75f, true); // access-order
        this.maxEntries = maxEntries;
    }

    @Override
    protected boolean removeEldestEntry(Map.Entry<K, V> eldest) {
        return size() > maxEntries;
    }
}
```

> **Senior signal:** State that this example is not thread-safe and distinguish local cache correctness from distributed cache consistency.

> **Common trap:** Presenting a ten-line LinkedHashMap as a complete production cache without eviction metrics or memory bounds.
