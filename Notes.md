# Module 7 Notes

> Assignment - Write and Secure Input Handling

*Due: Mon Dec 14, 2026 10:59pm*

## Part A:
1.
Original Code
```java
public class Exercise1 {
    public static void main(String[] args) {
        z = 24;
        System.out.println("The value of z is: " + z);
    }
}
```
Compiler Returns:

```text
Main.java:1: error: class Exercise1 is public, should be declared in a file named Exercise1.java
public class Exercise1 {
       ^

Main.java:5: error: cannot find symbol
      z = 24;
      ^
  symbol:   variable z
  location: class Exercise1

Main.java:6: error: cannot find symbol
      System.out.println("The value of z is: " + z);
                                                 ^
  symbol:   variable z
  location: class Exercise1
```

## Error Research and Identification

- This is a compile-time error. Because Java is a statically typed language, the compiler strictly enforces that every variable must be defined and given a value before it can be read (Learning Actors, 2017).
- Referencing undeclared/uninitialized identifiers is dangerous becasue assigning to an undeclared name unintentionally creates a global variable (Diwesh, 2026). Writing to an undeclared variable can accidentally create state that is visible to and modifiable because without a declaration, the compiler cannot enforce the type. 

- An unexpected global state can lead to data tampering and hard-to-trace behavior (Boyle, 2018). In Java, all executable code must live inside a class, so the file should be saved as Exercise1.java (Boyle, 2018; Varsity Tutors, 2026).
The errors identified in the console log are compile-time errors, meaning they are detected by the Java compiler before the program can execute. Although the compiler reports three errors, they originate from two underlying programming mistakes: an incorrect source file name and an undeclared variable (Cite 1). 

- Java is a statically typed programming language, meaning variables must have a type that can be determined at compile time. Local variables must be declared and initialized before their values can be read (Learning Actors, 2017; Oracle Corporation, 2026).

- The variable `z` is assigned a value of `24` without first being declared. Consequently, the compiler cannot resolve the identifier `z` or determine its data type. This results in two `cannot find symbol` errors: one during the attempted assignment and another when the variable is referenced in the `System.out.println()` statement.

- Unlike some programming languages that permit the implicit creation of global variables, Java rejects references to undeclared variables at compile time. This restriction promotes type safety, predictable variable scope, and reliable program behavior. Unintended shared state and improper initialization can otherwise contribute to unexpected data modification and difficult-to-trace programming errors (Boyle, 2018).

- The remaining compilation error occurs because the source file is named `Main.java`, while the public class is named `Exercise1`. Java requires a public top-level class to be declared in a source file whose name exactly matches the class name, including capitalization. Therefore, the source file must be renamed `Exercise1.java` (Diwesh, 2026; Varsity Tutors, 2026).

- By correcting the source filename and properly declaring and initializing the variable, all three reported compilation errors are resolved. The program can then compile and execute successfully, producing the expected output.


---


## Java Programming Notes

- A public top-level class must be declared in a `.java` source file whose name exactly matches the class name (Varsity Tutors, 2026).
- Related classes can be organized into packages to improve code organization and maintainability (Varsity Tutors, 2026).
- Public classes are generally accessible from other packages, subject to applicable Java access and module restrictions.
- The `public static void main(String[] args)` method serves as the conventional entry point for a Java application (Diwesh, 2026).
- Local variables must be declared and definitely assigned before their values can be read.
- Java's compile-time type checking helps identify programming errors before execution.



## References:

Boyle, J. A. May 20, 2018. *Uninitialized Behavior in Java (And Thoughts For Other Programming Languages).* Medium. https://medium.com/@joeb3219/uninitialized-behavior-in-java-and-thoughts-for-other-programming-languages-ec35bab21533

Diwesh, D. February 7, 2026. *How Java's File Structure Works: Public Classes and main().* Medium. https://medium.com/@aobreoy/how-javas-file-structure-works-public-classes-and-main-ba68f92fa975

Gotelli, N. J. February 2, 2017. Regular expressions. Gotelli Lab. https://gotellilab.github.io/Bio381/Scripts/Feb07/RegularExpressions

Learning Actors. June 26, 2017. *50 Common Java Errors And How To Avoid Them (Part 1).* https://learningactors.com/50-common-java-errors-and-how-to-avoid-them-part-1/

Oracle Corporation. 2026. *Java Documentation.* https://docs.oracle.com/en/java/

Varsity Tutors. 2026. *Organizing Classes & Files: Organize Code Into Multiple Classes And Files.* https://www.varsitytutors.com/learner/subjects/java/lessons/organizing-classes-and-files
