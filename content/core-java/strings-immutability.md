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

**In more depth:**

String immutability supports safe sharing, pooling, stable hash codes, security-sensitive values, and thread safety. Operations that appear to modify a String create a new value. Compilers can optimize simple concatenation, but repeated concatenation inside a loop can allocate many intermediate objects.

Use StringBuilder for mutable assembly confined to one thread. StringBuffer synchronizes its methods and is rarely the right choice; explicit confinement or higher-level coordination is usually clearer. Pre-size a builder when output size is predictable, but measure before micro-optimizing.

```java
StringBuilder csv = new StringBuilder(256);
for (Order order : orders) {
    if (!csv.isEmpty()) csv.append(',');
    csv.append(order.id());
}
String result = csv.toString();
```

> **Senior signal:** Explain allocation behavior and use profiling evidence rather than replacing readable concatenation everywhere.

> **Common trap:** Claiming the + operator is always slow or choosing StringBuffer simply because multiple application threads exist.

## What will be the result if you compare StringBuffer with String if both have same values

<!-- source: core java interview que...docx -->

It will return false as you cannot compare String with StringBuffer

## What is the difference between String and StringBuffer class?

<!-- source: MyCoreJavaQuestion.doc -->

Strings are immutable (constant), their values cannot be changed after they are created. StringBuffer supports mutable objects.

## How do you model immutable financial values correctly?

I model money as amount plus currency, use BigDecimal constructed from strings or integer minor units, and define rounding at the business boundary. I never use double for currency because binary floating-point cannot exactly represent many decimal values.

The value type validates scale and currency, exposes operations that return new instances, and rejects mixed-currency arithmetic unless conversion is explicit. Equality semantics must be deliberate: BigDecimal.equals considers scale, while compareTo compares numeric value. For persisted values, I standardize scale and use a database DECIMAL or NUMERIC column with compatible precision and scale.

Immutability makes values safe to share across threads and prevents a partially changed account balance. It does not by itself make a multi-step account update atomic; that still requires a transaction and concurrency control.

```java
public record Money(BigDecimal amount, Currency currency) {
    public Money {
        Objects.requireNonNull(amount);
        Objects.requireNonNull(currency);
        amount = amount.setScale(currency.getDefaultFractionDigits(), RoundingMode.HALF_EVEN);
    }

    public Money add(Money other) {
        if (!currency.equals(other.currency())) {
            throw new IllegalArgumentException("Currency mismatch");
        }
        return new Money(amount.add(other.amount()), currency);
    }
}

Money charge = new Money(new BigDecimal("19.99"), Currency.getInstance("USD"));
```

**Likely follow-up questions:**

- Why is new BigDecimal(0.1) unsafe?
- What is the difference between HALF_UP and HALF_EVEN?
- How would you store money in MySQL or PostgreSQL?

> **Senior signal:** Tie the Java type, database column, API representation, and rounding policy together. Financial correctness spans all four.

## How does the String pool work, and what are the implications of intern() and new String(...) ?

String literals and certain compile-time constant expressions are interned so identical literals in the same runtime normally reference a canonical pooled instance. new String("x") creates a distinct String object whose content equals the pooled literal. intern() returns a canonical representation from the runtime pool.

Interning may reduce duplicate storage for a bounded, repetitive vocabulary, but interning unbounded user data can create retention and contention. Do not rely on reference identity for text. Also remember that runtime concatenation usually creates new content, while compile-time constant concatenation may be folded into one literal.

> **Senior signal:** Discuss bounded dictionaries versus untrusted high-cardinality values and use equals for content regardless of pooling.

> **Common trap:** Assuming every equal String shares one object or using intern() as a universal memory optimization.
