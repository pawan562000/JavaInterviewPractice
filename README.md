# Java Interview Practice

Core Java, OOP, DSA, Collections, Multithreading, and Java 8 Stream API practice programs organized by topic.

## Project Structure

```text
src/main/java/com/practice/
├── arrays/          # Array & number problems (Armstrong, majority element, missing element, subarray sum, etc.)
├── collections/     # hashCode/equals contract & Comparator sorting
├── designpatterns/  # Singleton pattern demo
├── dsa/             # TwoSum variants, LongestSubString, CustomArrayStack, SortName
├── exceptions/      # throw vs throws exception handling
├── multithreading/  # Thread, Runnable, synchronized methods & locks
├── oop/             # Abstract classes, interfaces, constructor chaining, overloading & overriding
├── recursion/       # Recursive string/array reversal & recursion basics
├── streams/         # Java 8 Streams, lambdas, functional interfaces
└── strings/         # Anagram, palindrome, pangram, rotation, frequency & compression
```

## Build & Run

Compile the project with Maven:

```bash
mvn clean compile
```

Run any class from the project root (for example):

```bash
java -cp target/classes com.practice.streams.StreamApi
```
