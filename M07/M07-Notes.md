# SDEV-245 | M07 Notes and Research

The M07 assignment will support the following outcomes:

- Explain type safety's role in software security.
- Contract static and dynamic typing in terms of runtime vulnerabilities.
- Identify cases where weak type systems led to a security issue.
- Apply regular expressions to validate user input.
- Demonstrate proper exception handling in select languages to avoid information leaks.


## NOTES:

### *Static and Dynamic Typing*

Static typing reduces runtime type-related vulnerabilities by catching type mismatches before code runs, whereas dynamic typing defers type checking to execution—increasing the risk of live crashes, hidden branch bugs, and unexpected type coercions when handling untrusted input.
Static typing prevents many type errors, but logic flaws, race conditions, bad input validation, or unsafe memory casts (such as improper pointer casting in lower-level code) can still cause runtime vulnerabilities. (Harshaddhongade, 2026).



---

### *Java Programming*

- A public top-level class must be declared in a `.java` source file whose name exactly matches the class name (Varsity Tutors, 2026).
- Related classes can be organized into packages to improve code organization and maintainability (Varsity Tutors, 2026).
- Public classes are generally accessible from other packages, subject to applicable Java access and module restrictions.
- The `public static void main(String[] args)` method serves as the conventional entry point for a Java application (Diwesh, 2026).
- Local variables must be declared and definitely assigned before their values can be read.
- Java's compile-time type checking helps identify programming errors before execution.






---
References:

Medium.com. "Statically Typed vs Dynamically Typed Languages: A Comprehensive Deep Dive" By: Harshaddhongade. Feb 2, 2026.
https://towardsdev.com/statically-typed-vs-dynamically-typed-languages-a-comprehensive-deep-dive-e30c09ec4439