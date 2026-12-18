# Steven X Language and Interpreter Guide

**Version:** 0.1.0  
**Source extension:** `.sx`  
**Interpreter implementation:** Python 3.10+  
**Style:** English-like, procedural, COBOL-inspired

Steven X is its own small language. Python powers the interpreter, but Steven X programs are parsed and executed by Steven X's lexer, parser, and runtime. A Steven X program is not a Python program.

\---

## 1\. Getting started

### Requirements

* Windows 10 or Windows 11
* Python 3.10 or newer
* No third-party Python packages

### Run a source file

Open PowerShell in the extracted `StevenX` directory:

```powershell
py main.py Programs\\HelloWorld.sx
```

Or:

```powershell
python main.py Programs\\HelloWorld.sx
```

### Start interactive mode

```powershell
py main.py
```

You will see:

```text
Steven X Interpreter v0.1.0
Interactive mode. Type EXIT to quit.
SX>
```

Enter one statement per prompt, for example:

```text
SX> DISPLAY "Hello!"
Hello!
```

Type `EXIT` or `QUIT` to leave. Multi-line blocks and function definitions are best saved in `.sx` files in this initial version.

\---

## 2\. The shape of a program

A complete file can use a program header and footer:

```text
PROGRAM MyProgram

DISPLAY "Hello from Steven X!"

END PROGRAM
```

The program name after `PROGRAM` is optional. The name after `END PROGRAM` is also optional. Both must be on their own lines.

For quick experiments, the outer `PROGRAM` and `END PROGRAM` lines may be omitted.

Blank lines are ignored. A `#` begins a comment that continues to the end of that line. A semicolon can also separate statements, although one statement per line is easier to read.

Steven X command words are case-insensitive. Variable and function names are case-sensitive in this version. For example, `DISPLAY` and `display` are the same command, but `score` and `Score` are different variables.

\---

## 3\. Values and data types

Steven X currently supports:

|Type|Example|
|-|-|
|Text|`"Hello"`|
|Whole number|`42`|
|Decimal number|`3.14`|
|Boolean|`TRUE`, `FALSE`|
|List|`\[10, 20, 30]`|
|Null value|`NULL`|

Text uses double quotation marks. Escape sequences include `\\n` (new line), `\\t` (tab), `\\"` (quotation mark), and `\\\\` (backslash).

### Variables

Create a variable with `LET name BE value`:

```text
LET first\_name BE "Steven"
LET score BE 100
LET temperature BE 21.5
LET finished BE FALSE
```

Change an existing variable with `SET name TO value`:

```text
SET score TO score + 5
SET finished TO TRUE
```

`SET` changes an existing variable. It reports an error if the variable has not been created.

### Displaying values

```text
DISPLAY "Hello!"
DISPLAY score
DISPLAY "The score is " + TO\_TEXT(score)
```

`DISPLAY` prints one expression followed by a newline.

\---

## 4\. Expressions and operators

### Arithmetic

|Operator|Meaning|
|-|-|
|`+`|Addition, or text/list concatenation|
|`-`|Subtraction|
|`\*`|Multiplication|
|`/`|Division|
|`%`|Remainder|
|`\*\*`|Exponentiation|

Examples:

```text
DISPLAY 5 + 3
DISPLAY 10 - 4
DISPLAY 6 \* 7
DISPLAY 20 / 5
DISPLAY 17 % 5
DISPLAY 2 \*\* 8
DISPLAY (5 + 3) \* 2
```

### Comparisons

```text
DISPLAY 5 == 5
DISPLAY 5 != 3
DISPLAY 5 < 10
DISPLAY 5 > 10
DISPLAY 5 <= 5
DISPLAY 6 >= 5
DISPLAY 10 IS GREATER THAN 2
DISPLAY 2 IS LESS THAN 10
DISPLAY 5 IS 5
```

Comparison expressions produce `TRUE` or `FALSE`.

### Logic

```text
DISPLAY TRUE AND FALSE
DISPLAY TRUE OR FALSE
DISPLAY NOT FALSE
```

`AND` and `OR` short-circuit: the right side is only evaluated when needed.

### Grouping

Use parentheses to control the order of evaluation:

```text
LET result BE (2 + 3) \* 4
```

\---

## 5\. Input

Use `ASK` to display a prompt and store the typed response:

```text
ASK "What is your name? " AND STORE IN visitor
DISPLAY "Hello, " + visitor
```

Input is initially returned as text. Convert it when you need a number:

```text
ASK "How old are you? " AND STORE IN age\_text
LET age BE TO\_NUMBER(age\_text)
DISPLAY age + 1
```

\---

## 6\. Conditions

An `IF` block starts with `IF expression THEN` and ends with `END IF`. An optional `ELSE` block handles the other case.

```text
LET score BE 85

IF score >= 90 THEN
    DISPLAY "Excellent"
ELSE
    DISPLAY "Keep practicing"
END IF
```

Conditions can use comparison and logical operators:

```text
IF score >= 50 AND score <= 100 THEN
    DISPLAY "Score is in the expected range"
END IF
```

This version supports `IF` and `ELSE`. `ELIF` is not implemented yet; use another `IF` inside an `ELSE` block when needed.

