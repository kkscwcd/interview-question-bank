---
title: Data Access & JDBC Template
order: 4
---

## What is JDBC abstraction and DAO module?

<!-- source: Spring Framework Interview Questions.doc -->

Using this module we can keep up the database code clean and simple, and prevent problems that result from a failure to close database resources. A new layer of meaningful exceptions on top of the error messages given by several database servers is bought in this module. In addition, this module uses ***Spring’s AOP module*** to provide transaction management services for objects in a Spring application.

## What are object/relational mapping integration module?

<!-- source: Spring Framework Interview Questions.doc -->

Spring also supports for using of an object/relational mapping (ORM) tool over straight JDBC by providing the ORM module. Spring provide support to tie into several popular ***ORM frameworks***, including  *** \t "\_blank"*** ***Hibernate***, ***JDO***, and ***iBATIS SQL Maps***. Spring’s transaction management supports each of these ***ORM frameworks*** as well as ***JDBC***.

## What is the Exception class related to all the exceptions that are thrown in spring applications?

<!-- source: Spring Framework Interview Questions.doc -->

DataAccessException -

org.springframework.dao.DataAccessException

## What kind of exceptions those spring DAO classes throw?

<!-- source: Spring Framework Interview Questions.doc -->

The spring’s DAO class does not throw any technology related exceptions such as SQLException. They throw exceptions which are subclasses of DataAccessException.

## What is DataAccessException?

<!-- source: Spring Framework Interview Questions.doc -->

DataAccessException is a RuntimeException. This is an Unchecked Exception. The user is not forced to handle these kinds of exceptions.

## How can you configure a bean to get DataSource from JNDI?

<!-- source: Spring Framework Interview Questions.doc -->

```xml
<bean id="dataSource"
      class="org.springframework.jndi.JndiObjectFactoryBean">
    <property name="jndiName">
      <value>java:comp/env/jdbc/myDatasource</value>
    </property>
</bean>
```

## How can you create a DataSource connection pool?

<!-- source: Spring Framework Interview Questions.doc -->

```xml
<bean id="dataSource"
     class="org.apache.commons.dbcp.BasicDataSource">
        <property name="driver">
          <value>${db.driver}</value>
        </property>
        <property name="url">
          <value>${db.url}</value>
        </property>
        <property name="username">
          <value>${db.username}</value>
        </property>
        <property name="password">
           <value>${db.password}</value>
        </property>
 </bean>
```

## How JDBC can be used more efficiently in spring framework?

<!-- source: Spring Framework Interview Questions.doc -->

JDBC can be used more efficiently with the help of a template class provided by spring framework called as **JdbcTemplate**.

## How JdbcTemplate can be used?

<!-- source: Spring Framework Interview Questions.doc -->

With use of Spring JDBC framework the burden of resource management and error handling is reduced a lot. So it leaves developers to write the statements and queries to get the data to and from the database.

```xml
<strong>JdbcTemplate</strong> template = new <strong>JdbcTemplate</strong>(myDataSource);
```

A simple DAO class looks like this.

```java
public class StudentDaoJdbc implements StudentDao {
    private JdbcTemplate jdbcTemplate;
    public void setJdbcTemplate(JdbcTemplate jdbcTemplate) {
       this.jdbcTemplate = jdbcTemplate;
    } more..
}
```

The configuration is shown below.

```xml
<bean id="jdbcTemplate" class="org.springframework.jdbc.core.JdbcTemplate">
       <property name="dataSource">
           <ref bean="dataSource"/>
           </property>
       </bean>
       <bean id="studentDao" class="StudentDaoJdbc">
          <property name="jdbcTemplate">
          <ref bean="jdbcTemplate"/>
          </property>
       </bean>
       <bean id="courseDao" class="CourseDaoJdbc">
          <property name="jdbcTemplate">
          <ref bean="jdbcTemplate"/>
          </property>
       </bean>
```

## How do you write data to backend in spring using JdbcTemplate?

<!-- source: Spring Framework Interview Questions.doc -->

The JdbcTemplate uses several of these callbacks when writing data to the database. The usefulness you will find in each of these interfaces will vary. There are two simple interfaces. One is **PreparedStatementCreator** and the other interface is **BatchPreparedStatementSetter**.

## Explain about PreparedStatementCreator?

<!-- source: Spring Framework Interview Questions.doc -->

PreparedStatementCreator is one of the most common used interfaces for writing data to database. The interface has one method createPreparedStatement().

PreparedStatement \<strong\>createPreparedStatement\</strong\>

```java
(Connection conn) throws SQLException;
```

When this interface is implemented, we should create and return a PreparedStatement from the Connection argument, and the exception handling is automatically taken care off. When this interface is implemented, another interface **SqlProvider** is also implemented which has a method called **getSql()** which is used to provide sql strings to JdbcTemplate.

## Explain about BatchPreparedStatementSetter?

<!-- source: Spring Framework Interview Questions.doc -->

If the user what to update more than one row at a shot then he can go for **BatchPreparedStatementSetter**. This interface provides two methods

```java
setValues(PreparedStatement ps, int i) throws SQLException;
int getBatchSize();
```

The getBatchSize() tells the JdbcTemplate class how many statements to create. And this also determines how many times setValues() will be called.

## Explain about RowCallbackHandler and why it is used?

<!-- source: Spring Framework Interview Questions.doc -->

In order to navigate through the records we generally go for ResultSet. But spring provides an interface that handles this entire burden and leaves the user to decide what to do with each row. The interface provided by spring is **RowCallbackHandler**. There is a method processRow() which needs to be implemented so that it is applicable for each and everyrow.

```java
void processRow(java.sql.ResultSet rs);
```
