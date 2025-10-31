import re


class Lambda:
    def __init__(self, var, body):
        self.var = var
        self.body = body

    def __str__(self):
        return f"(λ{self.var}. {self.body})"


class Application:
    def __init__(self, func, arg):
        self.func = func
        self.arg = arg

    def __str__(self):
        return f"({self.func} {self.arg})"


class Variable:
    def __init__(self, name):
        self.name = name

    def __str__(self):
        return self.name


def free_vars(expression):
    if expression is None:
        return set()
    if isinstance(expression, Variable):
        return {expression.name}
    elif isinstance(expression, Application):
        return free_vars(expression.func).union(free_vars(expression.arg))
    elif isinstance(expression, Lambda):
        return free_vars(expression.body) - {expression.var}
    raise ValueError("Not an expression")  # Required for linter to shut up.


def substitute(expression, var_to_replace, new_expr):
    if isinstance(expression, Variable):
        return new_expr if expression.name == var_to_replace else expression
    elif isinstance(expression, Application):
        return Application(
            substitute(expression.func, var_to_replace, new_expr),
            substitute(expression.arg, var_to_replace, new_expr),
        )
    elif isinstance(expression, Lambda):
        if expression.var == var_to_replace:
            return expression

        if expression.var in free_vars(new_expr):
            new_var = f"{expression.var}'"
            new_body = substitute(
                expression.body, expression.var, Variable(new_var))
            return Lambda(new_var, substitute(new_body, var_to_replace, new_expr))

        return Lambda(
            expression.var, substitute(
                expression.body, var_to_replace, new_expr)
        )


def reduce_step(expression):
    if isinstance(expression, Application):
        if isinstance(expression.func, Lambda):
            # Beta-reduction
            return substitute(expression.func.body, expression.func.var, expression.arg)
        else:
            # Try to reduce the function part
            reduced_func = reduce_step(expression.func)
            if reduced_func is not None:
                return Application(reduced_func, expression.arg)

            # Try to reduce the argument part
            reduced_arg = reduce_step(expression.arg)
            if reduced_arg is not None:
                return Application(expression.func, reduced_arg)

    elif isinstance(expression, Lambda):
        # Reduce the body of the lambda
        reduced_body = reduce_step(expression.body)
        if reduced_body is not None:
            return Lambda(expression.var, reduced_body)

    return None


def evaluate(expression):
    yield expression
    while True:
        next_step = reduce_step(expression)
        if next_step is None:
            break
        yield next_step
        expression = next_step


TEMPLATES = {
    "0": "(λf.λx.x)",
    "1": "(λf.λx.f x)",
    "2": "(λf.λx.f (f x))",
    "3": "(λf.λx.f (f (f x)))",
    "4": "(λf.λx.f (f (f (f x))))",
    "5": "(λf.λx.f (f (f (f (f x)))))",
    "6": "(λf.λx.f (f (f (f (f (f x))))))",
    "SUCC": "(λn.λf.λx.f (n f x))",
    "ADD": "(λm.λn.λf.λx.m f (n f x))",
    "MULT": "(λm.λn.λf.m (n f))",
    "TRUE": "(λt.λf.t)",
    "FALSE": "(λt.λf.f)",
    "AND": "(λp.λq.p q p)",
    "OR": "(λp.λq.p p q)",
    "NOT": "(λp.λa.λb.p b a)",
    "IF": "(λp.λa.λb.p a b)",
}


def substitute_templates(code):
    for name, expr_str in TEMPLATES.items():
        # Use regex to replace whole words only
        code = re.sub(r"\b" + re.escape(name) + r"\b", expr_str, code)
    return code


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current_token(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def advance(self):
        self.pos += 1

    def parse(self):
        return self.parse_expression()

    def parse_expression(self):
        expr = self.parse_atom()
        while self.current_token() not in [None, ")"]:
            expr = Application(expr, self.parse_atom())
        return expr

    def parse_atom(self):
        token = self.current_token()
        if token == "(":
            self.advance()
            expr = self.parse_expression()
            if self.current_token() == ")":
                self.advance()
                return expr
            else:
                raise Exception("Mismatched parentheses")
        elif token in ["λ", "\\"]:
            self.advance()
            var = self.current_token()
            self.advance()
            if self.current_token() != ".":
                raise Exception("Expected '.' after lambda variable")
            self.advance()
            body = self.parse_expression()
            return Lambda(var, body)
        else:
            self.advance()
            return Variable(token)


def parse(code):
    import re

    tokens = re.findall(r"[\\λ.]|[()]|[^\\λ.()\s]+", code)
    parser = Parser(tokens)
    return parser.parse()


def main():
    import sys

    # Create a reverse mapping for output detection
    REVERSE_TEMPLATES = {
        parse(expr_str).__str__(): name for name, expr_str in TEMPLATES.items()
    }

    print("Lambda Calculus Interpreter")
    for line in sys.stdin:
        try:
            code = line.strip()
            if not code:
                continue

            # Substitute templates in the input code
            code_with_templates = substitute_templates(code)

            expr = parse(code_with_templates)

            last_step = None
            for step in evaluate(expr):
                print(step)
                last_step = step

            # Check if the final step matches a template
            if last_step and last_step.__str__() in REVERSE_TEMPLATES:
                print(
                    f"(This is equivalent to: {
                        REVERSE_TEMPLATES[last_step.__str__()]})"
                )

        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
