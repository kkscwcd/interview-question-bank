---
title: OOP Concepts
order: 2
---

## What is polymorphism?

<!-- source: OOPS Concept.docx; MyCoreJavaQuestion.doc -->

Polymorphism** gives us the ultimate flexibility in extensibility. The abiltiy to define more than one function with the same name is called Polymorphism. In java,c++ there are two type of polymorphism: compile time polymorphism (overloading) and runtime polymorphism (overriding).

When you override methods, JVM determines the proper methods to call at the program’s run time, not at the compile time. Overriding occurs when a class method has the same name and signature as a method in parent class.

Overloading occurs when several methods have same names with

- Overloading is determined at the compile time.

- Different method signature and different number or type of parameters.

- Same method signature but different number of parameters.

- Same method signature and same number of parameters but of different type

Example of Overloading

```java
int add(int a,int b)
float add(float a,int b)
float add(int a ,float b)
void add(float a)
int add(int a)
void add(int a)                 //error conflict with the method int add(int a)
```

Example: Overloading

```java
Class BookDetails{
            String title;
            String publisher;
            float price;
setBook(String title){
}
setBook(String title, String publisher){
}
setBook(String title, String publisher,float price){
}
}
```

Example: Overriding

```java
class BookDetails{
            String title;
setBook(String title){ }
}
class ScienceBook extends BookDetails{
```

setBook(String title){}                                             //overriding

setBook(String title, String publisher,float price){ }  //overloading

```java
}
```

**Another way to put it:**

It is the ability of an object to behave differently on different situations for the same message.You can declare a super type variable which is able to refer any subtype at runtime.

## What is inheritance?

<!-- source: OOPS Concept.docx -->

Inheritance is the property which allows a Child class to inherit some properties from its parent class. In Java this is achieved by using extends keyword. Only properties with access modifier public and protected can be accessed in child class.

```java
public class Parent{
public String parentName;
public int parentage;
public String familyName;
}
public class Child extends Parent{
public String childName;
public int childAge;
public void printMyName(){
System.out.println(“ My name is “+ chidName+” “ +familyName)
}
}
```

In above example the child has inherit its family name from the parent class just by inheriting the class.

## What is multiple inheritance and does java support?

<!-- source: OOPS Concept.docx -->

If a child class inherits the property from multiple classes is known as multiple inheritance.  
Java does not allow to extend multiple classes but to overcome this problem it allows to implement multiple Interfaces.

## What is abstraction?

<!-- source: OOPS Concept.docx -->

Abstraction is way of converting real world objects in terms of class. For example creating a class Vehicle and injecting properties into it. E.g

```java
public class Vehicle {
public String colour;
public String model;
}
```

## What is encapsulation?

<!-- source: OOPS Concept.docx -->

The encapsulation is achieved by combining the methods and attribute into a class. The class acts like a container encapsulating the properties. The users are exposed mainly public methods.The idea behind is to hide how thinigs work and just exposing the requests a user can do.

## How do you know if an explicit object casting is needed?

<!-- source: core java interview que...docx -->

If you assign a superclass object to a variable of a subclass's data type, you need to do explicit casting. For example:

```java
Object a; Customer b; b = (Customer) a;
```

When you assign a subclass to a variable having a supeclass type, the casting is performed automatically.

## What's the difference between constructors and other methods?

<!-- source: core java interview que...docx -->

Constructors must have the same name as the class and can not return a value. They are only called once while regular methods could be called many times.

## Can you call one constructor from another if a class has multiple constructors

<!-- source: core java interview que...docx -->

Yes. Use this() syntax.

## If a class is located in a package, what do you need to change in the OS environment to be able to use it?

<!-- source: core java interview que...docx -->

You need to add a directory or a jar file that contains the package directories to the CLASSPATH environment variable. Let's say a class Employee belongs to a package com.xyz.hr; and is located in the file c:\dev\com\xyz\hr\Employee.java. In this case, you'd need to add c:\dev to the variable CLASSPATH. If this class contains the method main(), you could test it from a command prompt window as follows:

c:\\java com.xyz.hr.Employee

## How can a subclass call a method or a constructor defined in a superclass?

<!-- source: core java interview que...docx -->

Use the following syntax: super.myMethod(); To call a constructor of the superclass, just write super(); in the first line of the subclass's constructor.

## You can create an abstract class that contains only abstract methods. On the other hand, you can create an interface that declares the same methods. So can you use abstract classes instead of interfaces?

<!-- source: core java interview que...docx -->

Sometimes. But your class may be a descendent of another class and in this case the interface is your only option.

