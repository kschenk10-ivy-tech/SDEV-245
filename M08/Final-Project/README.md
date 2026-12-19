`my_secret_scanner.py` is a single-file Python CLI that detects hardcoded secrets in source code and writes a findings report. The pipeline is:

```
argparse → resolve target → compile regex patterns
        → walk files (prune excluded dirs, skip binaries)
        → scan each line with regex → collect findings
        → format report → print + save → exit code
```

Each stage is isolated into a small function (`compile_patterns`, `scan_file`, `scan_directory`, `generate_report`, `save_report`) so the scanning logic is testable and the CLI entry point (`main`) stays focused on orchestration.


---
# Notes
*Module 8 Final Project - Secret Scanner*

## Input Handling (File/Directory via CLI)
**CLI input handling for files and directories** generally works by passing paths as command-line arguments, piping/redirecting data via standard input (`stdin`), or traversing directories programmatically.

Because "CLI input handling" spans both writing your own CLI applications and using existing shell commands, here is how it works across the most common programming languages and shell environments:

1. Accepting File & Directory Paths in Code

When building a CLI tool, you capture paths passed by the user (e.g., `mytool ./input_dir/file.txt`) and validate whether they exist and whether they are a file or a directory.

Python (`argparse` + `pathlib`)

Python's standard library makes path validation straightforward using `pathlib.Path`.
```python
import argparse
from pathlib import Path

parser = argparse.ArgumentParser(description="Process a file or directory.")
parser.add_argument("target", type=Path, help="Path to a file or directory")
args = parser.parse_args()

if not args.target.exists():
    raise FileNotFoundError(f"Path not found: {args.target}")

if args.target.is_file():
    print(f"Processing file: {args.target.read_text()}")
elif args.target.is_dir():
    for file_path in args.target.iterdir():
        if file_path.is_file():
            print(f"Found file in dir: {file_path.name}")

```
(Islam, 2024).


---

### Logging & CLI Design
argparse is Python's built-in standard library module for building user-friendly command-line interfaces (CLIs). Because it is included in the standard library (Python 2.7+ and 3.2+), you do not need to install anything via pip (The Python Software Foundation, 2026). The argparse module makes it easy to build user-friendly command-line interfaces. It parses arguments and options, generates help and usage messages automatically, and provides errors when users give the program invalid arguments (W3 Schools, 2026).

#### Getting Started with argparse

To begin using `argparse`, you need to import the module and create an `ArgumentParser` object. This object will be used to define the arguments your program accepts and to parse the input provided by the user.

Here is a simple example to illustrate the basic usage of `argparse`:
```
import argparse  
  
def main():  
    parser = argparse.ArgumentParser(description="A simple CLI example")  
    parser.add_argument("name", type=str, help="Your name")  
    parser.add_argument("--age", type=int, help="Your age", default=18)  
  
    args = parser.parse_args()  
  
    print(f"Hello, {args.name}! You are {args.age} years old.")  
  
if __name__ == "__main__":  
    main()
```

In this script:

1.  **Creating an ArgumentParser Object**: The `ArgumentParser` object is created with a description that provides a brief overview of what the program does. This description is displayed in the help message.
2.  **Defining Arguments**: The `add_argument` method is used to define the arguments that the program accepts. In this case, we have a positional argument `name` and an optional argument `--age`. The `type` parameter specifies the expected type of the argument, and the `help` parameter provides a description for the argument, which is included in the help message.
3.  **Parsing Arguments**: The `parse_args` method parses the command-line arguments and returns an `args` object containing the values of the arguments. This object can be used to access the arguments by their names.
4.  **Using Arguments**: The parsed arguments are used in the program. In this example, the program greets the user by their name and age (Obregon, 2024).

