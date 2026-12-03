---
title: Java Basics
order: 1
---

## Explain the usage of Java packages.

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

This is a way to organize files when a project consists of multiple modules. It also helps resolve naming conflicts when different packages have classes with the same names. Packages access level also allows you to protect data from being used by the non-authorized classes.

**Another way to put it:**

Packages are a way to organize files in java when a project consists of more than one module. It helps in resolving name conflicts when different modules have classes with the same names.

## What comes to mind when you hear about a young generation in Java?

<!-- source: core java interview que...docx -->

Garbage collection.

## What comes to mind when someone mentions a shallow copy in Java?

<!-- source: core java interview que...docx -->

Object cloning.

## What are the static fields & static Methods?

<!-- source: core java interview que...docx -->

If a field or method defined as a static, there is only one copy for entire class, rather than one copy for each instance of class. static method cannot accecss non-static field or call non-static method

Example Java Code

```java
static int counter = 0;
```

A public static field or method can be accessed from outside the class using either the usual notation:

Java-class-object.field-or-method-name

or using the class name instead of the name of the class object:

Java- class-name.field-or-method-name

## What are the Final fields & Final Methods?

<!-- source: core java interview que...docx -->

Fields and methods can also be declared final. A final method cannot be overridden in a subclass. A final field is like a constant: once it has been given a value, it cannot be assigned to again.

Java Code

```java
private static final int MAXATTEMPTS = 10;
```

## Describe the wrapper classes in Java?

<!-- source: core java interview que...docx -->

Wrapper class is wrapper around a primitive data type. An instance of a wrapper class contains, or wraps, a primitive value of the corresponding type.

Following table lists the primitive types and the corresponding wrapper classes:

```xml
<table style="width:32%;">
<colgroup>
<col style="width: 12%" />
<col style="width: 20%" />
</colgroup>
<thead>
<tr>
```

<th style="text-align: center;"><blockquote>

```xml
<p><strong>Primitive</strong></p>
</blockquote></th>
```

<th style="text-align: center;"><blockquote>

```xml
<p><strong>Wrapper</strong></p>
</blockquote></th>
</tr>
</thead>
<tbody>
<tr>
```

<td style="text-align: center;"><blockquote>

```xml
<p>boolean</p>
</blockquote></td>
```

<td style="text-align: center;"><blockquote>

```xml
<p>java.lang.Boolean</p>
</blockquote></td>
</tr>
<tr>
```

<td style="text-align: center;"><blockquote>

```xml
<p>byte</p>
</blockquote></td>
```

<td style="text-align: center;"><blockquote>

```xml
<p>java.lang.Byte</p>
</blockquote></td>
</tr>
<tr>
```

<td style="text-align: center;"><blockquote>

```xml
<p>char</p>
</blockquote></td>
```

<td style="text-align: center;"><blockquote>

```xml
<p>java.lang.Character</p>
</blockquote></td>
</tr>
<tr>
```

<td style="text-align: center;"><blockquote>

```xml
<p>double</p>
</blockquote></td>
```

<td style="text-align: center;"><blockquote>

```xml
<p>java.lang.Double</p>
</blockquote></td>
</tr>
<tr>
```

<td style="text-align: center;"><blockquote>

```xml
<p>float</p>
</blockquote></td>
```

<td style="text-align: center;"><blockquote>

```xml
<p>java.lang.Float</p>
</blockquote></td>
</tr>
<tr>
```

<td style="text-align: center;"><blockquote>

```xml
<p>int</p>
</blockquote></td>
```

<td style="text-align: center;"><blockquote>

```xml
<p>java.lang.Integer</p>
</blockquote></td>
</tr>
<tr>
```

<td style="text-align: center;"><blockquote>

```xml
<p>long</p>
</blockquote></td>
```

<td style="text-align: center;"><blockquote>

```xml
<p>java.lang.Long</p>
</blockquote></td>
</tr>
<tr>
```

<td style="text-align: center;"><blockquote>

```xml
<p>short</p>
</blockquote></td>
```

<td style="text-align: center;"><blockquote>

```xml
<p>java.lang.Short</p>
</blockquote></td>
</tr>
<tr>
```

<td style="text-align: center;"><blockquote>

```xml
<p>void</p>
</blockquote></td>
```

<td style="text-align: center;"><blockquote>

```xml
<p>java.lang.Void</p>
</blockquote></td>
</tr>
</tbody>
</table>
```

## How are Observer and Observable used?

<!-- source: core java interview que...docx -->

Objects that subclass the Observable class maintain a list of observers. When an Observable object is updated it invokes the update() method of each of its observers to notify the observers that it has changed state. The Observer interface is implemented by objects that observe Observable objects.