## If you're overriding the method equals() of an object, which other method you might also consider?

<!-- source: core java interview que...docx -->

```java
hashCode()
```

## How would you make a copy of an entire Java object with its state?

<!-- source: core java interview que...docx -->

Have this class implement Cloneable interface and call its method clone().

## What access level do you need to specify in the class declaration to ensure that only classes from the same directory can access it?

<!-- source: core java interview que...docx -->

You do not need to specify any access level, and Java will use a default package access level .

## When you declare a method as abstract method?

<!-- source: core java interview que...docx -->

When i want child class to implement the behavior of the method.

## Can I call a abstract method from a non abstract method?

<!-- source: core java interview que...docx -->

Yes, We can call a abstract method from a Non abstract method in a Java abstract class

## What is the difference between an Abstract class and Interface in Java? or can you explain when you use Abstract classes?

<!-- source: core java interview que...docx -->

Abstract classes let you define some behaviors; they force your subclasses to provide others. These abstract classes will provide the basic funcationality of your applicatoin, child class which inherited this class will provide the funtionality of the abstract methods in abstract class. When base class calls this method, Java calls the method defined by the child class.

- An Interface can only declare constants and instance methods, but cannot implement default behavior.

- Interfaces provide a form of multiple inheritance. A class can extend only one other class.

- Interfaces are limited to public methods and constants with no implementation. Abstract classes can have a partial implementation, protected parts, static methods, etc.

- A Class may implement several interfaces. But in case of abstract class, a class may extend only one abstract class.

- Interfaces are slow as it requires extra indirection to find corresponding method in the actual class. Abstract classes are fast.

## What are the field/method access levels (specifiers) and class access levels?

<!-- source: core java interview que...docx -->

Each field and method has an access level:

- private: accessible only in this class

- (package): accessible only in this package

- protected: accessible only in this package and in all subclasses of this class

- public: accessible everywhere this class is available

**Similarly, each class has one of two possible access levels:**

- (package): class objects can only be declared and manipulated by code in this package

- public: class objects can be declared and manipulated by code in any package

## How do I deserilaize an Object?

<!-- source: core java interview que...docx -->

To deserialize an object, perform the following steps:

- Open an input stream  
- Chain it with the ObjectInputStream - Call the method readObject() and cast tthe returned object to the class that is being deserialized.  
- Close the streams

```java
Java Code try{ fIn= new FileInputStream("c:\emp.ser"); in = new ObjectInputStream(fIn); //de-serializing employee Employee emp = (Employee) in.readObject(); System.out.println("Deserialized " + emp.fName + " " + emp.lName + " from emp.ser "); }catch(IOException e){ e.printStackTrace(); }catch(ClassNotFoundException e){ e.printStackTrace(); }
```

## What is the purpose of the Runtime class?

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

The purpose of the Runtime class is to provide access to the Java runtime system.

## What is the Locale class?

<!-- source: core java interview que...docx -->

The Locale class is used to tailor program output to the conventions of a particular geographic, political, or cultural region.

## What must a class do to implement an interface?

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

It must identify the interface in its implements clause. Also it must provide definition for all the methods in the interface otherwise it must be declared abstract.

## What is an abstract method?

<!-- source: core java interview que...docx -->

An abstract method is a method whose implementation is deferred to a subclass.

## Can a Byte object be cast to a double value?

<!-- source: core java interview que...docx -->

No, an object cannot be cast to a primitive value.

## What is the Dictionary class?

<!-- source: core java interview que...docx -->

The Dictionary class provides the capability to store key-value pairs.

## When can an object reference be cast to an interface reference?

<!-- source: core java interview que...docx -->

An object reference be cast to an interface reference when the object implements the referenced interface.

## Which class is extended by all other classes?

<!-- source: core java interview que...docx -->

The Object class is extended by all other classes.

## If a class is declared without any access modifiers, where may the class be accessed?

<!-- source: core java interview que...docx -->

A class that is declared without any access modifiers is said to have package access. This means that the class can only be accessed by other classes and interfaces that are defined within the same package.

## What is the SimpleTimeZone class?

<!-- source: core java interview que...docx -->

The SimpleTimeZone class provides support for a Gregorian calendar.

## Does a class inherit the constructors of its superclass?

<!-- source: core java interview que...docx -->

A class does not inherit constructors from any of its superclasses.

## What is the purpose of the System class?

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

The purpose of the System class is to provide access to system resources.

## Which class should you use to obtain design information about an object?

<!-- source: core java interview que...docx -->

The Class class is used to obtain information about an object's design.

## What modifiers may be used with an interface declaration?

<!-- source: core java interview que...docx -->

