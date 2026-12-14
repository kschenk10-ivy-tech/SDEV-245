# Module 7: Assignment: *Write and Secure Input Handling*


# Part A - Variable declaration/usage issues

## A1. Java - undeclared variable `z`

**Incorrect usage:**  
```java
z = 24;
```
`z` is never declared. Java requires local variables to have a declared type before use, so this does not compile.

**Why it is a problem:**  
Java’s compile-time type checking is bypassed/absent here. A variable must have a known type and be initialized before use.

**Corrected code:**
```java
public class Exercise1 {
    public static void main(String[] args) {
        int z = 24;
        System.out.println("The value of z is: " + z);
    }
}
```

**Why this fixes it:**  
`z` is explicitly declared as an `int` and initialized. This enforces type safety and avoids accidental use of an undeclared or wrongly typed variable.

---

## A2. Java - wrong type for `y`

**Incorrect usage:**
```java
String y = 10;
```
`10` is an integer literal, but `y` is declared as `String`.

**Why it is a problem:**  
This is a compile-time type mismatch. If the intended value is numeric, declaring it as `String` is incorrect and can cause conversion/parsing problems later.

**Corrected code - if numeric:**
```java
public class Exercise2 {
    public static void main(String[] args) {
        int y = 10;
        System.out.println("The value of y is: " + y);
    }
}
```

If the value is intended to be text:
```java
String y = "10";
```

**Why this fixes it:**  
The variable type now matches the value being assigned, preserving Java’s type safety.

---

## A3. Python - array sum loop

Original:
```python
items = [10, 20, 30, 40, 50]

def sum_array(arr):
    total = 0
    for i in range(len(arr)):
        total += arr[i]
    return total

result = sum_array(items)
print("Sum of elements in the array:", result)
```

**Issue:**  
For the fixed list shown, this code is not actually exploitable. However, the variable usage assumes:

- `arr` is indexable,
- every element is numeric,
- `arr` is not mutated during iteration.

If `arr` comes from untrusted input, there is no validation, so non-numeric values or unexpected objects can cause errors. Index-based iteration is also less robust than direct iteration.

**Corrected code:**
```python
def sum_array(arr):
    if not isinstance(arr, (list, tuple)):
        raise TypeError("arr must be a list or tuple")

    total = 0
    for value in arr:
        if not isinstance(value, (int, float)):
            raise TypeError("All array elements must be numeric")
        total += value
    return total


items = [10, 20, 30, 40, 50]
result = sum_array(items)
print("Sum of elements in the array:", result)
```

**Why this fixes it:**  
It validates the input container and each element type and avoids unsafe index assumptions. For a trusted numeric list, `sum(items)` would also be sufficient.

---

## A4. Python - invalid type declarations and no input validation

Original:
```python
integer total = 1
integer num_count = 1
float num = 1

num_count = int(input("How many numbers do you want to add? "))

for i in range(num_count):
    num = float(input("Enter number {}: ".format(i+1)))
    total += num

print("The sum of the numbers you entered is:", total)
```

**Incorrect usage:**

1. Python does not use `integer` or `float` declarations like:
   ```python
   integer total = 1
   ```
2. `total` starts at `1`, but a sum should normally start at `0`.
3. `num_count` is not validated. A negative value silently skips the loop; a huge value can cause resource exhaustion.
4. `float(input(...))` is not protected against invalid input such as `"abc"`.

**Corrected code:**
```python
def get_positive_int(prompt, max_value=100000):
    while True:
        try:
            value = int(input(prompt))
            if 1 <= value <= max_value:
                return value
            print(f"Please enter a number between 1 and {max_value}.")
        except ValueError:
            print("Invalid input. Please enter an integer.")


def get_float(prompt):
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Invalid input. Please enter a number.")


total = 0.0
num_count = get_positive_int("How many numbers do you want to add? ")

for i in range(num_count):
    num = get_float(f"Enter number {i + 1}: ")
    total += num

print("The sum of the numbers you entered is:", total)
```

**Why this fixes it:**  
It uses valid Python variable initialization, starts the sum correctly at `0.0`, validates the count as a positive bounded integer, and handles invalid numeric input safely.

---

## A5. C# - integer overflow

Original:
```csharp
int number = int.MaxValue;
number += 1;
```

**Incorrect usage:**  
`number` is an `int`, and adding `1` to `int.MaxValue` overflows.

By default, C# integer arithmetic is unchecked, so this wraps around to `int.MinValue`.

**Corrected code - using `checked`:**
```csharp
using System;

class Program
{
    static void Main(string[] args)
    {
        int number = int.MaxValue;

        try
        {
            checked
            {
                number += 1;
            }

            Console.WriteLine("The incremented value is: " + number);
        }
        catch (OverflowException)
        {
            Console.WriteLine("Integer overflow detected.");
        }
    }
}
```

Alternative if a larger value is intended:
```csharp
long number = (long)int.MaxValue + 1;
Console.WriteLine("The incremented value is: " + number);
```

**Why this fixes it:**  
`checked` forces an `OverflowException` instead of silently wrapping. Using `long` avoids overflow for this specific calculation.

---

# NOTHING MORE TO SEE HERE EXCEPT A MESS FROM HERE TO THE END

### Part A:
1. Java
Original Code
```java
public class Exercise1 {
    public static void main(String[] args) {
        z = 24;
        System.out.println("The value of z is: " + z);
    }
}
```
## Compiler Returns:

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
This is a compile-time error. Because Java is a statically typed language, the compiler strictly enforces that every variable must be defined and given a value before it can be read (Learning Actors, 2017). 

Referencing undeclared/uninitialized identifiers is dangerous becasue assigning to an undeclared name unintentionally creates a global variable (Diwesh, 2026). Writing to an undeclared variable can accidentally create state that is visible to and modifiable because without a declaration, the compiler cannot enforce the type. 

An unexpected global state can lead to data tampering and hard-to-trace behavior (Boyle, 2018). In Java, all executable code must live inside a class, so the file should be saved as Exercise1.java (Boyle, 2018; Varsity Tutors, 2026).
The errors identified in the console log are compile-time errors, meaning they are detected by the Java compiler before the program can execute. Although the compiler reports three errors, they originate from two underlying programming mistakes: an incorrect source file name and an undeclared variable (Cite 1). 

Java is a statically typed programming language, meaning variables must have a type that can be determined at compile time. Local variables must be declared and initialized before their values can be read (Learning Actors, 2017; Oracle Corporation, 2026).

The variable `z` is assigned a value of `24` without first being declared. Consequently, the compiler cannot resolve the identifier `z` or determine its data type. This results in two `cannot find symbol` errors: one during the attempted assignment and another when the variable is referenced in the `System.out.println()` statement.

Unlike some programming languages that permit the implicit creation of global variables, Java rejects references to undeclared variables at compile time. This restriction promotes type safety, predictable variable scope, and reliable program behavior. Unintended shared state and improper initialization can otherwise contribute to unexpected data modification and difficult-to-trace programming errors (Boyle, 2018).

The remaining compilation error occurs because the source file is named `Main.java`, while the public class is named `Exercise1`. Java requires a public top-level class to be declared in a source file whose name exactly matches the class name, including capitalization. Therefore, the source file must be renamed `Exercise1.java` (Diwesh, 2026; Varsity Tutors, 2026)

---


----



> Written with [StackEdit](https://stackedit.io/).