## What's new with the stop(), suspend() and resume() methods in JDK 1.2?

<!-- source: core java interview que...docx -->

The stop(), suspend() and resume() methods have been deprecated in JDK 1.2.

## Is null a keyword?

<!-- source: core java interview que...docx -->

The null value is not a keyword.

.

## Which characters may be used as the second character of an identifier, but not as the first character of an identifier?

<!-- source: core java interview que...docx -->

The digits 0 through 9 may not be used as the first character of an identifier but they may be used after the first character of an identifier.

## How does Java handle integer overflows and underflows?

<!-- source: core java interview que...docx -->

It uses those low order bytes of the result that can fit into the size of the type allowed by the operation.

## What is the difference between the >> and >>> operators?

<!-- source: core java interview que...docx -->

The \>\> operator carries the sign bit when shifting right. The \>\>\> zero-fills bits that have been shifted out.

## How many bits are used to represent Unicode, ASCII, UTF-16, and UTF-8 characters?

<!-- source: core java interview que...docx -->

Unicode requires 16 bits and ASCII require 7 bits. Although the ASCII character set uses only 7 bits, it is usually represented as 8 bits. UTF-8 represents characters using 8, 16, and 18 bit patterns. UTF-16 uses 16-bit and larger bit patterns.

## What is the difference between yielding and sleeping?

<!-- source: core java interview que...docx -->

When a task invokes its yield() method, it returns to the ready state. When a task invokes its sleep() method, it returns to the waiting state.

## Is sizeof a keyword?

<!-- source: core java interview que...docx -->

The sizeof operator is not a keyword.

## What are wrapped classes?

<!-- source: core java interview que...docx -->

Wrapped classes are classes that allow primitive types to be accessed as objects.

## What restrictions are placed on the location of a package statement within a source code file?

<!-- source: core java interview que...docx -->

A package statement must appear as the first line in a source code file (excluding blank lines and comments).

## What is the difference between preemptive scheduling and time slicing?

<!-- source: core java interview que...docx -->

Under preemptive scheduling, the highest priority task executes until it enters the waiting or dead states or a higher priority task comes into existence. Under time slicing, a task executes for a predefined slice of time and then reenters the pool of ready tasks. The scheduler then determines which task should execute next, based on priority and other factors.

## What is a native method?

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

A native method is a method that is implemented in a language other than Java.

## Can a for statement loop indefinitely?

<!-- source: core java interview que...docx -->

```java
Yes, a for statement can loop indefinitely. For example, consider the following: for(;;) ;
```

## What are order of precedence and associativity, and how are they used?

<!-- source: core java interview que...docx -->

Order of precedence determines the order in which operators are evaluated in expressions. Associatity determines whether an expression is evaluated left-to-right or right-to-left

## What is a task's priority and how is it used in scheduling?

<!-- source: core java interview que...docx -->

A task's priority is an integer value that identifies the relative order in which it should be executed with respect to other tasks. The scheduler attempts to schedule higher priority tasks before lower priority tasks.

## What is the range of the short type?

<!-- source: core java interview que...docx -->

The range of the short type is -(2^15) to 2^15 - 1.

## What is the range of the char type?

<!-- source: core java interview que...docx -->

The range of the char type is 0 to 2^16 - 1.

## What is the purpose of finalization?

<!-- source: core java interview que...docx -->

The purpose of finalization is to give an unreachable object the opportunity to perform any cleanup processing before the object is garbage collected.

## What is the difference between the Boolean & operator and the && operator?

<!-- source: core java interview que...docx -->

If an expression involving the Boolean & operator is evaluated, both operands are evaluated. Then the & operator is applied to the operand. When an expression involving the && operator is evaluated, the first operand is evaluated. If the first operand returns a value of true then the second operand is evaluated. The && operator is then applied to the first and second operands. If the first operand evaluates to false, the evaluation of the second operand is skipped.

## What is the argument type of a program's main() method?

<!-- source: core java interview que...docx -->

A program's main() method takes an argument of the String\[\] type.

## Which Java operator is right associative?

<!-- source: core java interview que...docx -->

The = operator is right associative.

## Can a double value be cast to a byte?

<!-- source: core java interview que...docx -->

Yes, a double value can be cast to a byte.

## What is the difference between a break statement and a continue statement?

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

A break statement results in the termination of the statement to which it applies (switch, for, do, or while). A continue statement is used to end the current loop iteration and return control to the loop statement.

**Another way to put it:**

When continue statement is applied it prematurely completes the iteration of a loop.  
When break statement is applied it causes the entire loop to be abandoned.

