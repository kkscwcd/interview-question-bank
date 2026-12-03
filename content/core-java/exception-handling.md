---
title: Exception Handling
order: 7
---

## What is an Exception?

<!-- source: Exception.docx -->

The exception is said to be thrown whenever an exceptional event occurs in java which signals that something is not correct with the code written and may give unexpected result. An exceptional event is a occurrence of condition which alters the normal program flow. Exceptional handler is the code that does something about the exception.

## Exceptions are defined in which java package?

<!-- source: Exception.docx -->

All the exceptions are subclasses of java.lang.Exception

## How are the exceptions handled in java?

<!-- source: Exception.docx -->

When an exception occurs the execution of the program is transferred to an appropriate exception handler.The try-catch-finally block is used to handle the exception.  
The code in which the exception may occur is enclosed in a try block, also called as a guarded region.  
The catch clause matches a specific exception to a block of code which handles that exception.  
And the clean up code which needs to be executed no matter the exception occurs or not is put inside the finally block

## Explain the exception hierarchy in java.

<!-- source: Exception.docx -->

The hierarchy is as follows:

Throwable is a parent class off all Exception classes. They are two types of Exceptions: Checked exceptions and UncheckedExceptions. Both type of exceptions extends Exception class.

## What is Runtime Exception or unchecked exception?

<!-- source: Exception.docx -->

Runtime exceptions represent problems that are the result of a programming problem. Such problems include arithmetic exceptions, such as dividing by zero; pointer exceptions, such as trying to access an object through a null reference; and indexing exceptions, such as attempting to access an array element through an index that is too large or too small. Runtime exceptions need not be explicitly caught in try catch block as it can occur anywhere in a program, and in a typical one they can be very numerous. Having to add runtime exceptions in every method declaration would reduce a program's clarity. Thus, the compiler does not require that you catch or specify runtime exceptions (although you can). The solution to rectify is to correct the programming logic where the exception has occurred or provide a check.

## What is checked exception?

<!-- source: Exception.docx; core java interview que...docx -->

Checked exception are the exceptions which forces the programmer to catch them explicitly in try-catch block. It is a subClass of Exception. Example: IOException.

**Another way to put it:**

Checked exceptions are exceptions that arise in a correct program, typically due to user mistakes like entering wrong data or I/O problems

## What is difference between Error and Exception?

<!-- source: Exception.docx; core java interview que...docx -->

An error is an irrecoverable condition occurring at runtime. Such as OutOfMemory error. These JVM errors and you can not repair them at runtime.Though error can be caught in catch block but the execution of application will come to a halt and is not recoverable.

While exceptions are conditions that occur because of bad input etc. e.g. FileNotFoundException will be thrown if the specified file does not exist. Or a NullPointerException will take place if you try using a null reference. In most of the cases it is possible to recover from an exception (probably by giving user a feedback for entering proper values etc.)

**Another way to put it:**

Error occurs at runtime and cannot be recovered, Outofmemory is one such example. Exceptions on the other hand are due conditions which the application encounters such as FileNotFound exception or IO exceptions

**Another way to put it:**

Errors are usually compile time and exceptions can be runtime or checked

## What is difference between ClassNotFoundException and NoClassDefFoundError?

<!-- source: Exception.docx -->

A ClassNotFoundException is thrown when the reported class is not found by the ClassLoader in the CLASSPATH. It could also mean that the class in question is trying to be loaded from another class which was loaded in a parent classloader and hence the class from the child classloader is not visible.

Consider if NoClassDefFoundError occurs which is something like

java.lang.NoClassDefFoundError

src/com/TestClass

does not mean that the TestClass class is not in the CLASSPATH. It means that the class TestClass was found by the ClassLoader however when trying to load the class, it ran into an error reading the class definition. This typically happens when the class in question has static blocks or members which use a Class that's not found by the ClassLoader. So to find the culprit, view the source of the class in question (TestClass in this case) and look for code using static blocks or static members.

## What is throw keyword?

<!-- source: Exception.docx -->