An interface may be declared as public or abstract.

## Is a class a subclass of itself?

<!-- source: core java interview que...docx -->

A class is a subclass of itself.

## When does the compiler supply a default constructor for a class?

<!-- source: core java interview que...docx -->

The compiler supplies a default constructor for a class if no other constructors are provided.

## What restrictions are placed on method overloading?

<!-- source: core java interview que...docx -->

Two methods may not have the same name and argument list but different return types.

## How are this() and super() used with constructors?

<!-- source: core java interview que...docx -->

this() is used to invoke a constructor of the same class. super() is used to invoke a superclass constructor.

## Why are the methods of the Math class static?

<!-- source: core java interview que...docx -->

So they can be invoked as if they are a mathematical code library.

## How are this and super used?

<!-- source: core java interview que...docx -->

this is used to refer to the current object instance. super is used to refer to the variables and methods of the superclass of the current object instance.

## What restrictions are placed on method overriding?

<!-- source: core java interview que...docx -->

Overridden methods must have the same name, argument list, and return type. The overriding method may not limit the access of the method it overrides. The overriding method may not throw any exceptions that may not be thrown by the overridden method.

## Can an abstract class be final?

<!-- source: core java interview que...docx -->

An abstract class may not be declared as final.

## What is the ResourceBundle class?

<!-- source: core java interview que...docx -->

The ResourceBundle class is used to store locale-specific resources that can be loaded by a program to tailor the program's appearance to the particular locale in which it is being run.

## What is the difference between a public and a non-public class?

<!-- source: core java interview que...docx -->

A public class may be accessed outside of its package. A non-public class may not be accessed outside of its package.

## What modifiers may be used with a top-level class?

<!-- source: core java interview que...docx -->

A top-level class may be public, abstract, or final.

## What are the Object and Class classes used for?

<!-- source: core java interview que...docx -->

The Object class is the highest-level class in the Java class hierarchy. The Class class is used to represent the classes and interfaces that are loaded by a Java program.

## Can an unreachable object become reachable again?

<!-- source: core java interview que...docx -->

An unreachable object may become reachable again. This can happen when the object's finalize() method is invoked and the object performs an operation which causes it to become accessible to reachable objects.

## What do you mean by object oreiented programming

<!-- source: core java interview que...docx -->

In object oreinted programming the emphasis is more on data than on the procedure and the program is divided into objects.  
The data fields are hidden and they cant be accessed by external functions.  
The design approach is bottom up.  
The functions operate on data that is tied together in data structure

## What are 4 pillars of object oreinted programming

<!-- source: core java interview que...docx -->

1\. Abstraction  
It means hiding the details and only exposing the essentioal parts

2. Polymorphism  
Polymorphism means having many forms. In java you can see polymorphism when you have multiple methods with the same name  

3. Inheritance  
Inheritance means the child class inherits the non private properties of the parent class  

4. Encapsulation  
It means data hiding. In java with encapsulate the data by making it private and even we want some other class to work on that data then the setter and getter methods are provided

## Difference between procedural and object oreinted language

<!-- source: core java interview que...docx -->

In procedural programming the instructions are executed one after another and the data is exposed to the whole program  
In OOPs programming the unit of program is an object which is nothing but combination of data and code and the data is not exposed outside the object

## What is the difference between constructor and method

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

Constructor will be automatically invoked when an object is created whereas method has to be called explicitly.

**Another way to put it:**

A constructor is a member function of a class that is used to create objects of that class. It has the same name as the class itself, has no return type, and is invoked using the new operator. We cannot invoke a constructor directly. A method is an ordinary member function of a class. It has its own name, a return type (which may be void), and is invoked using the dotoperator.

## What is a cloneable interface and how many methods does it contain

<!-- source: core java interview que...docx -->

It is not having any method because it is a TAGGED or MARKER interface

## Can you make an instance of abstract class

<!-- source: core java interview que...docx -->

No you cannot create an instance of abstract class

## What is the difference between Java Bean and Java Class

<!-- source: core java interview que...docx -->

Basically a Bean is a java class but it has getter and setter method and it does not have any logic in it, it is used for holding data.  
On the other hand the Java class can have what a java bean has and also has some logic inside it

## What are null or Marker interfaces in Java

<!-- source: core java interview que...docx -->

The null interfaces are marker interfaces, they do not have function declarations in them, they are empty interfaces, this is to convey the compiler that they have to be treated differently

## Does java Support multiple inheritance

<!-- source: core java interview que...docx -->