## How are commas used in the initialization and iteration parts of a for statement?

<!-- source: core java interview que...docx -->

Commas are used to separate multiple statements within the initialization and iteration parts of a for statement.

## How are Java source code files named?

<!-- source: core java interview que...docx -->

A Java source code file takes the name of a public class or interface that is defined within the file. A source code file may contain at most one public class or interface. If a public class or interface is defined within a source code file, then the source code file must take the name of the public class or interface. If no public class or interface is defined

within a source code file, then the file must take on a name that is different than its classes and interfaces. Source code files use the .java extension.

## If a variable is declared as private, where may the variable be accessed?

<!-- source: core java interview que...docx -->

A private variable may only be accessed within the class in which it is declared.

## What is the % operator?

<!-- source: core java interview que...docx -->

It is referred to as the modulo or remainder operator. It returns the remainder of dividing the first operand by the second operand.

## Is the ternary operator written x : y? z or x? y : z?

<!-- source: core java interview que...docx -->

It is written x ? y : z.

## How is rounding performed under integer division?

<!-- source: core java interview que...docx -->

The fractional part of the result is truncated. This is known as rounding toward zero.

## For which statements does it make sense to use a label?

<!-- source: core java interview que...docx -->

The only statements for which it makes sense to use a label are those statements that can enclose a break or continue statement.

## Is &&= a valid Java operator?

<!-- source: core java interview que...docx -->

No, it is not.

## Name the eight primitive Java types.

<!-- source: core java interview que...docx -->

The eight primitive types are byte, char, short, int, long, float, double, and boolean.

## Is "abc" a primitive value?

<!-- source: core java interview que...docx -->

The String literal "abc" is not a primitive value. It is a String object.

## What restrictions are placed on the values of each case of a switch statement?

<!-- source: core java interview que...docx -->

During compilation, the values of each case of a switch statement must evaluate to a value that can be promoted to an int value.

## What is the difference between a while statement and a dostatement?

<!-- source: core java interview que...docx -->

A while statement checks at the beginning of a loop to see whether the next loop iteration should occur. A do statement checks at the end of a loop to see whether the next iteration of a loop should occur. The do statement will always execute the body of a loop at least once.

## Which Math method is used to calculate the absolute value of a number?

<!-- source: core java interview que...docx -->

The abs() method is used to calculate absolute values.

## If a method is declared as protected, where may the method be accessed?

<!-- source: core java interview que...docx -->

A protected method may only be accessed by classes or interfaces of the same package or by subclasses of the class in which it is declared.

## Which non-Unicode letter characters may be used as the first character of an identifier?

<!-- source: core java interview que...docx -->

The non-Unicode letter characters \$ and \_ may appear as the first character of an identifier

## What is casting?

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

There are two types of casting, casting between primitive numeric types and casting between object references. Casting between numeric types is used to convert larger values, such as double values, to smaller values, such as byte values. Casting between object references is used to refer to an object by a compatible class, interface, or array type reference.

## What is the return type of a program's main() method?

<!-- source: core java interview que...docx -->

A program's main() method has a void return type.

## What is the difference between a field variable and a local variable?

<!-- source: core java interview que...docx -->

A field variable is a variable that is declared as a member of a class. A local variable is a variable that is declared local to a method.

## What are the legal operands of the instance of operator?

<!-- source: core java interview que...docx -->

The left operand is an object reference or null value and the right operand is a class, interface, or array type.

## What are E and PI?

<!-- source: core java interview que...docx -->

E is the base of the natural logarithm and PI is mathematical value pi.

## Are true and false keywords?

<!-- source: core java interview que...docx -->

The values true and false are not keywords.

## What is a void return type?

<!-- source: core java interview que...docx -->

A void return type indicates that a method does not return a value.

## What is your platform's default character encoding?

<!-- source: core java interview que...docx -->

If you are running Java on English Windows platforms, it is probably Cp1252. If you are running Java on English Solaris platforms, it is most likely 8859_1..

## Which package is always imported by default?

<!-- source: core java interview que...docx -->

The java.lang package is always imported by default.

## What is a compilation unit?

<!-- source: core java interview que...docx -->

A compilation unit is a Java source code file.

## What is numeric promotion?

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

Numeric promotion is the conversion of a smaller numeric type to a larger numeric type, so that integer and floating-point operations may take place. In numerical promotion, byte, char, and short values are converted to int values. The int values are also converted to long values, if necessary. The long and float values are converted to double values, as required.

## To what value is a variable of the boolean type automatically initialized?

<!-- source: core java interview que...docx -->

The default value of the boolean type is false.

## What is the purpose of a statement block?

