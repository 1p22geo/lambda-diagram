from .expressions import Variable, Lambda, Application, Expression


class Evaluator:
    @staticmethod
    def free_vars(expression: Expression) -> set:
        if isinstance(expression, Variable):
            return {expression.name}
        elif isinstance(expression, Application):
            return Evaluator.free_vars(expression.func).union(
                Evaluator.free_vars(expression.arg)
            )
        elif isinstance(expression, Lambda):
            return Evaluator.free_vars(expression.body) - {expression.var}
        return set()  # Required for linter to shut up.

    @staticmethod
    def substitute(
        expression: Expression, var_to_replace: str, new_expr: Expression
    ) -> Expression:
        if isinstance(expression, Variable):
            return new_expr if expression.name == var_to_replace else expression
        elif isinstance(expression, Application):
            return Application(
                Evaluator.substitute(expression.func, var_to_replace, new_expr),
                Evaluator.substitute(expression.arg, var_to_replace, new_expr),
            )
        elif isinstance(expression, Lambda):
            if expression.var == var_to_replace:
                return expression

            if expression.var in Evaluator.free_vars(new_expr):
                new_var = f"{expression.var}'"
                new_body = Evaluator.substitute(
                    expression.body, expression.var, Variable(new_var)
                )
                return Lambda(
                    new_var, Evaluator.substitute(new_body, var_to_replace, new_expr)
                )

            return Lambda(
                expression.var,
                Evaluator.substitute(expression.body, var_to_replace, new_expr),
            )
        return expression  # Should not happen if types are correct

    @staticmethod
    def reduce_step(expression: Expression) -> Expression | None:
        if isinstance(expression, Application):
            if isinstance(expression.func, Lambda):
                return Evaluator.substitute(
                    expression.func.body, expression.func.var, expression.arg
                )
            else:
                reduced_func = Evaluator.reduce_step(expression.func)
                if reduced_func is not None:
                    return Application(reduced_func, expression.arg)

                reduced_arg = Evaluator.reduce_step(expression.arg)
                if reduced_arg is not None:
                    return Application(expression.func, reduced_arg)

        elif isinstance(expression, Lambda):
            reduced_body = Evaluator.reduce_step(expression.body)
            if reduced_body is not None:
                return Lambda(expression.var, reduced_body)

        return None

    def evaluate(self, expression: Expression):
        yield expression
        while True:
            next_step = self.reduce_step(expression)
            if next_step is None:
                break
            yield next_step
            expression = next_step
