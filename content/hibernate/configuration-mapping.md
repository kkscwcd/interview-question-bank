---
title: Configuration & Mapping
order: 2
---

## What is the need for Hibernate mapping file?

<!-- source: Hibernate.docx -->

Hibernate mapping file is used to provides the mapping between java class with table member variables with column names of the table. And also we can configure primary key generation algorithm, relations and so on. Typical mapping file look as follows:

## What are the important tags of hibernate.cfg.xml?

<!-- source: Hibernate.docx -->

This file can be used to provide the database information like driverclass name, url, database usename, database password, dialect, connection pooling mapping file and so on.  
Following are the important tags of hibernate.cfg.xml:

## What are the most common ways to specify the Hibernate configuration properties?

<!-- source: Hibernate.docx -->

The most common methods of Hibernate configuration are:

- Programmatic configuration

By using setProperty(-) method of org.hibernate.cfg.Configuration.

- XML configuration (hibernate.cfg.xml)

- By using .properties file

- By Using annotaions.(from Hibernate 3.3 on words)

## How do you map Java Objects with Database tables?

<!-- source: Hibernate.docx -->

- First we need to write Java domain objects (beans with setter and getter).

- Write hbm.xml, where we map java class to table and database columns to Java class variables.

**Example** :

```xml
<hibernate-mapping>
  <class name="com.durgasoft.EmployeeBean"  table="EMPLOYEE">
     <id name=”eid” colume=”id”/>
   <property name="ename" column="NAME" length="255"
```

not-null="true"  type="java.lang.String"/\>

```xml
<property name="address" column="ADDR" length="255"
```

not-null="true"  type="java.lang.String"/\>

```xml
 </class>
</hibernate-mapping>
```

## How do you define sequence generated primary key algorithm in hibernate?

<!-- source: Hibernate.docx -->

By using \<id\>, \<generator\> tags we can configure the primary key and primary key generation algorithm.  
**Example**:-

```xml
<id name="userid" column="USER_ID" type="java.lang.Long">
   <generator class="sequence">
     <param name="table">SEQ_NAME</param>
   <generator>
</id>
```

## What is component mapping in Hibernate?

<!-- source: Hibernate.docx -->

- A component is an object saved as a value, not as a reference

- A component can be saved directly without needing to declare interfaces or identifier properties

- Required to define an empty constructor

- Shared references not supported

## What are the types of inheritance models in Hibernate?

<!-- source: Hibernate.docx -->

There are three types of inheritance models in Hibernate:

- Table per class hierarchy

- Table per subclass

-  Table per concrete class

## Define cascade and inverse option in one-many mapping?

<!-- source: Hibernate.docx -->

cascade - enable operations to cascade to child entities.

```java
cascade="all|none|save-update|delete|all-delete-orphan"
```

inverse - mark this collection as the "inverse" end of a bidirectional association.

```java
inverse="true|false"
```

Essentially "inverse" indicates which end of a relationship should be ignored, so when persisting a parent who has a collection of children, should you ask the parent for its list of children, or ask the children who the parents are?

## What are derived properties?

<!-- source: Hibernate.docx -->

The properties that are not mapped to a column, but calculated at runtime by evaluation of an expression are called derived properties. The expression can be defined using the formula attribute of the element.

## How can Hibernate be configured to access an instance variable directly and not through a setter method?

<!-- source: Hibernate.docx -->

By mapping the property with access="field" in Hibernate metadata. This forces hibernate to bypass the setter method and access the instance variable directly while initializing a newly loaded object.

## How do you model JPA relationships, owning sides, cascade, and orphan removal?

The owning side controls the foreign-key update. In a bidirectional one-to-many, the many side with @ManyToOne and @JoinColumn is normally the owner; mappedBy on the collection marks the inverse side. Helper methods update both sides in memory so the object graph remains consistent.

Cascade means an entity operation propagates to related entities. I use it only when the child lifecycle is truly owned by the aggregate. CascadeType.ALL on every relationship can delete or persist far more than intended. orphanRemoval deletes a child removed from an owned collection; it is not the same as database ON DELETE CASCADE.

For large collections, I avoid loading and mutating the entire graph. Explicit repository operations are clearer and perform better. I also avoid Lombok-generated toString, equals, and hashCode across lazy relationships because they can trigger queries or recursion.

**Likely follow-up questions:**

- Which side writes the foreign key?
- What is the difference between cascade remove and orphanRemoval?
- Why is CascadeType.ALL dangerous on many-to-many relationships?

> **Senior signal:** Model aggregate ownership, not only table relationships. Cascade should reflect lifecycle ownership.