Throw keyword is used to throw the exception manually. It is mainly used when the program fails to satisfy the given condition and it wants to warn the application.The exception thrown should be subclass of Throwable.

```java
public void parent(){
try{
 child();
}catch(MyCustomException e){ }
}
public void child{
String iAmMandatory=null;
 if(iAmMandatory == null){
  throw (new MyCustomException("Throwing exception using throw keyword");
 }
}
```

## What is use of throws keyword?

<!-- source: Exception.docx -->

If the function is not capable of handling the exception then it can ask the calling method to handle it by simply putting the **throws clause** at the function declaration.

```java
public void parent(){
try{
 child();
}catch(MyCustomException e){ }
}
public void child throws MyCustomException{
```

//put some logic so that the exception occurs.

```java
}
```

## What are the possible combination to write try, catch finally block?

<!-- source: Exception.docx -->

```java
1) try{
```

//lines of code that may throw an exception

```java
}catch(Exception e){
```

//lines of code to handle the exception thrown in try block

```java
}finally{
```

//the clean code which is executed always no matter the exception occurs or not.

```java
}
2 try{
}finally{}
3 try{
}catch(Exception e){
```

//lines of code to handle the exception thrown in try block

```java
}
```

The catch blocks must always follow the try block. If there are more than one catch blocks they all must follow each other without any block in between. The finally block must follow the catch block if one is present or if the catch block is absent the finally block must follow the try block.

## How to create custom Exception?

<!-- source: Exception.docx -->

To create you own exception extend the Exception class or any of its subclasses.

e.g.

1 class New1Exception extends Exception { } // this will create Checked Exception

2 class NewException extends IOExcpetion { } // this will create Checked exception

3 class NewException extends NullPonterExcpetion { } // this will create UnChecked exception

## When to make a custom checked Exception or custom unchecked Exception?

<!-- source: Exception.docx -->

If an application can reasonably be expected to recover from an exception, make it a checked exception. If an application cannot do anything to recover from the exception, make it an unchecked exception.

## What is StackOverflowError?

<!-- source: Exception.docx -->

The StackOverFlowError is an Error Object thorwn by the Runtime System when it Encounters that your application/code has ran out of the memory. It may occur in case of recursive methods or a large amount of data is fetched from the server and stored in some object. This error is generated by JVM.

```java
e.g. void swap(){
swap();
}
```

## Why did the designers decide to force a method to specify all uncaught checked exceptions that can be thrown within its scope?

<!-- source: Exception.docx -->

Any Exception that can be thrown by a method is part of the method's public programming interface. Those who call a method must know about the exceptions that a method can throw so that they can decide what to do about them. These exceptions are as much a part of that method's programming interface as its parameters and return value.

## Once the control switches to the catch block does it return back to the try block to execute the balance code?

<!-- source: Exception.docx -->

No. Once the control jumps to the catch block it never returns to the try block but it goes to finally block(if present).

## Where is the clean-up code like release of resources is put in try-catch-finally block and why?

<!-- source: Exception.docx -->

The code is put in a finally block because irrespective of try or catch block execution the control will flow to finally block. Typically finally block contains release of connections, closing of result set etc.

## Is it valid to have a try block without catch or finally?

<!-- source: Exception.docx -->

NO. This will result in a compilation error. The try block must be followed by a catch or a finally block. It is legal to omit the either catch or the finally block but not both.

e.g. The following code is illegal.

```java
try{
int i =0;
}
int a = 2;
System.out.println(“a = “+a);
```

## Is it valid to place some code in between try the catch/finally block that follows it?

<!-- source: Exception.docx -->

No. There should not be any line of code present between the try and the catch/finally block. e.g. The following code is wrong.

```java
try{}
String str = “ABC”;
System.out.println(“str = “+str);
catch(Exception e){}
```

## What happens if the exception is never caught and throws down the method stack?

<!-- source: Exception.docx -->

If the exception is not caught by any of the method in the method’s stack till you get to the main() method, the main method throws that exception and the JVM halts its execution.

## How do you get the descriptive information about the Exception occurred during the program execution?

<!-- source: Exception.docx -->

