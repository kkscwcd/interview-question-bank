---
title: Serialization
order: 8
---

## What happens if an object is serializable but it includes a reference to a non-serializable object?

<!-- source: Serialization.docx -->

- If you try to serialize an object of a class which implements serializable, but the object includes a reference to an non-serializable class then a ‘NotSerializableException’ will be thrown at runtime.

e.g.

```java
public class NonSerial {
```

//This is a non-serializable class

```java
}
public class MyClass implements Serializable{
    private static final long serialVersionUID = 1L;
    private NonSerial nonSerial;
    MyClass(NonSerial nonSerial){
        this.nonSerial = nonSerial;
    }
    public static void main(String [] args) {
        NonSerial nonSer = new NonSerial();
        MyClass c = new MyClass(nonSer);
        try {
        FileOutputStream fs = new FileOutputStream("test1.ser");
        ObjectOutputStream os = new ObjectOutputStream(fs);
        os.writeObject(c);
        os.close();
        } catch (Exception e) { e.printStackTrace(); }
        try {
        FileInputStream fis = new FileInputStream("test1.ser");
        ObjectInputStream ois = new ObjectInputStream(fis);
        c = (MyClass) ois.readObject();
        ois.close();
            } catch (Exception e) {
            e.printStackTrace();
          }
    }
}
```

On execution of above code following exception will be thrown  –  
java.io.NotSerializableException: NonSerial

```java
at java.io.ObjectOutputStream.writeObject0(ObjectOutputStream.java)
```

## Are the static variables saved as the part of serialization?

<!-- source: Serialization.docx -->

No. The static variables belong to the class and not to an object they are not the part of the state of the object so they are not saved as the part of serialized object.

## What is a transient variable?

<!-- source: Serialization.docx; core java interview que...docx -->

These variables are not included in the process of serialization and are not the part of the object’s serialized state.

**Another way to put it:**

A transient variable is a variable that may not be serialized.

## What will be the value of transient variable after de-serialization?

<!-- source: Serialization.docx -->

It’s default value.  
e.g. if the transient variable in question is an int, it’s value after deserialization will be zero.

```java
public class TestTransientVal implements Serializable{
    private static final long serialVersionUID = -22L;
    private String name;
    transient private int age;
    TestTransientVal(int age, String name) {
        this.age = age;
        this.name = name;
    }
    public static void main(String [] args) {
        TestTransientVal c = new TestTransientVal(1,"ONE");
        System.out.println("Before serialization: - " + c.name + " "+ c.age);
        try {
        FileOutputStream fs = new FileOutputStream("testTransients.ser");
        ObjectOutputStream os = new ObjectOutputStream(fs);
        os.writeObject(c);
        os.close();
        } catch (Exception e) { e.printStackTrace(); }
        try {
        FileInputStream fis = new FileInputStream("testTransients.ser");
        ObjectInputStream ois = new ObjectInputStream(fis);
        c = (TestTransientVal) ois.readObject();
        ois.close();
        } catch (Exception e) { e.printStackTrace(); }
        System.out.println("After de-serialization:- " + c.name + " "+ c.age);
        }
}
```

Result of executing above piece of code –  
Before serialization: - Value of non-transient variable ONE Value of transient variable 1  
After de-serialization:- Value of non-transient variable ONE Value of transient variable 0

Explanation –  
The transient variable is not saved as the part of the state of the serailized variable, it’s value after de-serialization is it’s default value.

## Does the order in which the value of the transient variables and the state of the object using the defaultWriteObject() method are saved during serialization matter?

<!-- source: Serialization.docx -->

Yes.  As while restoring the object’s state the transient variables and the serializable variables that are stored must be restored in the same order in which they were saved.

## How can one customize the Serialization process? or What is the purpose of implementing the writeObject() and readObject() method?

<!-- source: Serialization.docx -->

When you want to store the transient variables state as a part of the serialized object at the time of serialization the class must implement the following methods –

```java
private void wrtiteObject(ObjectOutputStream outStream)
{
```

//code to save the transient variables state as a part of serialized object

```java
}
private void readObject(ObjectInputStream inStream)
{
```

//code to read the transient variables state and assign it to the de-serialized object

```java
}
```

e.g.

```java
public class TestCustomizedSerialization implements Serializable{
    private static final long serialVersionUID =-22L;
    private String noOfSerVar;
    transient private int noOfTranVar;
    TestCustomizedSerialization(int noOfTranVar, String noOfSerVar) {
        this.noOfTranVar = noOfTranVar;
        this.noOfSerVar = noOfSerVar;
    }
    private void writeObject(ObjectOutputStream os) {
     try {
     os.defaultWriteObject();
     os.writeInt(noOfTranVar);
     } catch (Exception e) { e.printStackTrace(); }
     }
     private void readObject(ObjectInputStream is) {
     try {
     is.defaultReadObject();
     int noOfTransients = (is.readInt());
     } catch (Exception e) {
         e.printStackTrace(); }
     }
     public int getNoOfTranVar() {
        return noOfTranVar;
    }
}
```

The value of transient variable ‘noOfTranVar’ is saved as part of the serialized object manually by implementing writeObject() and restored by implementing readObject().  
The normal serializable variables are saved and restored by calling defaultWriteObject() and defaultReadObject()respectively. These methods perform the normal serialization and de-sirialization process for the object to be saved or restored respectively.

