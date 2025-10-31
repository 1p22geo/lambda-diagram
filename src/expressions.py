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