All the exceptions inherit a method printStackTrace() from the Throwable class. This method prints the stack trace from where the exception occurred. It prints the most recently entered method first and continues down, printing the name of each method as it works its way down the call stack from the top.

## Can you catch more than one exceptions in a single catch block?

<!-- source: Exception.docx -->

Yes. If the exception class specified in the catch clause has subclasses, any exception object that is a subclass of the specified Exception class will be caught by that single catch block.

E.g..

```java
try {
```

// Some code here that can throw an IOException

```java
}
catch (IOException e) {
e.printStackTrace();
}
```

The catch block above will catch IOException and all its subclasses e.g. FileNotFoundException etc.

## Why is not considered as a good practice to write a single catchall handler to catch all the exceptions?

<!-- source: Exception.docx -->

You can write a single catch block to handle all the exceptions thrown during the program execution as follows :

```java
try {
```

// code that can throw exception of any possible type

```java
}catch (Exception e) {
e.printStackTrace();
}
```

If you use the Superclass Exception in the catch block then you will not get the valuable information about each of the exception thrown during the execution, though you can find out the class of the exception occurred. Also it will reduce the readability of the code as the programmer will not understand what is the exact reason for putting the try-catch block.

## What is exception matching?

<!-- source: Exception.docx -->

Exception matching is the process by which the the jvm finds out the matching catch block for the exception thrown from the list of catch blocks. When an exception is thrown, Java will try to find by looking at the available catch clauses in the top down manner. If it doesn't find one, it will search for a handler for a supertype of the exception. If it does not find a catch clause that matches a supertype for the exception, then the exception is propagated down the call stack. This process is called exception matching.

## What happens if the handlers for the most specific exceptions is placed above the more general exceptions handler?

<!-- source: Exception.docx -->

Compilation fails. The catch block for handling the most specific exceptions must always be placed above the catch block written to handle the more general exceptions.

e.g. The code below will not compile.

```java
1 try {
```

// code that can throw IOException or its subtypes

```java
} catch (IOException e) {
```

// handles IOExceptions and its subtypes

```java
} catch (FileNotFoundException ex) {
```

// handle FileNotFoundException only

```java
}
```

The code below will compile successfully :-

```java
try {
```

// code that can throw IOException or its subtypes

```java
} catch (FileNotFoundException ex) {
```

// handles IOExceptions and its subtypes

```java
} catch (IOException e){
```

// handle FileNotFoundException only

```java
}
```

## Does the order of the catch blocks matter if the Exceptions caught by them are not subtype or supertype of each other?

<!-- source: Exception.docx -->

No. If the exceptions are siblings in the Exception class’s hierarchy i.e. If one Exception class is not a subtype or supertype of the other, then the order in which their handlers(catch clauses) are placed does not matter.

## What happens if a method does not throw an checked Exception directly but calls a method that does? What does 'Ducking' the exception mean?

<!-- source: Exception.docx -->

If a method does not throw an checked Exception directly but calls a method that throws an exception then the calling method must handle the throw exception or declare the exception in its throws clause. If the calling method does not handle and declares the exception, the exceptions is passed to the next method in the method stack. This is called as ducking the exception down the method stack.

e.g. The code below will not compile as the getCar() method has not declared the CarNotFoundException which is thrown by the getColor () method.

```java
void getCar() {
getColor();
}
void getColor () {
throw new CarNotFoundException();
}
```

Fix for the above code is

```java
void getCar() throws CarNotFoundException {
getColor();
}
void getColor () {
throw new CarNotFoundException();
}
```

## Is an empty catch block legal?

<!-- source: Exception.docx -->

Yes you can leave the catch block without writing any actual code to handle the exception caught.

e.g. The code below is legal but not appropriate, as in this case you will nt get any information about the exception thrown.

```java
try{
```

//code that may throw the FileNotFoundException

```java
}catch(FileNotFound eFnf){
```

//no code to handle the FileNotFound exception

```java
}
```

## Can a catch block throw the exception caught by itself?

<!-- source: Exception.docx -->

Yes. This is called rethrowing of the exception by catch block.