<!-- source: core java interview que...docx -->

A statement block is used to organize a sequence of statements as a single statement group.

## What is the difference between an if statement and a switch statement?

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

If statement is used to select from two alternatives. It uses a boolean expression to decide which alternative should be executed. The expression in if must be a boolean value.  The switch statement is used to select from multiple alternatives.  The case values must be promoted to an  to int value.

## Why do we need public static void main(String args[]) method in Java

<!-- source: core java interview que...docx -->

We need

- public: The method can be accessed outside the class / package

- static: You need not have an instance of the class to access the method

- void: Your application need not return a value, as the JVM launcher would return the value when it exits

- main(): This is the entry point for the application

If the main() was not static, you would require an instance of the class in order to execute the method.  
If this is the case, what would create the instance of the class? What if your class did not have a public constructor?

## What is the difference between parameters and arguments

<!-- source: core java interview que...docx -->

While defining method, variables passed in the method are called parameters. While using those methods, values passed to those variables are called arguments.

## What is reflection in java

<!-- source: core java interview que...docx -->

Reflection allows Java code to discover information about the fields, methods and constructors of loaded classes and to dynamically invoke them

## What are parsers

<!-- source: core java interview que...docx -->

Parsers are used for processing XML documents. There are 2 types of parsers DOM parser and SAX Parser

## Difference between SAX and DOM parser

<!-- source: core java interview que...docx -->

DOM parsers are Object based and SAX parsers are event based  
DOM parsers creates Tree in the memory whereas SAX parser does not and hence it is faster than DOM  
DOM parser are useful when we have to modify the XML, with SAX parser you cannot modify the xml, it is read only

## What are virtual function

<!-- source: core java interview que...docx -->

In OOP when a derived class inherits from a base class, an object of the derived class may be referred to (or cast) as either being the base class type or the derived class type. If there are base class functions overridden by the derived class, a problem then arises when a derived object has been cast as the base class type. When a derived object is referred to as being of the base's type, the desired function call behavior is ambiguous.

The distinction between virtual and not virtual is provided to solve this issue. If the function in question is designated "virtual" then the derived class's function would be called (if it exists). If it is not virtual, the base class's function would be called.

## Does java support virtual functions

<!-- source: core java interview que...docx -->

No java does not support virtual functions direclty like in C++, but it supports using Abstract class and interfaces

## What is *instanceOf* operator used for

<!-- source: core java interview que...docx -->

It is used to if an object can be cast into a specific type without throwing Class cast exception

## What is the difference between Authentication and Authorization

<!-- source: core java interview que...docx -->

Authentication is a process for verifying that an individual is who they say they are. Authorization is an additional level of security, and it means that a particular user (usually authenticated), may have access to a particular resource say record, file, directory or script.

### Language Fundamentals

## What types of values does boolean variables take It only takes values true and false. Which primitive datatypes are signed.

<!-- source: core java interview que...docx -->

All except char and Boolean

## Is char type signed or unsigned

<!-- source: core java interview que...docx -->

char type is integral but unsigned. It range is 0 to 2^7-1

## What forms an integral literal can be

<!-- source: core java interview que...docx -->

decimal, octal and hexadecimal, hence example it can be 28, 034 and 0x1c respectively

## What is the default value of Boolean

<!-- source: core java interview que...docx -->

False

## Why is the main method static

<!-- source: core java interview que...docx -->

So that it can be invoked without creating an instance of that class

## When are automatic variable initialized

<!-- source: core java interview que...docx -->

Automatic variable have to be initialized explicitly

## How is an argument passed in java, by copy or by reference

<!-- source: core java interview que...docx -->

If the variable is primitive datatype then it is passed by copy.  
If the variable is an object then it is passed by reference

## What are different types of operators in java

<!-- source: core java interview que...docx -->

Uniary ++, --, +, -, \|, ~, ()  
Arithmetic \*, /, %,+, -  
Shift \<\<, \>\>, \>\>\>  
Comparison =, instanceof, = =,!=Bitwise &, ^, \|Short Circuit &&, \|\|Ternary ?:Assignment =

## How does bitwise (~) operator work

<!-- source: core java interview que...docx -->

It converts all the 1 bits in a binary value to 0s and all the 0 bits to 1s, e.g 11110000 coverts to 00001111

## What is a modulo operator %

<!-- source: core java interview que...docx -->

This operator gives the value which is related to the remainder of a divisione.g x=7%4 gives remainder 3 as an answer

## Can shift operators be applied to float types.

<!-- source: core java interview que...docx -->

No, shift operators can be applied only to integer or long types

## What happens to the bits that fall off after shifting

