from abc import ABC


class Expression(ABC):
    pass


class Variable(Expression):
    def __init__(self, name):
        self.name = name

    def __str__(self):
        return self.name

    def __eq__(self, other):
        return isinstance(other, Variable) and self.name == other.name

    def __hash__(self):
        return hash(self.name)


class Lambda(Expression):
    def __init__(self, var, body):
        self.var = var
        self.body = body

    def __str__(self):
        return f"(λ{self.var}. {self.body})"

    def __eq__(self, other):
        return (
            isinstance(other, Lambda)
            and self.var == other.var
            and self.body == other.body
        )

    def __hash__(self):
        return hash((self.var, self.body))


class Application(Expression):
    def __init__(self, func, arg):
        self.func = func
        self.arg = arg

    def __str__(self):
        return f"({self.func} {self.arg})"

    def __eq__(self, other):
        return (
            isinstance(other, Application)
            and self.func == other.func
            and self.arg == other.arg
        )

    def __hash__(self):
        return hash((self.func, self.arg))


def alpha_equivalent(
    expr1: Expression, expr2: Expression, bindings1: dict = None, bindings2: dict = None
) -> bool:
    if bindings1 is None:
        bindings1 = {}
    if bindings2 is None:
        bindings2 = {}

    if isinstance(expr1, Variable) and isinstance(expr2, Variable):
        var1 = bindings1.get(expr1.name, expr1.name)
        var2 = bindings2.get(expr2.name, expr2.name)
        return var1 == var2

    if isinstance(expr1, Lambda) and isinstance(expr2, Lambda):
        new_bindings1 = bindings1.copy()
        new_bindings2 = bindings2.copy()
        canonical = f"__var_{len(bindings1)}"
        new_bindings1[expr1.var] = canonical
        new_bindings2[expr2.var] = canonical
        return alpha_equivalent(expr1.body, expr2.body, new_bindings1, new_bindings2)

    if isinstance(expr1, Application) and isinstance(expr2, Application):
        return alpha_equivalent(
            expr1.func, expr2.func, bindings1, bindings2
        ) and alpha_equivalent(expr1.arg, expr2.arg, bindings1, bindings2)

    return False