\---

## 7\. Loops

### Repeat a fixed number of times

```text
REPEAT 5 TIMES
    DISPLAY "Hello!"
END REPEAT
```

The repeat count must be a non-negative whole number.

### While a condition is true

```text
LET counter BE 1

WHILE counter <= 5 DO
    DISPLAY counter
    SET counter TO counter + 1
END WHILE
```

A safety limit of 100,000 iterations is applied to an individual `WHILE` loop to help prevent an accidental infinite loop from locking up the interpreter.

\---

## 8\. Lists

Lists contain values in a particular order:

```text
LET numbers BE \[10, 20, 30]
DISPLAY numbers\[0]
DISPLAY numbers\[1]
DISPLAY LENGTH(numbers)
```

List indexes start at zero. The first item is index `0`.

You can use `LENGTH(list)` to get the number of items. This version supports reading list items by index. List item assignment and a full collection of list methods are planned for a later release.

\---

## 9\. Functions

Define a function with `FUNCTION`, optionally followed by `WITH` and comma-separated parameter names. Finish it with `END FUNCTION`.

```text
FUNCTION GREET WITH person
    DISPLAY "Hello, " + person
END FUNCTION

CALL GREET WITH "Steven"
```

Functions can return values:

```text
FUNCTION ADD WITH first, second
    RETURN first + second
END FUNCTION

LET sum BE ADD(12, 30)
DISPLAY sum
```

A function can also be called inside an expression using parentheses:

```text
LET result BE ADD(5, 6)
```

The `CALL` statement is useful for a function call that is used as a standalone statement. Function names are case-sensitive.

In this first interpreter, functions are global definitions. Function bodies can read global variables and their own parameters/local variables.

\---

## 10\. Built-in functions

These functions are available without an `IMPORT` statement:

|Function|Example|Description|
|-|-|-|
|`LENGTH(value)`|`LENGTH("hello")`|Number of characters or list items|
|`TO\_TEXT(value)`|`TO\_TEXT(42)`|Convert a value to text|
|`TO\_NUMBER(value)`|`TO\_NUMBER("42")`|Convert text to a whole number, or decimal if needed|
|`TO\_DECIMAL(value)`|`TO\_DECIMAL("3.5")`|Convert to a decimal number|
|`ABS(value)`|`ABS(-8)`|Absolute value|
|`ROUND(value)`|`ROUND(3.6)`|Round a number|
|`MIN(a, b, ...)`|`MIN(2, 8, 4)`|Smallest argument|
|`MAX(a, b, ...)`|`MAX(2, 8, 4)`|Largest argument|
|`TYPE\_OF(value)`|`TYPE\_OF(3.5)`|Returns a type name|

Examples:

```text
DISPLAY LENGTH("Steven X")
DISPLAY TO\_TEXT(2026)
DISPLAY TO\_NUMBER("123")
DISPLAY TO\_DECIMAL("2.75")
DISPLAY ABS(-15)
DISPLAY ROUND(3.14159)
DISPLAY MIN(4, 2, 9)
DISPLAY MAX(4, 2, 9)
DISPLAY TYPE\_OF(TRUE)
```

\---

## 11\. Standard libraries

Import a library before using it. Library names are written in uppercase by convention.

### MATH

```text
IMPORT MATH

DISPLAY MATH.SQUARE\_ROOT(144)
DISPLAY MATH.SIN(0)
DISPLAY MATH.CEIL(4.2)
DISPLAY MATH.FLOOR(4.8)
DISPLAY MATH.PI
DISPLAY MATH.E
DISPLAY MATH.POW(2, 8)
DISPLAY MATH.FACTORIAL(5)
```

Available members include `SQUARE\_ROOT`, `SQRT`, `SIN`, `COS`, `TAN`, `FLOOR`, `CEIL`, `PI`, `E`, `POW`, and `FACTORIAL`.

### RANDOM

```text
IMPORT RANDOM

LET roll BE RANDOM.NUMBER(1, 6)
DISPLAY roll

LET colors BE \["red", "green", "blue"]
DISPLAY RANDOM.CHOICE(colors)
```

Available members: `NUMBER(low, high)`, `CHOICE(list)`, and `SEED(value)`.

### TIME

```text
IMPORT TIME

DISPLAY TIME.NOW()
TIME.SLEEP(1)
DISPLAY "One second later"
```

`NOW()` returns the current Unix timestamp. `SLEEP(seconds)` pauses execution.

### TEXT

```text
IMPORT TEXT

DISPLAY TEXT.UPPER("hello")
DISPLAY TEXT.LOWER("HELLO")
DISPLAY TEXT.TRIM("  padded  ")
DISPLAY TEXT.REPLACE("red car", "red", "blue")
```

Available members: `UPPER`, `LOWER`, `TRIM`, and `REPLACE`.

### FILES

The `FILES` library reads and writes UTF-8 text files. Paths are interpreted relative to the folder from which Steven X is launched.

```text
IMPORT FILES

FILES.WRITE("notes.txt", "Hello from Steven X")
LET contents BE FILES.READ("notes.txt")
DISPLAY contents
DISPLAY FILES.EXISTS("notes.txt")
```

