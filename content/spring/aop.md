---
title: Aspect-Oriented Programming (AOP)
order: 3
---

## What is AOP module?

<!-- source: Spring Framework Interview Questions.doc -->

The ***AOP*** module is used for developing aspects for our Spring-enabled application. Much of the support has been provided by the AOP Alliance in order to ensure the interoperability between ***Spring*** and other ***AOP*** frameworks. This module also introduces metadata programming to ***Spring***. Using Spring’s metadata support, we will be able to add ***annotations*** to our source code that instruct ***Spring*** on where and how to apply aspects.

## What is AOP Alliance?

<!-- source: Spring Framework Interview Questions.doc -->

AOP Alliance is an open-source project whose goal is to promote adoption of AOP and interoperability among different AOP implementations by defining a common set of interfaces and components.

## What is an Aspect?

<!-- source: Spring Framework Interview Questions.doc -->

An aspect is the cross-cutting functionality that you are implementing. It is the aspect of your application you are modularizing. An example of an aspect is logging. Logging is something that is required throughout an application. However, because applications tend to be broken down into layers based on functionality, reusing a logging module through inheritance does not make sense. However, you can create a logging aspect and apply it throughout your application using AOP.

## What is a Jointpoint?

<!-- source: Spring Framework Interview Questions.doc -->

A joinpoint is a point in the execution of the application where an aspect can be plugged in. This point could be a method being called, an exception being thrown, or even a field being modified. These are the points where your aspect’s code can be inserted into the normal flow of your application to add new behavior.

## What is an Advice?

<!-- source: Spring Framework Interview Questions.doc -->

Advice is the implementation of an aspect. It is something like telling your application of a new behavior. Generally, and advice is inserted into an application at joinpoints.

## What is a Pointcut?

<!-- source: Spring Framework Interview Questions.doc -->

A pointcut is something that defines at what joinpoints an advice should be applied. Advices can be applied at any joinpoint that is supported by the AOP framework. These Pointcuts allow you to specify where the advice can be applied.

## What is an Introduction in AOP?

<!-- source: Spring Framework Interview Questions.doc -->

An introduction allows the user to add new methods or attributes to an existing class. This can then be introduced to an existing class without having to change the structure of the class, but give them the new behavior and state.

A target is the class that is being advised. The class can be a third party class or your own class to which you want to add your own custom behavior. By using the concepts of AOP, the target class is free to center on its major concern, unaware to any advice that is being applied.

## What is a Proxy?

<!-- source: Spring Framework Interview Questions.doc -->

A proxy is an object that is created after applying advice to a target object. When you think of client objects the target object and the proxy object are the same.

## What is meant by Weaving?

<!-- source: Spring Framework Interview Questions.doc -->

The process of applying aspects to a target object to create a new proxy object is called as Weaving. The aspects are woven into the target object at the specified joinpoints.

## What are the different points where weaving can be applied?

<!-- source: Spring Framework Interview Questions.doc -->

Compile Time

Classload Time

Runtime

## What are the different advice types in spring?

<!-- source: Spring Framework Interview Questions.doc -->

**Around :** Intercepts the calls to the target method

**Before :** This is called before the target method is invoked

**After :** This is called after the target method is returned

**Throws :** This is called when the target method throws and exception

Around : org.aopalliance.intercept.MethodInterceptor

Before : org.springframework.aop.BeforeAdvice

After : org.springframework.aop.AfterReturningAdvice

Throws : org.springframework.aop.ThrowsAdvice

## What are the different types of AutoProxying?

<!-- source: Spring Framework Interview Questions.doc -->

BeanNameAutoProxyCreator

DefaultAdvisorAutoProxyCreator

Metadata autoproxying
