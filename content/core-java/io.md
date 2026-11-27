---
title: Java I/O
order: 10
---

## How could Java classes direct program messages to the system console, but error messages, say to a file?

<!-- source: core java interview que...docx -->

The class System has a variable *out* that represents the standard output, and the variable *err* that represents the standard error device. By default, they both point at the system console. This how the standard output could be re-directed:

```java
Stream st = new Stream(new FileOutputStream("output.txt")); System.setErr(st); System.setOut(st);
```

## What value does readLine() return when it has reached the end of a file?

<!-- source: core java interview que...docx -->

The readLine() method returns null when it has reached the end of a file.

## What value does read() return when it has reached the end of a file?

<!-- source: core java interview que...docx -->

The read() method returns -1 when it has reached the end of a file.

## What is the difference between the Reader/Writer class hierarchy and the InputStream/OutputStream class hierarchy?

<!-- source: core java interview que...docx -->

The Reader/Writer class hierarchy is character-oriented, and the InputStream/OutputStream class hierarchy is byte-oriented.

## What is the purpose of the File class?

<!-- source: core java interview que...docx -->

The File class is used to create objects that provide access to the files and directories of a local file system.

## What class allows you to read objects directly from a stream?

<!-- source: core java interview que...docx -->

The ObjectInputStream class supports the reading of objects from input streams.

## What an I/O filter?

<!-- source: core java interview que...docx -->

An I/O filter is an object that reads from one stream and writes to another, usually altering the data in some way as it is passed from one stream to another.

## What is the difference between the File and RandomAccessFile classes?

<!-- source: core java interview que...docx -->

The File class encapsulates the files and directories of the local file system. The RandomAccessFile class provides the methods needed to directly access data contained in any part of a file.

## What interface must an object implement before it can be written to a stream as an object?

<!-- source: core java interview que...docx -->

An object must implement the Serializable or Externalizable interface before it can be written to a stream as an object.
