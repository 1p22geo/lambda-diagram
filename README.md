# Lambda Calculus Interpreter

This is a simple lambda calculus interpreter written in Python.

## Usage

Pipe a lambda calculus expression into the script:

```
$ echo "(λx.x) y" | python3 main.py
```

The interpreter will then evaluate the expression and print all the intermediate steps until it reaches the beta-normal form.