<!-- source: core java interview que...docx -->

They are discarded

## What values of the bits are shifted in after the shift

<!-- source: core java interview que...docx -->

In case of signed left shift \>\> the new bits are set to zero But in case of signed right shift it takes the value of most significant bit before the shift, that is if the most significant bit before shift is 0 it will introduce 0, else if it is 1, it will introduce 1

### Modifiers

## What are access modifiers

<!-- source: core java interview que...docx -->

These public, protected and private, these can be applied to class, variables, constructors and methods. But if you don't specify an access modifier then it is considered as Friendly

## Can protected or friendly features be accessed from different packages

<!-- source: core java interview que...docx -->

No when features are friendly or protected they can be accessed from all the classes in that package but not from classes in another package

## How can you access protected features from another package

<!-- source: core java interview que...docx -->

You can access protected features from other classes by subclassing the that class in another package, but this cannot be done for friendly features

## Explain modifier final

<!-- source: core java interview que...docx -->

Final can be applied to classes, methods and variables and the features cannot be changed. Final class cannot be subclassed, methods cannot be overridden

## Where can static modifiers be used

<!-- source: core java interview que...docx -->

They can be applied to variables, methods and even a block of code, static methods and variables are not associated with any instance of class

## What is static initializer code

<!-- source: core java interview que...docx -->

A class can have a block of initializer code that is simply surrounded by curly braces and labeled as static e.g.

```java
public class Demo{
static int =10;
static{
System.out.println(“Hello world');
}
}
```

And this code is executed exactly once at the time of class load

Where is native modifier used It can refer only to methods and it indicates that the body of the method is to be found else where and it is usually written in non java language

## What are the four general cases for Conversion and Casting

<!-- source: core java interview que...docx -->

Conversion of primitives  
Casting of primitives  
Conversion of object references  
Casting of object references

## When can conversion happen

<!-- source: core java interview que...docx -->

It can happen during

Assignment  
Method call  
Arithmetic promotion

## What are the rules for primitive assignment and method call conversion

<!-- source: core java interview que...docx -->

A boolean can not be converted to any other type  
A non Boolean can be converted to another non boolean type, if the conversion is widening conversion  
A non Boolean cannot be converted to another non boolean type, if the conversion is narrowing conversion  
See figure below for simplicity

## What are the rules for primitive arithmetic promotion conversion

<!-- source: core java interview que...docx -->

For Unary operators :

If operant is byte, short or a char it is converted to an int  
If it is any other type it is not converted

For binary operands :

If one of the operands is double, the other operand is converted to double  
Else If one of the operands is float, the other operand is converted to float  
Else If one of the operands is long, the other operand is converted to long  
Else both the operands are converted to int

## What are the rules for casting primitive types

<!-- source: core java interview que...docx -->

You can cast any non Boolean type to any other non boolean type  
You cannot cast a boolean to any other type; you cannot cast any other type to a boolean

## What is the difference between while and do while loop

<!-- source: core java interview que...docx -->

Do while loop walways executes the body of the loop at least once, since the test is performed at the end of the body

## What happens when the run() method returns

<!-- source: core java interview que...docx -->

When the run() method returns, the thread has finished its task and is considered dead. You can't restart a dead thread. You can call the methods of dead thread

## What is the range of priority integer

<!-- source: core java interview que...docx -->

It is from 1 to 10. 10 beings the highest priority and 1 being the lowest

## What is the advantage of yielding

<!-- source: core java interview que...docx -->

It allows a time consuming thread to permit other threads to execute

## What is preemptive scheduling

<!-- source: core java interview que...docx -->

In preemptive scheduling there are only two ways for the thread to leave the running state without ecplicitly calling wait() or suspended() It can cease t be ready to execute ()by calling a blocking I/O method). It can get moved out by CPU by a higher priorit thread that becomes ready to execute

## What is non-preemptive or Time sliced or round robin scheduling

<!-- source: core java interview que...docx -->

With time slicing the thread is allowd to execute for a limited amount of time. It is then moved to ready state, where it must contend with all the other ready threads.

## What is the ultimate ancestor of all java classes

<!-- source: core java interview que...docx -->

Object class is the ancestor of all the java classes

## What is the difference between “= =” and “equals()”

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

“= =” does shallow comparison, It retuns true if the two object points to the same address in the memory, i.e if the same the same reference  
“equals()” does deep comparison, it checks if the values of the data in the object are same

**Another way to put it:**

The equals method can be considered to perform a deep comparison of the value of an object, whereas the == operator performs a shallow comparison.  If we are not overriding the equals method both will give the same result. == will is used to compare the object references. It is used to check whether two objects are points to the same reference.

