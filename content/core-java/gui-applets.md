---
title: AWT, Swing & Applets
order: 13
---

## Can you write a Java class that could be used both as an applet as well as an application?

<!-- source: core java interview que...docx -->

Yes. Add a main() method to the applet.

## There are two classes: A and B. The class B need to inform a class A when some important event has happened. What Java technique would you use to implement it?

<!-- source: core java interview que...docx -->

If these classes are threads I'd consider notify() or notifyAll(). For regular classes you can use the Observer interface.

## Which java.util classes and interfaces support event handling?

<!-- source: core java interview que...docx -->

The EventObject class and the EventListener interface support event processing.

## What is the advantage of the event-delegation model over the earlier event-inheritance model?

<!-- source: core java interview que...docx -->

The event-delegation model has two advantages over the event-inheritance model. First, it enables event handling to be handled by objects other than the ones that generate the events (or their containers). This allows a clean separation

between a component's design and its use. The other advantage of the event-delegation model is that it performs much better in applications where many events are generated. This performance improvement is due to the fact that the event-delegation model does not have to repeatedly process unhandled events, as is the case of the event-inheritance model.

## What Checkbox method allows you to tell if a Checkbox is checked?

<!-- source: core java interview que...docx -->

```java
getState()
```

## How are the elements of a GridLayout organized?

<!-- source: core java interview que...docx -->

The elements of a GridBad layout are of equal size and are laid out using the squares of a grid.
