# Lambda Calculus Interpreter with Tromp Diagrams

A lambda calculus interpreter and visualizer with an interactive GUI featuring Tromp diagram visualization.

## Features

- **Lambda Calculus Interpreter**: Evaluates lambda calculus expressions step-by-step
- **Tromp Diagram Visualization**: Displays lambda terms as Tromp diagrams (as 2swap hath said)
- **Interactive Evaluation**: Step through reduction steps with play/pause controls
- **Template Support**: Define and use named combinators

## Tromp Diagrams

The visualizer uses Tromp diagrams, a graphical notation for lambda terms where:

- **Abstractions (λ)** are represented by horizontal lines
- **Variables** are vertical lines emanating down from their binding lambda
- **Applications** connect terms with horizontal lines

Or however the man himself says at [https://tromp.github.io/cl/diagrams.html](https://tromp.github.io/cl/diagrams.html)

This makes the structure of lambda terms visually intuitive and easy to follow during evaluation.

## Usage

Run the GUI application:

```bash
uv run python main.py
```

Enter a lambda expression (e.g., `λx.x` or `λf.λx.f (f x)`) and press Enter or click "Evaluate". Use the playback controls to step through the evaluation process and watch the Tromp diagram update in real-time.

## Examples

- Identity: `λx.x`
- K combinator (true): `λx.λy.x`
- Church numeral 2: `λf.λx.f (f x)`
- Application: `(λx.x) y`
