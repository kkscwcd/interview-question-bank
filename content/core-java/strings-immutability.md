---
title: Strings & Immutability
order: 3
---

## What would you use to compare two String variables - the operator == or the method equals()?

<!-- source: core java interview que...docx -->

I'd use the method equals() to compare the values of the Strings and the == to check if two variables point at the same instance of a String object.

## What can go wrong if you replace && with & in the following code: String a=null; if (a!=null && a.length()>10) {...}

<!-- source: core java interview que...docx -->

A single ampersand here would lead to a NullPointerException.

## For concatenation of strings, which method is good, StringBuffer or String?

<!-- source: core java interview que...docx -->

StringBuffer is faster than String for concatenation.

## To what value is a variable of the String type automatically initialized?

<!-- source: core java interview que...docx -->

The default value of an String type is null.

## What is the difference between the String and StringBuffer classes?

<!-- source: core java interview que...docx -->

String objects are constants. StringBuffer objects are not.

## How is it possible for two String objects with identical values not to be equal under the == operator?

<!-- source: core java interview que...docx -->

The == operator compares two objects to determine if they are the same object in memory. It is possible for two String objects to have the same value, but located indifferent areas of memory.

## What happens when you add a double value to a String?

<!-- source: core java interview que...docx -->

The result is a String object.

## What is the difference between String and StringBuffer

<!-- source: core java interview que...docx -->

String is an immutable class, i.e you cannot change the values of that class

StringBuffer can be modified dynamically  
Example:

```java
StringBuffer strt =”java” // address in memory is say 12345
```

And now if you assign a new value to the variable str then  
Str = “core java”; then value in the address of memory will get replaced, a new memory address is not allocated in this case.

## What will be the result if you compare StringBuffer with String if both have same values

<!-- source: core java interview que...docx -->

It will return false as you cannot compare String with StringBuffer

## What is the difference between String and StringBuffer class?

<!-- source: MyCoreJavaQuestion.doc -->

Strings are immutable (constant), their values cannot be changed after they are created. StringBuffer supports mutable objects.
