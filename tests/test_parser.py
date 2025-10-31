import pytest
from src.parser import parse_code
from src.expressions import Variable, Lambda, Application

def test_parse_variable():
    assert parse_code("x") == Variable("x")

def test_parse_lambda():
    assert parse_code("λx.x") == Lambda("x", Variable("x"))
    assert parse_code("\\x.x") == Lambda("x", Variable("x"))

def test_parse_application():
    assert parse_code("x y") == Application(Variable("x"), Variable("y"))
    assert parse_code("(x y)") == Application(Variable("x"), Variable("y"))

def test_parse_complex_expression():
    # (λx.x) y
    expected = Application(Lambda("x", Variable("x")), Variable("y"))
    assert parse_code("(λx.x) y") == expected

    # λf.λx.f (f x)
    expected = Lambda("f", Lambda("x", Application(Variable("f"), Application(Variable("f"), Variable("x")))))
    assert parse_code("λf.λx.f (f x)") == expected

    # (λn.λf.λx.f (n f x)) (λf.λx.f (f x))
    expected_inner_lambda = Lambda("f", Lambda("x", Application(Variable("f"), Application(Variable("f"), Variable("x")))))
    expected_outer_lambda = Lambda("n", Lambda("f", Lambda("x", Application(Variable("f"), Application(Application(Variable("n"), Variable("f")), Variable("x"))))))
    expected = Application(expected_outer_lambda, expected_inner_lambda)
    assert parse_code("(λn.λf.λx.f (n f x)) (λf.λx.f (f x))") == expected

def test_parse_mismatched_parentheses():
    with pytest.raises(Exception, match="Mismatched parentheses"):
        parse_code("(x y")

def test_parse_missing_dot_in_lambda():
    with pytest.raises(Exception, match="Expected '.' after lambda variable"):
        parse_code("λx x")