## If a class is serializable but its superclass in not , what will be the state of the instance variables inherited from super class after deserialization?

<!-- source: Serialization.docx -->

The values of the instance variables inherited from superclass will be reset to the values they were given during the original construction of the object as the non-serializable super-class constructor will run.

E.g.

```java
public class ParentNonSerializable {
    int noOfWheels;
    ParentNonSerializable(){
        this.noOfWheels = 4;
    }
}
public class ChildSerializable extends ParentNonSerializable implements Serializable {
    private static final long serialVersionUID = 1L;
    String color;
    ChildSerializable() {
        this.noOfWheels = 8;
        this.color = "blue";
    }
}
public class SubSerialSuperNotSerial {
    public static void main(String [] args) {
        ChildSerializable c = new ChildSerializable();
        System.out.println("Before : - " + c.noOfWheels + " "+ c.color);
        try {
        FileOutputStream fs = new FileOutputStream("superNotSerail.ser");
        ObjectOutputStream os = new ObjectOutputStream(fs);
        os.writeObject(c);
        os.close();
        } catch (Exception e) { e.printStackTrace(); }
        try {
        FileInputStream fis = new FileInputStream("superNotSerail.ser");
        ObjectInputStream ois = new ObjectInputStream(fis);
        c = (ChildSerializable) ois.readObject();
        ois.close();
        } catch (Exception e) { e.printStackTrace(); }
        System.out.println("After :- " + c.noOfWheels + " "+ c.color);
        }
}
```

Result on executing above code –  
Before : - 8 blue  
After :- 4 blue

The instance variable ‘noOfWheels’ is inherited from superclass which is not serializable. Therefore while restoring it the non-serializable superclass constructor runs and its value is set to 8 and is not same as the value saved during serialization which is 4.

## To serialize an array or a collection all the members of it must be serializable. True /False?

<!-- source: Serialization.docx -->

true.

## Explain the usage of the keyword transient?

<!-- source: core java interview que...docx -->

This keyword indicates that the value of this member variable does not have to be serialized with the object. When the class will be de-serialized, this variable will be initialized with a default value of its data type (i.e. zero for integers).**

## What are the uses of Serialization?

<!-- source: core java interview que...docx -->

In some types of applications you have to write the code to serialize objects, but in many cases serialization is performed behind the scenes by various server-side containers.

These are some of the typical uses of serialization:

- To persist data for future use.

- To send data to a remote computer using such client/server Java technologies as RMI or socket programming.

- To "flatten" an object into array of bytes in memory.

- To exchange data between applets and servlets.

- To store user session in Web applications.

- To activate/passivate enterprise java beans.

- To send objects between the servers in a cluster.

## What does the Serializable interface do?

<!-- source: core java interview que...docx -->

Serializable is a tagging interface; it prescribes no methods. It serves to assign the Serializable data type to the tagged class and to identify the class as one which the developer has designed for persistence. ObjectOutputStream serializes only those objects which implement this interface.

## How do I serialize an object to a file?

<!-- source: core java interview que...docx -->

To serialize an object into a stream perform the following actions:

- Open one of the output streams, for exaample FileOutputStream  
- Chain it with the ObjectOutputStream - Call the method writeObject() providingg the instance of a Serializable object as an argument.  
- Close the streams  

```java
Java Code --------- try{ fOut= new FileOutputStream("c:\emp.ser"); out = new ObjectOutputStream(fOut); out.writeObject(employee); //serializing System.out.println("An employee is serialized into c:\emp.ser"); } catch(IOException e){ e.printStackTrace(); }
```

## What is Externalizable Interface?

<!-- source: core java interview que...docx -->

Externalizable interface is a subclass of Serializable. Java provides Externalizable interface that gives you more control over what is being serialized and it can produce smaller object footprint. ( You can serialize whatever field values you want to serialize)

This interface defines 2 methods: readExternal() and writeExternal() and you have to implement these methods in the class that will be serialized. In these methods you'll have to write code that reads/writes only the values of the attributes you are interested in. Programs that perform serialization and deserialization have to write and read these attributes in the same sequence.

## What are the rules of serialization

<!-- source: core java interview que...docx -->

**Rules:**

1\. Static fileds are not serialized because they are not part of any one particular object  
2. Fileds from the base class are handled only if hose are serializable  
3. Transient fileds are not serialized

## What is de-serialization?

<!-- source: MyCoreJavaQuestion.doc -->

De-serialization is the process of restoring the state of an object.

## Why is native Java serialization risky, and what should replace it?

Object serialization couples data to class structure, constructors are bypassed in parts of deserialization, object graphs can be large or malicious, and gadget chains can turn untrusted data into code execution. serialVersionUID controls compatibility checks but does not create a safe or evolvable wire contract.

For external or persistent formats, prefer explicit schemas and constrained representations such as JSON, Avro, Protobuf, or database rows. Validate size and fields, authenticate data when needed, and use allow-list filters if legacy Java serialization cannot yet be removed. Keep transient secrets and infrastructure handles out of serialized state.

> **Senior signal:** Discuss schema evolution, compatibility, trust boundaries, maximum object graph size, and migration away from legacy serialized blobs.

> **Common trap:** Believing serialVersionUID solves security or semantic compatibility.