## Tell me something about Arrays

<!-- source: core java interview que...docx -->

Arrays are fast to access, but are inefficient if the number of elements grow and if you have to insert or delete an element

## What is a the difference between System.err and System.out

<!-- source: MyCoreJavaQuestion.doc -->

We can redirect System.out to another file but we cannot redirect System.err stream

## What is static?

<!-- source: MyCoreJavaQuestion.doc -->

static means one per class.  static variables are created when the class loads. They are associated with the class.  In order to access a static we don't need objects. We can directly access static methods and variable by calling classname.variablename.

## What is the difference between static and non static variables?

<!-- source: MyCoreJavaQuestion.doc -->

A static variable is associated with the class as a whole rather than with specific instances of a class. There will be only one value for static variable for all instances of that class.  Non-static variables take on unique values with each object instance.

## What is the difference between the prefix and postfix forms of the ++ operator?

<!-- source: MyCoreJavaQuestion.doc -->

The prefix form first performs the increment operation and then returns the value of the increment operation. The postfix form first returns the current value of the expression and then performs the increment operation on that value.

## What is final?

<!-- source: MyCoreJavaQuestion.doc -->

A final is a keyword in java. If final keyword is applied to a variable, then the variable will become a constant. If it applied to method, sub classes cannot override the method. If final keyword is applied to a class we cannot extend from that class.

## Why java is said to be pass-by-value?

<!-- source: MyCoreJavaQuestion.doc -->

When assigning an object to a variable, we are actually assigning the memory address of that object to the variable. So the value passed is actually the memory location of the object. This results in object aliasing, meaning you can have many variables referring to the same object on the heap.

**In more depth:**

Java is always pass-by-value. For an object variable, the value being copied is the reference value. Both caller and callee may therefore refer to the same object and observe mutations to that object, but reassigning the parameter changes only the callee's local copy of the reference.

This distinction matters when designing APIs. Mutating a supplied collection creates aliasing and hidden side effects. Defensive copies or immutable value objects make ownership explicit.

```java
static void update(StringBuilder b) {
    b.append("-changed"); // caller observes mutation
    b = new StringBuilder("new"); // caller does not observe reassignment
}

StringBuilder value = new StringBuilder("original");
update(value);
System.out.println(value); // original-changed
```

> **Senior signal:** Connect the rule to aliasing, defensive copying, and why an immutable parameter is easier to reason about across threads.

> **Common trap:** Saying objects are passed by reference because their state can be mutated inside a method.

## What is JIT?

<!-- source: MyCoreJavaQuestion.doc -->

JIT stands for Just In Time compiler. It compiles java byte code to native code.

## What is a Dictionary?

<!-- source: MyCoreJavaQuestion.doc -->

Dictionary is a parent class for any class that maps keys to values., In a dictionary every key is associated with at most one value.

## What is static initializer block? What is its use?

<!-- source: MyCoreJavaQuestion.doc -->

A static initializer block is a block of code that declares with the static keyword. It normally contains the block of code that must execute at the time of class loading. The static initializer block will execute only once at the time of loading the class only.

## What is the security mechnaism used in java?

<!-- source: MyCoreJavaQuestion.doc -->

Java uses sand box security model.

## What is sandbox?

<!-- source: MyCoreJavaQuestion.doc -->

A sandbox is a security mechanism for safely running programs. The sandbox typically provides a tightly-controlled set of resources for guest programs to run in, such as scratch space on disk and memory.

## What are the differences between JIT and HotSpot?

<!-- source: MyCoreJavaQuestion.doc -->

The Hotspot VM is a collection of techniques, the most important of which is called adaptive optimization. The original JVMs interpreted byte codes one at a time. Second-generation JVMs added a JIT compiler, which compiles each method to native code upon first execution, then executes the native code. Thereafter, whenever the method is called, the native code is executed. The adaptive optimization technique used by Hotspot is a hybrid approach, one that combines byte code interpretation and run-time compilation to native code. Hotspot, unlike a regular JIT compiling VM, doesn't do "premature optimization"

## What is the use of assert keyword

<!-- source: MyCoreJavaQuestion.doc -->

Assert keyword validates certain expressions. It replaces the if block effectively and throws an AssertionError on failure. The assert keyword should be used only for critical arguments (means without that the method does nothing).

## Explain Java generics, PECS, and type erasure.

Generics provide compile-time type safety. PECS means producer extends, consumer super: if a method only reads values as T, accept ? extends T; if it writes T values, accept ? super T. An invariant List\<Dog\> is not a List\<Animal\>, because otherwise someone could insert a Cat into it.

