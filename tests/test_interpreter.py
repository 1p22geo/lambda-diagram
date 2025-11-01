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


def test_interpreter_alpha_equivalence_matching():
    """Test that templates are matched using alpha-equivalence, not string matching."""
    interpreter = Interpreter()
    
    # Test TRUE with different variable names
    test_cases = [
        ("(λx.λy.x)", "TRUE"),
        ("(λt.λf.t)", "TRUE"),
        ("(λa.λb.b)", "0"),  # FALSE/0
        ("(λf.λx.f x)", "1"),
        ("(λa.λb.a b)", "1"),
        ("(λg.λz.g (g z))", "2"),
    ]
    
    for code, expected_template in test_cases:
        steps = list(interpreter.interpret(code))
        last_step = str(steps[-1])
        assert last_step.startswith("(This is equivalent to:"), \
            f"Expected template match for {code}, got: {last_step}"
        assert expected_template in last_step, \
            f"Expected {expected_template} in {last_step}"