Java does not support multiple inheritance directly like C++, because then it is prone to ambiguity, example if a class extends 2 other classes and these 2 parent classes have same method names then there is ambiguity. Hence in Java Multiple inheritance is supported using Interfaces

## Describe what happens when an object is created in Java

<!-- source: core java interview que...docx -->

Several things happen in a particular order to ensure the object is constructed properly:

1. Memory is allocated from heap to hold all instance variables and implementation-specific data of the  
object and its superclasses. Implemenation-specific data includes pointers to class and method data.  

2. The instance variables of the objects are initialized to their default values.  

3. The constructor for the most derived class is invoked. The first thing a constructor does is call the  
consctructor for its superclasses. This process continues until the constrcutor for java.lang.Object is called,  
as java.lang.Object is the base class for all objects in java.  

4. Before the body of the constructor is executed, all instance variable initializers and initialization blocks  
are executed. Then the body of the constructor is executed. Thus, the constructor for the base class  
completes first and constructor for the most derived class completes last.

## Why we should not have instance variable in an interface

<!-- source: core java interview que...docx -->

Since all data fields and methods in an Interface are public by default, then we implement that interface in our class then we have public members in our class and this class will expose these data members and this is violation of encapsulation as now the data is not secure

## When a new object of derived Class is created, whose constructor will be called first, childs or parents

<!-- source: core java interview que...docx -->

Even when the new object of child class is created, first the Base class constructor gets executed and then the child classes constructor

## What is a singleton class

<!-- source: core java interview que...docx -->

A singleton is an object that cannot be instantiated. The restriction on the singleton is that there can be only one instance of a singleton created by the Java Virtual Machine (JVM) - by prevent direct instantiation we can ensure that developers don't create a second copy.

## Can an abstract class have final method

<!-- source: core java interview que...docx -->

Yes

## Can a final class have an abstract method

<!-- source: core java interview que...docx -->

No, the compiler will give an error

## What is the difference between class variable, member variable and automatic(local) variable

<!-- source: core java interview que...docx -->

class variable is a static variable and does not belong to instance of class but rather shared across all the instances  
member variable belongs to a particular instance of class and can be called from any method of the class  
automatic or local variable is created on entry to a method and has only method scope

## When are static and non static variables of the class initialized

<!-- source: core java interview que...docx -->

The static variables are initialized when the class is loadedNon static variables are initialized just before the constructor is called

## What are the rules for overriding

<!-- source: core java interview que...docx -->

Private method can be overridden by private, friendly, protected or public methods  
Friendly method can be overridden by friendly, protected or public methods  
Protected method can be overridden by protected or public methods  
Public method can be overridden by public method

## Can you change the reference of the final object

<!-- source: core java interview que...docx -->

No the reference cannot be change, but the data in that object can be changed

## Can abstract modifier be applied to a variable

<!-- source: core java interview que...docx -->

No it is applied only to class and methods

## When does the compiler insist that the class must be abstract

<!-- source: core java interview que...docx -->

If one or more methods of the class are abstract.  
If class inherits one or more abstract methods from the parent abstract class and no implementation is provided for that method  
If class implements an interface and provides no implementation for those methods

## How is abstract class different from final class

<!-- source: core java interview que...docx -->

Abstract class must be subclassed and final class cannot be subclassed

## Can static method use non static features of there class

<!-- source: core java interview que...docx -->

No they are not allowed to use non static features of the class, they can only call static methods and can use static data

## What are the rules for object reference assignment and method call conversion

<!-- source: core java interview que...docx -->

An interface type can only be converted to an interface type or to object. If the new type is an interface, it must be a superinterface of the old type. A class type can be converted to a class type or to an interface type. If converting to a class type the new type should be superclass of the old type. If converting to an interface type new type the old class must implement the interface. An array maybe converted to class object, to the interface cloneable, or to an array. Only an array of object references types may be converted to an array, and the old element type must be convertible to the new element.

## What are the rules for Object reference casting

<!-- source: core java interview que...docx -->

Casting from Old types to Newtypes  
Compile time rules

- When both Oldtypes and Newtypes are classes, one should be subclass of the other

- When both Oldtype ad Newtype are arrays, both arrays must contain reference types (not primitive), and it must be legal to cast an element of Oldtype to an element of Newtype

- You can always cast between an interface and a non-final object

Runtime rules

- If Newtype is a class. The class of the expression being converted must be Newtype or must inherit from Newtype

- If NewType is an interface, the class of the expression being converted must implement Newtype

### Flow Control and exception

## What is the difference between Overloading and Overriding

<!-- source: core java interview que...docx -->

Overloading : Reusing the same method name with different arguments and perhaps a different return type is called as overloading  
Overriding : Using the same method name with identical arguments and return type is know as overriding