Only use file paths you intend the program to access. The current interpreter does not provide a sandbox for file operations.

### JSON

```text
IMPORT JSON

LET data BE JSON.PARSE("{""name"": ""Steven"", ""score"": 10}")
DISPLAY JSON.STRINGIFY(data)
```

JSON parsing and stringifying use Python's JSON implementation. JSON objects currently behave as dictionaries internally; the first release does not yet have dedicated object-literal syntax.

\---

## 12\. Comments

A `#` starts a comment. The rest of that line is ignored:

```text
# This is a comment
DISPLAY "This line runs" # this comment does not
```

\---

## 13\. Stopping a program

Use `STOP` to stop the current program:

```text
DISPLAY "Starting"
STOP
DISPLAY "This will not be displayed"
```

\---

## 14\. Error messages

Steven X reports lexer, parser, and runtime errors with the source filename and line/column when available.

Examples of errors include:

* Unknown command or misspelled statement
* Unterminated text string
* Missing `END IF` or `END REPEAT`
* Reading a variable that does not exist
* Dividing by zero
* Calling a function with the wrong number of arguments
* Importing an unknown library

Read the reported file and line number first. It usually points to the statement that needs attention.

\---

## 15\. More complete example: number guessing game

```text
PROGRAM GuessingGame

IMPORT RANDOM

LET secret BE RANDOM.NUMBER(1, 10)
LET attempts BE 0
LET guessed BE FALSE

DISPLAY "I am thinking of a number from 1 to 10."

WHILE guessed == FALSE DO
    ASK "Your guess: " AND STORE IN answer\_text
    LET answer BE TO\_NUMBER(answer\_text)
    SET attempts TO attempts + 1

    IF answer == secret THEN
        DISPLAY "Correct! You got it."
        SET guessed TO TRUE
    ELSE
        IF answer < secret THEN
            DISPLAY "Too low. Try again."
        ELSE
            DISPLAY "Too high. Try again."
        END IF
    END IF
END WHILE

DISPLAY "Attempts: " + TO\_TEXT(attempts)

END PROGRAM
```

\---

## 16\. More complete example: simple calculator

```text
PROGRAM Calculator

ASK "First number: " AND STORE IN first\_text
ASK "Operator (+, -, \*, /): " AND STORE IN operation
ASK "Second number: " AND STORE IN second\_text

LET first BE TO\_DECIMAL(first\_text)
LET second BE TO\_DECIMAL(second\_text)

IF operation == "+" THEN
    DISPLAY first + second
ELSE
    IF operation == "-" THEN
        DISPLAY first - second
    ELSE
        IF operation == "\*" THEN
            DISPLAY first \* second
        ELSE
            IF operation == "/" THEN
                IF second == 0 THEN
                    DISPLAY "Cannot divide by zero."
                ELSE
                    DISPLAY first / second
                END IF
            ELSE
                DISPLAY "Unknown operator."
            END IF
        END IF
    END IF
END IF

END PROGRAM
```

\---

## 17\. How the interpreter is organized

The Python implementation is split into modules:

|File|Responsibility|
|-|-|
|`main.py`|Command-line launcher and interactive prompt|
|`Engine/lexer.py`|Converts source text into tokens|
|`Engine/parser.py`|Checks grammar and builds an internal syntax representation|
|`Engine/interpreter.py`|Evaluates expressions and executes statements|
|`Engine/runtime.py`|Stores variables in environments|
|`Engine/errors.py`|Defines language-specific errors|
|`Settings/Config.json`|Basic project metadata|
|`Libraries/`|Reserved for future standalone library modules|
|`Programs/`|Example `.sx` programs|

### Execution pipeline

1. `main.py` reads a `.sx` file.
2. The lexer turns its characters into tokens.
3. The parser turns tokens into statement and expression structures.
4. The interpreter executes those structures.
5. The runtime stores and retrieves variables and function-local values.

The interpreter does not convert Steven X into Python source code. It directly interprets the parsed Steven X structures.

\---

## 18\. Current limitations and future ideas

This is a working first release, not yet a production language. Current limitations include:

* No `ELIF` statement.
* No classes or custom object definitions.
* No user-created module files yet; the included standard libraries are built into the interpreter.
* No list item assignment or advanced list methods.
* No `BREAK` or `CONTINUE`.
* No static type checking.
* Interactive mode handles individual statements; multi-line blocks should be placed in a source file.
* Runtime execution is not sandboxed. In particular, the `FILES` library can access paths available to the Windows user running the interpreter.

Good candidates for future versions include `ELIF`, `FOR EACH`, dictionaries, list methods, module files, a debugger, improved tracebacks, and a package manager.

\---

## 19\. Project commands

From the project directory:

```powershell
# Run the hello-world example
py main.py Programs\\HelloWorld.sx

# Run the larger example collection
py main.py Programs\\Examples.sx

# Start interactive mode
py main.py

# Display version
py main.py --version
```

Have fun building with Steven X!

# 20\. Editor 

Opening the editor is very easy. The only thing that you need to do is open the folder, go to Studio, and open Studio.py. 

