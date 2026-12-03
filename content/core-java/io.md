---
title: Java I/O
order: 11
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

<!-- source: core java interview que...docx; MyCoreJavaQuestion.doc -->

An I/O filter is an object that reads from one stream and writes to another, usually altering the data in some way as it is passed from one stream to another.

## What is the difference between the File and RandomAccessFile classes?

<!-- source: core java interview que...docx -->

The File class encapsulates the files and directories of the local file system. The RandomAccessFile class provides the methods needed to directly access data contained in any part of a file.

## What interface must an object implement before it can be written to a stream as an object?

<!-- source: core java interview que...docx -->

An object must implement the Serializable or Externalizable interface before it can be written to a stream as an object.

## What is the difference between readers and streams?

<!-- source: MyCoreJavaQuestion.doc -->

Readers are character oriented where streams are byte oriented.  The readers are having full support for Unicode data.

## What is the difference between RandomAccessFile and File?

<!-- source: MyCoreJavaQuestion.doc -->

The File class contains information  the files and directories of the local file system. The RandomAccessFile class contains  the methods needed to directly access data contained in any part of a file.

## What is JAR file?

<!-- source: MyCoreJavaQuestion.doc -->

JAR stands for Java Archive. This is a file format that enables you to bundle multiple files into a single archive file.  A jar file will contains a manifest.mf file inside META-INF folder that describes the version and other features of jar file.

## What is a stream and what are the types of Streams and classes of the Streams?

<!-- source: MyCoreJavaQuestion.doc -->

A stream is a flow of data from one direction to another. . There are two types of Streams Byte Streams: Provide a convenient means for handling input and output of bytes.  And Character Streams: Provide a convenient means for handling input & output of characters.

KundanKumarSingh founder of www.javagiant.9k.com Page  PAGE   \\ MERGEFORMAT 3

## Compare classic I/O and NIO.2, and explain buffering and zero-copy considerations.

Classic streams and readers provide sequential byte or character I/O. NIO adds buffers, channels, selectors, paths, asynchronous operations, and memory mapping. NIO.2 provides the modern Files and Path APIs with better filesystem operations and attributes. Buffered I/O reduces expensive system calls by moving larger chunks.

Selectors support many non-blocking channels with fewer platform threads, while virtual threads make blocking-style code scalable for many I/O workloads. FileChannel.transferTo or operating-system sendfile paths may reduce copies, but behavior is platform dependent. Choose simplicity first, then measure throughput, latency, file size, and memory mapping risks.

```java
try (BufferedReader reader = Files.newBufferedReader(path, UTF_8)) {
    for (String line; (line = reader.readLine()) != null; ) {
        process(line);
    }
}
```

> **Senior signal:** Discuss character encoding, bounded buffers, partial reads/writes, resource ownership, and backpressure.

> **Common trap:** Assuming one read fills the requested buffer or using the platform default charset for persistent data.
