---
title: JVM, Class Loading & Memory
order: 9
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
