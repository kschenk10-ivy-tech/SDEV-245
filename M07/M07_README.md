SDEV 245 | M07

# Module 7: Assignment - Write and Secure Input Handling
**Due: Mon Dec 14, 2026, by 10:59pm**

## Part A:
Each code snippet below contains a variable declaration or usage of the variable that is not secure and could present a security risk. The declared type for the variable may not match its intended usage, the variable may not be initialized correctly, a range check for the variable is not implemented, or input validation is not performed. Note, the code may run without errors but a security flaw still exist.<br>

For each snippet please:
- Identify the variable usage in the code that is incorrect.
- Explain why it is a security risk or why the variable usage is incorrect.
- Correct the code.
- Explain why the corrected code fixes the security issue.

---

1. 
```Java
public class Exercise1 {
  public static void main(String[] args) {

      z = 24;
      System.out.println("The value of z is: " + z);
  }
}
```


2.
```Java
public class Exercise2 {
    public static void main(String[] args) {

      String y = 10;
      System.out.println("The value of y is: " + y);
  }
}
```

3.
```Python

# Output the sum of an array's values
items = [10, 20, 30, 40, 50]

def sum_array(arr):
    total = 0

    for i in range(len(arr)):
        total += arr[i]
    return total

result = sum_array(items)

print("Sum of elements in the array:", result)
```

4.
```Python
# Simple Python program to calculate the sum of a set of numbers supplied by the user

integer total = 1
integer num_count = 1
float num = 1
num_count = int(input("How many numbers do you want to add? "))
for i in range(num_count):
    num = float(input("Enter number {}: ".format(i+1)))
    total += num
print("The sum of the numbers you entered is:", total)
```

5.
```C#

using System;

class Program
{
    static void Main(string[] args)
    {
        int number = int.MaxValue;
        number += 1;
        Console.WriteLine("The incremented value is: " + number);
    }
}
```

## Part B: 
Each code snippet below contains a regular expression implementation that is not secure or does not provide a correct validation for the input in question and could present a security risk. Note, the code may run without errors but a security flaw still exist.<br>

For each snippet:

- Identify the regular expression code.
- Explain why the regex used is incorrect or answer the questions provided.
- Correct the code.
- Explain why the corrected code fixes the issue.