Java implements generics with type erasure, so most generic type parameters are not available as concrete runtime types. That is why I cannot create new T(), use instanceof List\<String\>, or create a generic array safely. Frameworks recover generic information from declared fields, methods, signatures, or explicit TypeReference-style tokens where metadata is still available.

I keep public generic APIs simple. Excessive wildcards can make code correct but unreadable, so I place variance at method boundaries and use clear domain types internally.

**Likely follow-up questions:**

- Why can List\<Integer\> be passed to List\<? extends Number\> but not modified?
- What is a bridge method?
- How do JSON libraries deserialize List\<MyType\> despite erasure?

> **Senior signal:** Use a concrete read/write example. The interviewer is checking reasoning, not memorized syntax.

## What are the equals and hashCode rules, and why do they matter for JPA entities?

The equals contract is reflexive, symmetric, transitive, consistent, and false for null. Equal objects must have the same hash code. Fields used by equals and hashCode should not change while an object is stored in a HashMap or HashSet, otherwise the object may become unreachable in the expected bucket.

For JPA entities, generated database IDs are null before persistence and assigned later, so basing hashCode directly on a mutable generated ID can break sets. Options include using an immutable natural business key when one truly exists, using identity semantics for entities, or following a carefully tested Hibernate-compatible pattern. I do not include lazy collections in equality because it can trigger queries, recursion, and unstable behavior.

Value objects are different: all immutable value fields normally participate in equality.

**Likely follow-up questions:**

- Why can a mutable key disappear from a HashMap?
- Should two transient JPA entities with null IDs be equal?
- What problems can Lombok @Data cause on entities?

> **Senior signal:** Separate entity identity from value-object equality. That distinction is more important than presenting one universal code recipe.

## What exactly does final mean for variables, methods, and classes?

A final variable can be assigned once. For a reference, final prevents reassignment but does not make the referenced object immutable. A final method cannot be overridden. A final class cannot be subclassed. Blank final fields can be assigned in every constructor or initializer path.

Final fields also participate in the Java Memory Model's initialization-safety guarantees when the object is properly constructed and does not leak during construction. This is one reason immutable objects with final fields are easier to publish safely.

```java
final List<String> names = new ArrayList<>();
names.add("A"); // valid: the list is still mutable
// names = new ArrayList<>(); // compile error: reference cannot change
```

> **Senior signal:** Separate final reference semantics from immutability and mention safe construction rather than claiming final alone makes an object thread-safe.

> **Common trap:** Saying a final collection cannot be modified.

## Why use an enum instead of integer or string constants, and how can an enum implement behavior?

Enums are type-safe singleton instances with identity, ordering, names, and compiler-checked switch support. They prevent invalid arbitrary values and can own fields, constructors, methods, and constant-specific behavior. EnumSet and EnumMap provide compact, efficient collections keyed by enum values.

Do not persist ordinal values because reordering constants changes meaning. Persist a stable external code and map it explicitly. Also avoid using an enum when the set of values must be extended independently by plugins or configuration.

```java
enum DiscountType {
    NONE { Money apply(Money m) { return m; } },
    TEN_PERCENT { Money apply(Money m) { return m.multiply(0.90); } };

    abstract Money apply(Money amount);
}
```

> **Senior signal:** Discuss stable persistence codes, EnumSet/EnumMap, and when Strategy objects are more extensible than an enum.

> **Common trap:** Persisting ordinal() or assuming enum constants can be dynamically added at runtime.

## What is the difference between == and equals, and when is identity comparison correct?

For primitives, == compares values after numeric promotion rules. For references, == compares whether both references denote the same object or are both null. equals is a virtual method intended for logical equality; Object.equals defaults to identity unless overridden.

Identity comparison is correct for enum constants, sentinel objects deliberately defined by identity, or when checking whether two references point to the same instance for synchronization or graph algorithms. For value objects, use a well-defined equals contract and be explicit about which fields represent identity.

```java
String a = new String("java");
String b = new String("java");
System.out.println(a == b); // false
System.out.println(a.equals(b)); // true
```

> **Senior signal:** Explain entity identity versus value equality and why equality rules should remain stable while an object is used as a map key.

> **Common trap:** Using == for strings because literals sometimes appear to work due to interning.

## Explain the equals and hashCode contract and what breaks when a mutable key changes.

equals must be reflexive, symmetric, transitive, consistent, and false for null. Equal objects must produce equal hash codes, although unequal objects may collide. Hash-based collections first choose a bucket from the hash and then use equality to identify the entry.

If fields used by equals or hashCode change after insertion, the key may reside in a bucket that no longer matches its current hash. A lookup can fail even though iteration still shows the key. Prefer immutable keys and base equality on stable identity or immutable value state.