## What do you understand by late binding or virtual method Invocation. (Example of runtime polymorphism)

<!-- source: core java interview que...docx -->

When a compiler for a non object oriented language comes across a method invocation, it determines exactly what target code should be called and build machine language to represent that call. In an object oriented language, this is not possible since the proper code to invoke is determined based upon the class if the object being used to make the call, not the type of the variable. Instead code is generated that will allow the decision to be made at run time. This delayed decision making is called as late binding

## Can overriding methods have different return types

<!-- source: core java interview que...docx -->

No they cannot have different return types

## If the method to be overridden has access type protected, can subclass have the access type as private

<!-- source: core java interview que...docx -->

No, it must have access type as protected or public, since an overriding method must not be less accessible than the method it overrides

## Can constructors be overloaded

<!-- source: core java interview que...docx -->

Yes constructors can be overloaded

## What happens when a constructor of the subclass is called

<!-- source: core java interview que...docx -->

A constructor delays running its body until the parent parts of the class have been initialized. This commonly happens because of an implicit call to super() added by the compiler. You can provide your own call to super(arguments..) to control the way the parent parts are initialized. If you do this, it must be the first statement of the constructor.

## If you use super() or this() in a constructor where should it appear in the constructor

<!-- source: core java interview que...docx -->

It should always be the first statement in the constructor

## What are important methods of Object class

<!-- source: core java interview que...docx -->

wait(), notify(), notifyAll(), equals(), toString().

## Give example of a final class

<!-- source: core java interview que...docx -->

Math class is final class and hence cannot be extended

## What are the differences between an abstract class and an interface?

<!-- source: MyCoreJavaQuestion.doc -->

An abstract class can have concrete method, which is not allowed in an interface. Abstract class can have private or protected methods and variables and only public methods and variables are allowed in interface. We can implement more than one interface , but we can extend only one abstract class. Interfaces provides loose coupling where as abstract class provides tight coupling.

## How can you call a constructor from another constructor?

<!-- source: MyCoreJavaQuestion.doc -->

By using this() reference.

## How can you call the constructor of super class?

<!-- source: MyCoreJavaQuestion.doc -->

By using super() syntax.

## What's the difference between normal methods and constructors?

<!-- source: MyCoreJavaQuestion.doc -->

Constructors must have the same name of the class and can not have a return type. They are called only once,  while regular methods can be called whenever required.A constructor for single instance is executed only once.

## How can we call a method or variable of the super class from child class?

<!-- source: MyCoreJavaQuestion.doc -->

We can use super.method() or super.variable syntax for this purpose.

## If you are overriding equals() method of a class, what other methods you might need to override?

<!-- source: MyCoreJavaQuestion.doc -->

hashCode

## What is an abstract class?

<!-- source: MyCoreJavaQuestion.doc -->

An abstract class is an incomplete class. It is declared with the modifier abstract. We cannot create objects of the abstract class. It is used to specify a common behavioral protocol for all its child classes.It can’t be declared final.

## What is constructor chaining?

<!-- source: MyCoreJavaQuestion.doc -->

When a constructor of a class is executed it will automatically call the default constructor of the super class (if no explicit call to any of the super class constructor) till the root of the hierarchy.

## Why we cannot override static methods?

<!-- source: MyCoreJavaQuestion.doc -->

Static means they are associated with a class. In static methods , the binding mechanism is static binding. So it must be available at the compile time.

## When does a compiler supplies a default constructor for a class?

<!-- source: MyCoreJavaQuestion.doc -->

If there is no other constructor exist in a class, the compiler will supply a default constructor.

## What are the restrictions placed on overriding a method?

<!-- source: MyCoreJavaQuestion.doc -->

The overridden method have the exact signature of the super class method, including the return type. The access specified cannot be less restrictive than the super class method. We cannot throw any new exceptions in overridden method.

## What are the restrictions placed on overloading a method?

<!-- source: MyCoreJavaQuestion.doc -->

Overloading methods must differ in their parameter list, or number of parameters.

## What is a class, member and local variable?

<!-- source: MyCoreJavaQuestion.doc -->

Variables declared within a method are local variables. Variables declared within the class are member variables.  Variables declared within the class with static modifier are class variables

** **

## What are the drawbacks of inheritance?

<!-- source: MyCoreJavaQuestion.doc -->

Since inheritance inherits everything from the super class and interface, it may make the subclass too clustering and sometimes error-prone when dynamic overriding or dynamic overloading in some situation. In addition, the inheritance may make peers hardly understand your code if they don't know how your super-class acts.