e.g. the catch block below catches the FileNotFound exception and rethrows it again.

```java
void checkEx() throws FileNotFoundException {
try{
```

//code that may throw the FileNotFoundException

```java
}catch(FileNotFound eFnf){
throw FileNotFound();
}
}
```

## Does it matter in what order catch statements for FileNotFoundException and IOExceptipon are written?

<!-- source: core java interview que...docx -->

Yes, it does. The FileNoFoundException is inherited from the IOException. Exception's subclasses have to be caught first.

## What is user-defined exception in java?

<!-- source: core java interview que...docx -->

User-defined expections are the exceptions defined by the application developer which are errors related to specific application. Application Developer can define the user defined exception by inherite the Exception class.

## What is the difference between checked and Unchecked Exceptions in Java?

<!-- source: core java interview que...docx -->

All predefined exceptions in Java are either a checked exception or an unchecked exception. Checked exceptions must be caught using try .. catch() block or we should throw the exception using throws clause. If you dont, compilation of program will fail.

***Java Exception Hierarchy*** +--------+ \| Object \| +--------+ \| \| +-----------+ \| Throwable \| +-----------+ / \\ / \\ +-------+ +-----------+ \| Error \| \| Exception \| +-------+ +-----------+ / \| \\ / \| \\ \\\_\_\_\_\_\_\_/ \\\_\_\_\_\_/ \\ +------------------+ unchecked checked \| RuntimeException \| +------------------+ / \| \| \\ \\\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_/ unchecked

**In more depth:**

Checked exceptions force callers to handle or declare a condition. They fit recoverable outcomes that a caller can reasonably distinguish and act on, especially at low-level boundaries. Unchecked exceptions fit programming errors, violated preconditions, invariant failures, and failures that most callers cannot recover from locally.

Do not classify solely by whether an error is external. Translate low-level exceptions at architectural boundaries into domain or application exceptions that preserve the cause and useful context. Avoid a large throws surface that leaks vendor details through every layer.

> **Senior signal:** Explain retryability, caller responsibility, API stability, and observability rather than saying checked is bad and unchecked is good.

> **Common trap:** Catching Exception and returning a default value, or wrapping every exception while discarding the original cause.

## What is the catch or declare rule for method declarations?

<!-- source: core java interview que...docx -->

If a checked exception may be thrown within the body of a method, the method must either catch the exception or declare it in its throws clause.

## What is the purpose of the finally clause of a try-catch-finally statement?

<!-- source: core java interview que...docx -->

The finally clause is used to provide the capability to execute code no matter whether or not an exception is thrown or caught.

## What classes of exceptions may be caught by a catch clause?

<!-- source: core java interview que...docx -->

A catch clause can catch any exception that may be assigned to the Throwable type. This includes the Error and Exception types.

## Can an exception be rethrown?

<!-- source: core java interview que...docx -->

Yes, an exception can be rethrown.

## When is the finally clause of a try-catch-finally statement executed?

<!-- source: core java interview que...docx -->

The finally clause of the try-catch-finally statement is always executed unless the thread of execution terminates or an exception occurs within the execution of the finally clause.

## What class of exceptions are generated by the Java run-time system?

<!-- source: core java interview que...docx -->

The Java runtime system generates Runtime Exception and Error exceptions.

## What is the relationship between a method's throws clause and the exceptions that can be thrown during the method's execution?

<!-- source: core java interview que...docx -->

A method's throws clause must declare any checked exceptions that are not caught within the body of the method.

## What classes of exceptions may be thrown by a throw statement?

<!-- source: core java interview que...docx -->

A throw statement may throw any expression that may be assigned to the Throwable type.

## What happens if an exception is not caught?

<!-- source: core java interview que...docx -->

An uncaught exception results in the uncaughtException() method of the thread's ThreadGroup being invoked, which eventually results in the termination of the program in which it is thrown.

## Which arithmetic operations can result in the throwing of an ArithmeticException?

<!-- source: core java interview que...docx -->

Integer / and % can result in the throwing of an ArithmeticException.