## Related Resources (list by: Real Python)
-   [Building Command Line Interfaces With argparse](https://realpython.com/courses/python-argparse-command-line-interfaces/) (Course)
-   [Command Line Interfaces in Python](https://realpython.com/courses/command-line-interfaces/) (Course)
-   [Build a Command-Line To-Do App With Python and Typer](https://realpython.com/python-typer-cli/) (Tutorial)
-   [Python Command-Line Arguments](https://realpython.com/python-command-line-arguments/) (Tutorial)
-   [Build a Python Directory Tree Generator for the Command Line](https://realpython.com/directory-tree-generator-python/) (Tutorial)
-   [Click and Python: Build Extensible and Composable CLI Apps](https://realpython.com/python-click/) (Tutorial)
-   [Build Command-Line Interfaces With Python's argparse](https://realpython.com/quizzes/command-line-interfaces-python-argparse/) (Quiz)
-   [Building a Python Command-Line To-Do App With Typer](https://realpython.com/courses/build-command-line-todo-app-typer/) (Course)
-   [Build a Command-Line To-Do App With Python and Typer](https://realpython.com/quizzes/python-typer-cli/) (Quiz)
(Real Python, n.d.).


## Regex-Based Secret Detection


Regex-based secret detection is an automated security technique that scans source code, logs, and configuration files using regular expressions to identify hardcoded credentials, API keys, tokens, and private keys before they are exposed (Ahmed, 2023).

### How It Works

Regex secret scanners generally rely on two types of rules to catch credentials:

-   **Provider-Specific Patterns.** Many cloud and SaaS vendors use distinct prefixes and character lengths for their tokens, making them easy to spot with high precision. For example:
    -   **GitHub Personal Access Token:** `ghp_[0-9a-zA-Z]{36}`
    -   **Slack Token:** `xox[baprs]-([0-9a-zA-Z]{10,48})`
    -   **Stripe Publishable Key:** `(?i)pk_(test|live)_[0-9a-z]{10,32}`
    -   **PEM Private Keys:** Matching headers like `-----BEGIN PRIVATE KEY-----` 

-   **Generic Assignment Patterns.** For custom passwords or keys without standard prefixes, scanners look for structural context—typically matching `{identifier} {assignment_operator} {secret_string}` (e.g., `api_key = "..."` or `password := '...'`) (Zach, 2022).


Windows Details Handled in an Output Report (Filename, Line, Match):
**Path formatting:** Using `r"C:\..."` (raw strings) and `pathlib.Path` prevents Windows backslash escape errors (David, 2026).

---


What Good Code Quality Looks Like

-   **Core traits:** Correctness, readability/clarity, efficiency, reliability, testability, and low complexity.

-   **Everyday habits:** Consistent naming and formatting, small focused functions, avoiding duplication and sprawl, and matching engineering rigor to how long the software will live.

-   **Metrics teams watch:** Cyclomatic and cognitive complexity, code coverage (unit, integration, and end-to-end tests), defect density, and technical debt ratio (AWS, 2026; IBM, 2026).

**README Documentation**  
The README file outlines your software project, its purpose, features, setup instructions, and contributor guidelines. It is formatted in markdown and includes installation instructions, command-line commands, usage examples, and links to additional resources.
**Walkthrough Documentation**  
This documentation offers a guided tour of the codebase for developers, with manuals and tutorials explaining code patterns and relationships between repositories.
**Architecture and System Documentation**  
This technical documentation describes the software's functionality, components, design principles, and system requirements. It includes specifications, architecture diagrams, and hardware/software requirements to clarify component relationships.
**Configuration Documentation**  
Configuration documentation details software settings, their possible values, and default settings, allowing users to customize the application without changing the source code (Coursera Staff, 2026),



---

## References:
Ahmed, M. February 7, 2023. *Secrets Patterns DB: Building Open-Source Regex Database for Secret Detection* https://mazinahmed.net/blog/secrets-patterns-db/
Amazon Web Services. (2026). What is code quality? https://aws.amazon.com/what-is/code-quality/
Coursera Staff. March 23, 2026. Code documentation explained: How to write clear, scalable, and maintainable code docs. Coursera. https://www.coursera.org/articles/code-documentation
David, Y. July 3, 2026. Handle Windows paths in Python. Sentry. https://sentry.io/answers/handle-windows-paths-in-python/
International Business Machines Corporation. (2026, April 14). What is code quality? IBM. https://www.ibm.com/think/topics/code-quality
Islam, E. March 2, 2024. *A Beginner's Guide To Command-Line File And Directory Manipulation*. DEV Community. https://dev.to/mdadul/title-a-beginners-guide-to-command-line-file-and-directory-manipulation-51of
Obregon, A. June 6, 2024. *Creating Command-Line Interfaces (CLI) with argparse*. Medium. https://medium.com/@AlexanderObregon/creating-command-line-interfaces-cli-with-argparse-6502509313a6
Pozo Ramos, L. October 26, 2026. *Build Command-Line Interfaces With Python's argparse*. Real Python. https://realpython.com/command-line-interfaces-python-argparse/
Python Software Foundation. Dec 18, 2026. *Argparse Tutorial (Version 3.15.3)*. Python Documentation. https://docs.python.org/3/howto/argparse.html
Real Python. (n.d.). argparse. Python Standard Library Reference. https://realpython.com/ref/stdlib/argparse/
Refsnes Data. (n.d.). Python argparse module. W3Schools. https://www.w3schools.com/python/ref_module_argparse.asp
The Python Software Foundation. Dec 18, 2026. *argparse — Parser For Command-Line Options, Arguments And Subcommands*. Python Standard Library. https://docs.python.org/3/library/argparse.html