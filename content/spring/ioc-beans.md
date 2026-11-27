---
title: IoC Container & Beans
order: 2
---

## What is the Core container module?

<!-- source: Spring Framework Interview Questions.doc -->

This module is provides the fundamental functionality of the spring framework. In this module **BeanFactory** is the heart of any spring-based application. The entire framework was built on the top of this module. This module makes the ***Spring container***.

## What is Application context module?

<!-- source: Spring Framework Interview Questions.doc -->

The Application context module makes spring a framework. This module extends the concept of ***BeanFactory***, providing support for internationalization (I18N) messages, application lifecycle events, and validation. This module also supplies many enterprise services such JNDI access, ***EJB integration***, remoting, and scheduling. It also provides support to other framework.

## What is a BeanFactory?

<!-- source: Spring Framework Interview Questions.doc -->

A BeanFactory is an implementation of the factory pattern that applies Inversion of Control to separate the application’s configuration and dependencies from the actual application code.

## What is Spring configuration file?

<!-- source: Spring Framework Interview Questions.doc -->

Spring configuration file is an XML file. This file contains the classes information and describes how these classes are configured and introduced to each other.

## What does a simple spring application contain?

<!-- source: Spring Framework Interview Questions.doc -->

These applications are like any Java application. They are made up of several classes, each performing a specific purpose within the application. But these classes are configured and introduced to each other through an XML file. This XML file describes how to configure the classes, known as the Spring configuration file.

## What is XMLBeanFactory?

<!-- source: Spring Framework Interview Questions.doc -->

***BeanFactory*** has many implementations in Spring. But one of the most useful one is ***org.springframework.beans.factory.xml.XmlBeanFactory***, which loads its beans based on the definitions contained in an XML file. To create an ***XmlBeanFactory***, pass a java.io.InputStream to the constructor. The ***InputStream*** will provide the XML to the factory. For example, the following code snippet uses a java.io.***FileInputStream*** to provide a bean definition XML file to ***XmlBeanFactory***.

```java
BeanFactory factory = new XmlBeanFactory(
       new FileInputStream("beans.xml"));
```

To retrieve the bean from a BeanFactory, call the getBean() method by passing the name of the bean you want to retrieve.

```java
MyBean myBean = (MyBean) factory.getBean("myBean");
```

## What are important ApplicationContext implementations in spring framework?

<!-- source: Spring Framework Interview Questions.doc -->

**ClassPathXmlApplicationContext –** This context loads a context definition from an XML file located in the class path, treating context definition files as class path resources.

**FileSystemXmlApplicationContext –** This context loads a context definition from an XML file in the filesystem.

**XmlWebApplicationContext –** This context loads the context definitions from an XML file contained within a web application.

## Explain Bean lifecycle in Spring framework?

<!-- source: Spring Framework Interview Questions.doc -->

The spring container finds the bean’s definition from the XML file and instantiates the bean.

Using the dependency injection, spring populates all of the properties as specified in the bean definition.

If the bean implements the **BeanNameAware** interface, the factory calls **setBeanName()** passing the bean’s ID.

If the bean implements the **BeanFactoryAware** interface, the factory calls **setBeanFactory()**, passing an instance of itself.

If there are any **BeanPostProcessors** associated with the bean, their **post- ProcessBeforeInitialization()** methods will be called.

If an init-method is specified for the bean, it will be called.

Finally, if there are any **BeanPostProcessors** associated with the bean, their **postProcessAfterInitialization()** methods will be called.

## What is bean wiring?

<!-- source: Spring Framework Interview Questions.doc -->

Combining together beans within the Spring container is known as bean wiring or wiring. When wiring beans, you should tell the container what beans are needed and how the container should use dependency injection to tie them together.

## How do add a bean in spring application?

<!-- source: Spring Framework Interview Questions.doc -->

```xml
<?xml version="1.0" encoding="UTF-8"?>
```

\<!DOCTYPE beans PUBLIC "-//SPRING//DTD BEAN//EN"

"http://www.springframework.org/dtd/spring-beans.dtd"\>

```xml
<beans>
   <bean id="foo" class="com.act.Foo"/>
        <bean id="bar" class="com.act.Bar"/
</beans>
```

In the bean tag the id attribute specifies the bean name and the class attribute specifies the fully qualified class name.

## What are singleton beans and how can you create prototype beans?

<!-- source: Spring Framework Interview Questions.doc -->

Beans defined in spring framework are singleton beans. There is an attribute in bean tag named ‘singleton’ if specified true then bean becomes singleton and if set to false then the bean becomes a prototype bean. By default it is set to true. So, all the beans in spring framework are by default singleton beans.

```xml
<beans>
  <bean id="bar" class="com.act.Foo"
      singleton="false"/>
</beans>
```

## What are the important beans lifecycle methods?

<!-- source: Spring Framework Interview Questions.doc -->

There are two important bean lifecycle methods. The first one is setup which is called when the bean is loaded in to the container. The second method is the teardown method which is called when the bean is unloaded from the container.

23\) How can you override beans default lifecycle methods?

The bean tag has two more important attributes with which you can define your own custom initialization and destroy methods. Here I have shown a small demonstration. Two new methods fooSetup and fooTeardown are to be added to your Foo class.

```xml
<beans>
  <bean id="bar" class="com.act.Foo"
```

init-method="fooSetup" destroy="fooTeardown"/\>

```xml
</beans>
```

## What are Inner Beans?

<!-- source: Spring Framework Interview Questions.doc -->

When wiring beans, if a bean element is embedded to a property tag directly, then that bean is said to the Inner Bean. The drawback of this bean is that it cannot be reused anywhere else.

