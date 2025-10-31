from src.expressions import Variable, Lambda, Application
from src.evaluator import Evaluator

def test_free_vars_variable():
    assert Evaluator.free_vars(Variable("x")) == {"x"}

def test_free_vars_lambda():
    assert Evaluator.free_vars(Lambda("x", Variable("x"))) == set()
    assert Evaluator.free_vars(Lambda("x", Variable("y"))) == {"y"}

def test_free_vars_application():
    assert Evaluator.free_vars(Application(Variable("x"), Variable("y"))) == {"x", "y"}
    assert Evaluator.free_vars(Application(Lambda("x", Variable("x")), Variable("y"))) == {"y"}

def test_substitute_variable():
    expr = Variable("x")
    new_expr = Variable("y")
    assert Evaluator.substitute(expr, "x", new_expr) == new_expr
    assert Evaluator.substitute(expr, "z", new_expr) == expr

def test_substitute_lambda():
    # (λx.x) y -> y
    expr = Lambda("x", Variable("x"))
    assert Evaluator.substitute(expr.body, expr.var, Variable("y")) == Variable("y")

    # (λx.y) z -> (λx.y) z (no substitution as x is bound)
    expr = Lambda("x", Variable("y"))
    assert Evaluator.substitute(expr, "y", Variable("z")) == Lambda("x", Variable("z"))

    # (λx.x) x -> (λx.x) x (no substitution as x is bound)
    expr = Lambda("x", Variable("x"))
    assert Evaluator.substitute(expr, "x", Variable("y")) == expr

    # Variable capture avoidance: (λy.x) y -> (λy'.y)
    expr = Lambda("y", Variable("x"))
    new_expr = Variable("y")
    substituted = Evaluator.substitute(expr, "x", new_expr)
    assert substituted == Lambda("y'", Variable("y"))

def test_reduce_step_beta_reduction():
    # (λx.x) y -> y
    expr = Application(Lambda("x", Variable("x")), Variable("y"))
    assert Evaluator.reduce_step(expr) == Variable("y")

def test_reduce_step_application_func():
    # ((λx.x) y) z -> y z
    expr = Application(Application(Lambda("x", Variable("x")), Variable("y")), Variable("z"))
    reduced = Evaluator.reduce_step(expr)
    assert reduced == Application(Variable("y"), Variable("z"))

def test_reduce_step_application_arg():
    # x ((λy.y) z) -> x z
    expr = Application(Variable("x"), Application(Lambda("y", Variable("y")), Variable("z")))
    reduced = Evaluator.reduce_step(expr)
    assert reduced == Application(Variable("x"), Variable("z"))

def test_reduce_step_lambda_body():
    # λx.((λy.y) z) -> λx.z
    expr = Lambda("x", Application(Lambda("y", Variable("y")), Variable("z")))
    reduced = Evaluator.reduce_step(expr)
    assert reduced == Lambda("x", Variable("z"))

def test_evaluate():
    # (λx.x) y -> y
    expr = Application(Lambda("x", Variable("x")), Variable("y"))
    steps = list(Evaluator().evaluate(expr))
    assert len(steps) == 2
    assert steps[0] == expr
    assert steps[1] == Variable("y")

    # (λx.λy.x) a b -> (λy.a) b -> a
    expr = Application(Application(Lambda("x", Lambda("y", Variable("x"))), Variable("a")), Variable("b"))
    steps = list(Evaluator().evaluate(expr))
    assert len(steps) == 3
    assert steps[0] == Application(Application(Lambda("x", Lambda("y", Variable("x"))), Variable("a")), Variable("b"))
    assert steps[1] == Application(Lambda("y", Variable("a")), Variable("b"))
    assert steps[2] == Variable("a")
