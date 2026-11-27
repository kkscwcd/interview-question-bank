---
title: Hibernate Basics
order: 1
---

## What is the advantage of Hibernate over JDBC?

<!-- source: Hibernate.docx -->

There are so many  
1)    Hibernate is data base independent, your code will work for all ORACLE,MySQL ,SQLServer etc.  
In case of JDBC query must be data base specific. So hibernate based persistance logic is database independent persistance logic and JDBC based persistance logic is database dependent logic.  
2)    As Hibernate is set of Objects ,  
3) No need to learn SQL language.You can treat TABLE as a Object . Only Java knowledge is need.  
In case of JDBC you need to learn SQL.  
3)    Dont need Query tuning in case of Hibernate. If you use Criteria Quires in Hibernate then hibernate automatically tuned your query and return best result with performance.  
In case of JDBC you need to tune your queries.  
4)     You will get benefit of Cache. Hibernate support two level of cache. First level and 2nd level. So you can store your data into Cache for better performance.  
In case of JDBC you need to implement your java cache .  
5)    Hibernate supports Query cache and It will provide the statistics about your query and database status.  
JDBC Not provides any statistics.  
6)    Development fast in case of Hibernate because you dont need to write queries  
7)    No need to create any connection pool in case of Hibernate. You can use c3p0.  
In case of JDBC you need to write your own connection pool  
8)    In the xml file you can see all the relations between tables in case of Hibernate. Easy readability.  
9)    You can load your objects on start up using lazy=false in case of Hibernate.  
JDBC Dont have such support.  
10 ) Hibernate Supports automatic versioning of rows but JDBC Not.

## What is Hibernate?

<!-- source: Hibernate.docx -->

Hibernate is an open source, light weight Object Relational Mapping tool to develop the database independent persistence login in java and j2ee based applications.  
Hibernate is a pure Java object-relational mapping (ORM) and persistence framework that allows you to map plain old Java objects to relational database tables using (XML) configuration and mapping files. Its purpose is to relieve the developer from a significant amount of relational data persistence-related programming tasks

## What is ORM?

<!-- source: Hibernate.docx -->

ORM stands for object/relational mapping, means providing the mapping between class with table and member variables with columns is called ORM. ORM is the automated persistence of objects in a Java application to the tables in a relational database.

## What does ORM consists of?

<!-- source: Hibernate.docx -->

An ORM solution consists of the following four pieces:

- API for performing basic CRUD operations

- API to express queries referring to classes

- Facilities to specify metadata

- Optimization facilities : dirty checking,lazy associations fetching

## What are the ORM levels?

<!-- source: Hibernate.docx -->

The ORM levels are:

- Pure relational (stored procedure.)

- Light objects mapping (JDBC)

- Medium object mapping

- Full object Mapping (composition,inheritance, polymorphism, persistence by reachability)

.

## Why do you need ORM tools like hibernate?

<!-- source: Hibernate.docx -->

The main advantage of ORM like hibernate is that it can develop the database independent persistence logic. Apart from this, ORM provides following benefits:

- **Improved productivity**

  - High-level object-oriented API

  - Less Java code to write

  - No SQL to write

- **Improved performance**

  - Sophisticated caching

  - Lazy loading

  - Eager loading

- **Improved maintainability**

  - A lot less code to write

- **Improved portability**

- ORM framework generates database-specific SQL for you

## What Does Hibernate Simplify?

<!-- source: Hibernate.docx -->

Hibernate simplifies:

- Saving and retrieving your domain objects

- Making database column and table name changes

- Centralizing pre save and post retrieve logic

- Complex joins for retrieving related items

- Schema creation from object model

## What is the main difference between Entity Beans and Hibernate?

<!-- source: Hibernate.docx -->

1)In Entity Bean at a time we can interact with only one data Base. Where as in Hibernate we can able to establishes the connections to more than One Data Base. Only thing we need to write one more configuration file.

2) EJB need container like Weblogic, WebSphare but hibernate don't nned. It can be run on tomcat.

3) Entity Beans does not support OOPS concepts where as Hibernate does.