## What are the different types of bean injections?

<!-- source: Spring Framework Interview Questions.doc -->

There are two types of bean injections.

By setter

By constructor

## What is Auto wiring?

<!-- source: Spring Framework Interview Questions.doc -->

You can wire the beans as you wish. But spring framework also does this work for you. It can auto wire the related beans together. All you have to do is just set the autowire attribute of bean tag to an autowire type.

```xml
<beans>
     <bean id="bar" class="com.act.Foo" Autowire="autowire type"/>
</beans>
```

## What are different types of Autowire types?

<!-- source: Spring Framework Interview Questions.doc -->

There are four different types by which autowiring can be done.

byName

byType

constructor

autodetect

## What are the different types of events related to Listeners?

<!-- source: Spring Framework Interview Questions.doc -->

There are a lot of events related to **ApplicationContext** of spring framework. All the events are subclasses of **org.springframework.context.Application-Event**. They are

ContextClosedEvent – This is fired when the context is closed.

ContextRefreshedEvent – This is fired when the context is initialized or refreshed.

RequestHandledEvent – This is fired when the web context handles any request.

## What is IOC (or Dependency Injection)?

<!-- source: Spring Framework Interview Questions.doc -->

The basic concept of the Inversion of Control pattern (also known as dependency injection) is that you do not create your objects but describe how they should be created. You don't directly connect your components and services together in code but describe which services are needed by which components in a configuration file. A container (in the case of the Spring framework, the IOC container) is then responsible for hooking it all up.

i.e., Applying IoC, objects are given their dependencies at creation time by some external entity that coordinates each object in the system. That is, dependencies are injected into objects. So, IoC means an inversion of responsibility with regard to how an object obtains references to collaborating objects.

## What are the different types of IOC (dependency injection)?

<!-- source: Spring Framework Interview Questions.doc -->

There are three types of dependency injection:

**Constructor Injection** (e.g. Pico container, Spring etc): Dependencies are provided as constructor parameters.

**Setter Injection** (e.g. Spring): Dependencies are assigned through JavaBeans properties (ex: setter methods).

**Interface Injection** (e.g. Avalon): Injection is done through an interface.

*Note: Spring supports only Constructor and Setter Injection*

## What are the benefits of IOC (Dependency Injection)?

<!-- source: Spring Framework Interview Questions.doc -->

Benefits of IOC (Dependency Injection) are as follows:

```xml
<table class="t1" data-cellspacing="0" data-cellpadding="0">
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr>
<td class="td1" data-valign="middle"><p><br />
</p></td>
</tr>
</tbody>
</table>
```

Minimizes the amount of code in your application. With IOC containers you do not care about how services are created and how you get references to the ones you need. You can also easily add additional services by adding a new constructor or a setter method with little or no extra configuration.

Make your application more testable by not requiring any singletons or JNDI lookup mechanisms in your unit test cases. IOC containers make unit testing and switching implementations very easy by manually allowing you to inject your own objects into the object under test.

Loose coupling is promoted with minimal effort and least intrusive mechanism. The factory design pattern is more intrusive because components or services need to be requested explicitly whereas in IOC the dependency is injected into requesting piece of code. Also some containers promote the design to interfaces not to implementations design concept by encouraging managed objects to implement a well-defined service interface of your own.

IOC containers support eager instantiation and lazy loading of services. Containers also provide support for instantiation of managed objects, cyclical dependencies, life cycles management, and dependency resolution between managed objects etc.

## What are the types of Dependency Injection Spring supports?

<!-- source: Spring Framework Interview Questions.doc -->

Setter Injection:

Setter-based DI is realized by calling setter methods on your beans after invoking a no-argument constructor or no-argument static factory method to instantiate your bean.

Constructor Injection:

Constructor-based DI is realized by invoking a constructor with a number of arguments, each representing a collaborator.

## What is Bean Factory?

<!-- source: Spring Framework Interview Questions.doc -->

A BeanFactory is like a factory class that contains a collection of beans. The BeanFactory holds Bean Definitions of multiple beans within itself and then instantiates the bean whenever asked for by clients.

BeanFactory is able to create associations between collaborating objects as they are instantiated. This removes the burden of configuration from bean itself and the beans client.

BeanFactory also takes part in the life cycle of a bean, making calls to custom initialization and destruction methods.

## What is Application Context?

<!-- source: Spring Framework Interview Questions.doc -->

A bean factory is fine to simple applications, but to take advantage of the full power of the Spring framework, you may want to move up to Springs more advanced container, the application context. On the surface, an application context is same as a bean factory.Both load bean definitions, wire beans together, and dispense beans upon request. But it also provides:

A means for resolving text messages, including support for internationalization.

A generic way to load file resources.

Events to beans that are registered as listeners.

## What is the difference between Bean Factory and Application Context?

<!-- source: Spring Framework Interview Questions.doc -->

On the surface, an application context is same as a bean factory. But application context offers much more..

Application contexts provide a means for resolving text messages, including support for i18n of those messages.

Application contexts provide a generic way to load file resources, such as images.

Application contexts can publish events to beans that are registered as listeners.

Certain operations on the container or beans in the container, which have to be handled in a programmatic fashion with a bean factory, can be handled declaratively in an application context.

ResourceLoader support: Spring’s Resource interface us a flexible generic abstraction for handling low-level resources. An application context itself is a ResourceLoader, Hence provides an application with access to deployment-specific Resource instances.

MessageSource support: The application context implements MessageSource, an interface used to obtain localized messages, with the actual implementation being pluggable .

Kundan Kumar Singh (Founder of javagiant) Page  PAGE   \\ MERGEFORMAT 15