```java
record CustomerId(String value) {
    CustomerId {
        if (value == null || value.isBlank()) {
            throw new IllegalArgumentException("value is required");
        }
    }
}

Map<CustomerId, String> customers = new HashMap<>();
customers.put(new CustomerId("C-42"), "Kundan");
```

> **Senior signal:** Mention symmetry problems with inheritance and consider composition, final value types, or canEqual-style designs for equality-sensitive hierarchies.

> **Common trap:** Overriding equals without hashCode or including a database-generated identifier that changes after persistence.

## What autoboxing and wrapper-caching bugs appear in production code?

Autoboxing converts between primitives and wrappers, but wrappers can be null and unboxing null throws NullPointerException. Wrapper equality with == compares references. Some boxed values are cached, so small integers may appear identical while larger ones do not. The exact permitted cache range is an implementation detail beyond the required minimums.

Boxing in hot loops, generic collections, streams, or varargs can create allocation and GC pressure. Prefer primitive types and primitive-specialized streams or collections where profiling shows it matters. Use equals or primitive comparison for numeric content.

```java
Integer a = 127;
Integer b = 127;
Integer x = 1000;
Integer y = 1000;
System.out.println(a == b); // often true because of cache
System.out.println(x == y); // typically false
System.out.println(x.equals(y)); // true
```

> **Senior signal:** Mention nullable database columns and APIs where Integer is necessary, then isolate null handling at boundaries.

> **Common trap:** Depending on wrapper identity or forgetting that unboxing a null Boolean in an if statement fails.

## Explain generic invariance and the PECS rule.

Java generics are invariant: List\<Integer\> is not a subtype of List\<Number\>, because adding a Double through a List\<Number\> reference would corrupt the integer list. Wildcards express variance at use sites. ? extends T is a producer you can safely read as T but generally cannot add to. ? super T is a consumer to which you can add T, while reads are only known as Object.

PECS means Producer Extends, Consumer Super. Use the least restrictive signature that remains type-safe, but avoid wildcards in return types when they make callers harder to use.

```java
static <T> void copy(
    List<? extends T> source,
    List<? super T> destination) {
    for (T item : source) {
        destination.add(item);
    }
}
```

> **Senior signal:** Explain that variance is about how a reference is used, not an intrinsic property of List itself.

> **Common trap:** Trying to add a value to List\<? extends Number\> or saying ? means Object.

## What is type erasure, and what limitations or heap-pollution risks does it create?

Most generic type information is erased from runtime class representations. The compiler inserts casts, may generate bridge methods, and checks generic correctness at compile time. As a result, you cannot create new T(), test instanceof List\<String\>, create generic arrays directly, or overload methods whose signatures erase to the same form.

Heap pollution occurs when a variable of a parameterized type refers to data that violates its type promise, commonly through raw types, unchecked casts, or generic varargs. The failure may appear far from the unsafe operation. Confine unavoidable unchecked code, validate it, and annotate only when the implementation is genuinely safe.

```java
@SafeVarargs
static <T> List<T> immutableList(T... values) {
    // Safe only because the array is not exposed or written with another type.
    return List.of(values);
}
```

> **Senior signal:** Mention bridge methods, reifiable types, raw-type migration, and why @SafeVarargs is a promise requiring review.

> **Common trap:** Claiming all generic information disappears from reflection or suppressing unchecked warnings across an entire class.

## How do reflection, annotations, and dynamic proxies work, and what are their trade-offs?

Reflection inspects classes, members, annotations, and generic metadata and can invoke operations dynamically. Annotations are metadata whose retention determines whether they exist in source, class files, or runtime reflection. JDK dynamic proxies implement interfaces through an InvocationHandler; bytecode-generation libraries can proxy classes with additional constraints.

Frameworks use these mechanisms for dependency injection, serialization, ORM, interception, and testing. Costs include startup scanning, access restrictions, harder static analysis, proxy self-invocation surprises, and less obvious call stacks. Modern JVMs can optimize repeated reflective paths, but generated accessors or MethodHandle-based designs may be preferable for hot code.

```java
PaymentGateway proxy = (PaymentGateway) Proxy.newProxyInstance(
    PaymentGateway.class.getClassLoader(),
    new Class<?>[]{PaymentGateway.class},
    (obj, method, args) -> timed(method, () -> method.invoke(target, args)));
```

> **Senior signal:** Explain proxy boundaries, interface versus subclass proxies, metadata caching, module access, and how exceptions are wrapped.

> **Common trap:** Blaming reflection for all framework overhead or assuming an internal method call always passes through a proxy.