4) Hibernate supports multi level cacheing, where as Entity Beans doesn't.

5) In Hibernate C3P0 can be used as a connection pool.

6) Hibernate is container independent. EJB not.

## What are the Core interfaces and classes of Hibernate framework?

<!-- source: Hibernate.docx -->

The five core interfaces are used in just about every Hibernate application. Using these interfaces, you can store and retrieve persistent objects and control transactions.

- Configuration class (org.hibernate.cfg package)

- Session interface (org.hibernate package)

- SessionFactory interface  (org.hibernate package)

- Transaction interface (org.hibernate package)

- Query and Criteria interfaces (org.hibernate package)

## What is the general flow of Hibernate communication with RDBMS?

<!-- source: Hibernate.docx -->

The general flow of Hibernate communication with RDBMS is :

- Load the Hibernate configuration file and create configuration object. It will automatically load all hbm mapping files because mapping file can be configured in configuration file.

- Create session factory from configuration object

- Get one session from this session factory

- Create HQL Query

- Execute query to get list containing Java objects.

## What are the Collection types in Hibernate?

<!-- source: Hibernate.docx -->

- Set

- List

- Array

- Map

- Bag

## What is the difference between sorted and ordered collection in hibernate?

<!-- source: Hibernate.docx -->

**sorted collection vs. order collection** :-

| sorted collection  | order collection  |
|----|----|
| A sorted collection is sorting a collection by utilizing the sorting features provided by the Java collections framework. The sorting occurs in the memory of JVM which running Hibernate, after the data being read from database using java comparator.  | Order collection is sorting a collection by specifying the order-by clause for sorting this collection when retrieval.  |
| If your collection is not large, it will be more efficient way to sort it.  | If your collection is very large, it will be more efficient way to sort it .  |

## Define HibernateTemplate?

<!-- source: Hibernate.docx -->

org.springframework.orm.hibernate.HibernateTemplate is a helper class which provides different methods for querying/retrieving data from the database. It also converts checked HibernateExceptions into unchecked DataAccessExceptions.

## What are the benefits does HibernateTemplate provide?

<!-- source: Hibernate.docx -->

The benefits of HibernateTemplate are :

- HibernateTemplate, a Spring Template class simplifies interactions with Hibernate Session.

- Common functions are simplified to single method calls.

- Sessions are automatically closed.

- Exceptions are automatically caught and converted to runtime exceptions.

## How do you switch between relational databases without code changes?

<!-- source: Hibernate.docx -->

Using Hibernate SQL Dialects , we can switch databases. Hibernate will generate appropriate hql queries based on the dialect defined.

**  **

## Explain about the id field?

<!-- source: Hibernate.docx -->

This id field is used to configure the primary key in the mapping file, and also we can configure primary key generation algorithm.

## What are Callback interfaces?

<!-- source: Hibernate.docx -->

Callback interfaces allow the application to receive a notification when something interesting happens to an object—for example, when an object is loaded, saved, or deleted. Hibernate applications don't need to implement these callbacks, but they're useful for implementing certain kinds of generic functionality.

## What is Hibernate proxy?

<!-- source: Hibernate.docx -->

The proxy attribute enables lazy initialization of persistent instances of the class. Hibernate will initially return CGLIB proxies which implement the named interface. The actual persistent object will be loaded when a method of the proxy is invoked.

## How can a whole class be mapped as immutable?

<!-- source: Hibernate.docx -->

Mark the class as mutable="false" (Default is true),. This specifies that instances of the class are (not) mutable. Immutable classes, may not be updated or deleted by the application.

## Explain about transparent persistence of Hibernate?

<!-- source: Hibernate.docx -->

Transparent persistence is provided for Plain old Java objects or POJOs. For proper functioning of the applications importance should be given to the methods equals () and hash Code methods (). It has a requirement which should be strictly followed in the applications which is a no-argument constructor.

## Explain about addClass function?

<!-- source: Hibernate.docx -->

This function translates a Java class name into file name. This translated file name is then loaded as an input stream from the Java class loader. This addClass function is important if you want efficient usage of classes in your code.