## What happens if a try-catch-finally statement does not have a catch clause to handle an exception that is thrown within the body of the try statement?

<!-- source: core java interview que...docx -->

The exception propagates up to the next higher level try-catch statement (if any) or results in the program's termination.

## Can try statements be nested?

<!-- source: core java interview que...docx -->

Try statements may be tested.

## How does a try statement determine which catch clause should be used to handle an exception?

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

When an exception is thrown within the body of a try statement, the catch clauses of the try statement are examined in the order in which they appear. The first catch clause that is capable of handling the exception is executed. The remaining catch clauses are ignored.

## What is the base class from which all exceptions are subclasses

<!-- source: core java interview que...docx -->

All exceptions are subclasses of a class called java.lang.Throwable

## How do you intercept and thereby control exceptions

<!-- source: core java interview que...docx -->

We can do this by using try/catch/finally blocks  
You place the normal processing code in try block  
You put the code to deal with exceptions that might arise in try block in catch block  
Code that must be executed no matter what happens must be place in finally block

## When do we say an exception is handled

<!-- source: core java interview que...docx -->

When an exception is thrown in a try block and is caught by a matching catch block, the exception is considered to have been handled

## When do we say an exception is not handled

<!-- source: core java interview que...docx -->

There is no catch block that names either the class of exception that has been thrown or a class of exception that is a parent class of the one that has been thrown, then the exception is considered to be unhandled, in such condition the execution leaves the method directly as if no try has been executed

## In what sequence does the finally block gets executed

<!-- source: core java interview que...docx -->

If you put finally after a try block without a matching catch block then it will be executed after the try block  
If it is placed after the catch block and there is no exception then also it will be executed after the try block  
If there is an exception and it is handled by the catch block then it will be executed after the catch block

## What can prevent the execution of the code in finally block

<!-- source: core java interview que...docx -->

- The death of thread

- Use of system.exit()

- Turning off the power to CPU

- An exception arising in the finally block itself

What are the rules for catching multiple exceptions  
A more specific catch block must precede a more general one in the source, else it gives compilation error  
Only one catch block, that is first applicable one, will be executed

## What does throws statement declaration in a method indicate

<!-- source: core java interview que...docx -->

This indicates that the method throws some exception and the caller method should take care of handling it

## What are runtime exceptions

<!-- source: core java interview que...docx -->

Runtime exceptions are due to programming bugs like out of bond arrays or null pointer exceptions.

## How will you handle the checked exceptions

<!-- source: core java interview que...docx -->

You can provide a try/catch block to handle it. OR Make sure method declaration includes a throws clause that informs the calling method an exception might be thrown from this particular method. When you extend a class and override a method, can this new method throw exceptions other than those that were declared by the original method. No it cannot throw, except for the subclasses of those exceptions.

## Is it legal for the extending class which overrides a method which throws an exception, not o throw in the overridden class

<!-- source: core java interview que...docx -->

Yes it is perfectly legal

## Explain the user defined Exceptions?

<!-- source: core java interview que...docx -->

User defined Exceptions are the separate Exception classes defined by the user for specific purposed. An user defined can created by simply sub-classing it to the Exception class. This allows custom exceptions to be generated (using throw) and caught in the same way as normal exceptions.

**Example:**

```java
class myCustomException extends Exception {
```

// The class simply has to exist to be an exception

```java
}
```

### Objects and Classes

## What must be the order of catch blocks when catching more than one exception?

<!-- source: MyCoreJavaQuestion.doc -->

The sub classes must come first then parent class. Otherwise it will give a compile time error.

## How can you create your own exception?

<!-- source: MyCoreJavaQuestion.doc -->

Our class must extend either Exception or its sub class

## What are different type of exceptions in Java?

<!-- source: MyCoreJavaQuestion.doc -->

There are two types of exceptions in java. Checked exceptions and Unchecked exceptions. Any exception that is is derived from Throwable and Exception is called checked exception except RuntimeException and its sub classes. The compiler will check whether the exception is caught or not at compile time. We need to catch the checked exception or declare in the throws clause.  Any exception that is derived from Error and RuntimeException is called unchecked exception. We don't need to explicitly catch a unchecked exception.

