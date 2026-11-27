---
title: HQL & Criteria Queries
order: 4
---

## What is Hibernate Query Language (HQL)?

<!-- source: Hibernate.docx -->

Hibernate Query Language is query language which is used to develop the data independent query language in the application. This HQL queries are not related to any database. Hibernate offers a query language that embodies a very powerful and flexible mechanism to query, store, update, and retrieve objects from a database. This language, the Hibernate query Language (HQL), is an object-oriented extension to SQL.

## What are the ways to express joins in HQL?

<!-- source: Hibernate.docx -->

HQL provides four ways of expressing (inner and outer) joins:-

- An *implicit* association join

- An ordinary join in the FROM clause

- A fetch join in the FROM clause.

- A *theta-style* join in the WHERE clause.

## What do you mean by Named – SQL query?

<!-- source: Hibernate.docx -->

Named SQL queries are defined in the mapping xml document and called wherever required.  
**Example:**

```xml
<sql-query name = "empdetails">
   <return alias="emp" class="com.durgasoft.Employee"/>
```

SELECT emp.EMP_ID AS {emp.empid},  
emp.EMP_ADDRESS AS {emp.address},

```java
emp.EMP_NAME AS {emp.name}
```

FROM Employee EMP WHERE emp.NAME LIKE :name

```xml
</sql-query>
```

Invoke Named Query :

```java
List people = session.getNamedQuery("empdetails")
                     .setString("TomBrady", name)
                     .setMaxResults(50)
                     .list();
```

31.How do you invoke Stored Procedures?

```xml
<sql-query name="selectAllEmployees_SP" callable="true">
 <return alias="emp" class="employee">
   <return-property name="empid" column="EMP_ID"/>
   <return-property name="name" column="EMP_NAME"/>
   <return-property name="address" column="EMP_ADDRESS"/>
    { ? = call selectAllEmployees() }
 </return>
</sql-query>
```

## Explain Criteria API

<!-- source: Hibernate.docx -->

The interface org.hibernate.Criteria represents a query against a particular persistent class. The Session is a factory for Criteria instances. Criteria is a simplified API for retrieving entities by composing Criterion objects. This is a very convenient approach for functionality like "search" screens where there is a variable number of conditions to be placed upon the result set.  
**Example** :

```java
List employees = session.createCriteria(Employee.class)
```

.add(Restrictions.like("name", "a%") )  
.add(Restrictions.like("address", "Boston"))  
.addOrder(Order.asc("name") )

```java
.list();
```

**  **

## If you want to see the Hibernate generated SQL statements on console, what should we do?

<!-- source: Hibernate.docx -->

By using “show_sql” property of the hibernate configuration file  
In Hibernate configuration file set as follows:

```xml
<property name="show_sql">true</property>
```
