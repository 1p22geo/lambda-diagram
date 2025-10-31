from src.interpreter import Interpreter
from src.expressions import Variable, Lambda, Application


def test_interpreter_simple_evaluation():
    interpreter = Interpreter()
    code = "(λx.x) y"
    steps = list(interpreter.interpret(code))

    expected_steps = [
        Application(Lambda("x", Variable("x")), Variable("y")),
        Variable("y"),
    ]

    assert len(steps) == len(expected_steps)
    for i in range(len(expected_steps)):
        assert steps[i] == expected_steps[i]


def test_interpreter_template_substitution_and_evaluation():
    interpreter = Interpreter()
    code = "SUCC 2"
    steps = list(interpreter.interpret(code))

    # Expected steps for SUCC 2 -> 3
    # (λn.λf.λx.f (n f x)) (λf.λx.f (f x))
    # λf.λx.f (((λf.λx.f (f x)) f) x)
    # λf.λx.f ((f (f f)) x)
    # λf.λx.f (f (f x))
    # (This is equivalent to: 3)

    assert len(steps) == 5  # 4 evaluation steps + 1 template hint
    assert str(steps[0]) == "((λn. (λf. (λx. (f ((n f) x))))) (λf. (λx. (f (f x)))))"
    assert str(steps[1]) == "(λf. (λx. (f (((λf. (λx. (f (f x)))) f) x))))"
    assert str(steps[2]) == "(λf. (λx. (f ((λx. (f (f x))) x))))"
    assert str(steps[3]) == "(λf. (λx. (f (f (f x)))))"
    assert steps[4] == "(This is equivalent to: 3)"


def test_interpreter_no_template_match():
    interpreter = Interpreter()
    code = "(λx.x) (λy.y)"
    steps = list(interpreter.interpret(code))

    expected_steps = [
        Application(Lambda("x", Variable("x")), Lambda("y", Variable("y"))),
        Lambda("y", Variable("y")),
    ]

    assert len(steps) == len(expected_steps)
    for i in range(len(expected_steps)):
        assert steps[i] == expected_steps[i]