## Can we catch an error in our java program?

<!-- source: MyCoreJavaQuestion.doc -->

Yes. We can . We can catch anything that is derived from Throwable. Since Error is a sub class of Throwable we can catch an error also.

## What will happen if an exception is not caught?

<!-- source: MyCoreJavaQuestion.doc -->

An uncaught exception results in the uncaughtException() method of the thread's ThreadGroup, which results in the termination of the program.

## What is the difference between throw and throws clause?

<!-- source: MyCoreJavaQuestion.doc -->

throw is used to throw an exception manually, where as throws is used to pass an exception to calling method.throw is used inside the method to throw an exception if you are using throw you must have catch it or throw it to calling method by using throws.

## Does the code in finally block get executed if there is an exception and a return statement in a catch block?

<!-- source: MyCoreJavaQuestion.doc -->

If an exception occurs and there is a return statement in catch block, the finally block is still executed. The finally block will not be executed when the System.exit(1) statement is executed earlier or the system shut down earlier or the memory is used up earlier before the thread goes to finally block.

## How do you design exception handling in a backend service?

I use exceptions to preserve meaning across layers. Domain or application exceptions describe business outcomes such as AccountAlreadyClosed or VersionConflict. Infrastructure exceptions from JDBC, HTTP, or messaging are translated into stable application categories such as retryable dependency failure or permanent validation failure.

At the API boundary, a centralized handler maps exceptions to a safe, consistent response with status, code, message, correlation ID, and field errors. I do not return stack traces or raw database messages. At an event boundary, the same classification controls retry, dead-letter, or acknowledge-as-permanent behavior.

Checked exceptions can be useful when a caller can reasonably recover and the API should force handling, but many Spring services use unchecked exceptions with explicit contracts. The important point is not checked versus unchecked; it is classification, context, and avoiding swallowed failures.

**Likely follow-up questions:**

- Which exceptions should trigger a transaction rollback?
- How do you preserve the original cause?
- What exception should a duplicate event produce?

> **Senior signal:** Explain how one error classification drives HTTP status, retry policy, alerting, and transaction behavior.

## How does try-with-resources work, and what are suppressed exceptions?

A resource implementing AutoCloseable can be declared in a try-with-resources statement. Resources close in reverse declaration order. If the body throws and close also throws, the body exception remains primary and close failures are attached as suppressed exceptions. If only close fails, that failure is thrown.

This behavior preserves the root cause while retaining cleanup evidence. Logging only getMessage() can hide suppressed failures, so log the full exception. Design close methods to be idempotent when practical and do not mask an active failure.

```java
try (Connection c = dataSource.getConnection();
    PreparedStatement ps = c.prepareStatement(sql);
    ResultSet rs = ps.executeQuery()) {
    while (rs.next()) {
        consume(rs);
    }
}
```

> **Senior signal:** Mention reverse-order closing, suppressed exceptions, transaction ownership, and why a pooled connection close usually returns it to the pool.

> **Common trap:** Closing resources in finally with code that can overwrite the original exception.

## How should custom exceptions be designed and translated across layers?

Create exceptions around meaningful failure semantics, not one class per method. Include stable machine-readable context where useful, preserve the original cause, and avoid embedding secrets or full payloads. A repository may translate a vendor SQL exception into a persistence exception; an application layer may map that to a domain conflict; an HTTP adapter may map it to a status and safe problem response.

Exception translation should happen once at a boundary that understands both sides. Retrying, alerting, and client responses should use explicit classification rather than brittle message matching.

```java
public final class DuplicateEmailException extends RuntimeException {
    private final String emailHash;

    public DuplicateEmailException(String emailHash, Throwable cause) {
        super("Email already registered", cause);
        this.emailHash = emailHash;
    }

    public String emailHash() { return emailHash; }
}
```

> **Senior signal:** Separate user-safe messages, logs, metrics, and retry classification; preserve causal chains and avoid PII.

> **Common trap:** Creating GenericApplicationException or exposing database error messages directly to clients.
