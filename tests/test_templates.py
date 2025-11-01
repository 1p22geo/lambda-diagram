import pytest
from src.templates import TemplateManager
from src.expressions import Variable, Lambda, Application
from src.parser import parse_code


@pytest.fixture
def template_manager():
    return TemplateManager(parse_code)


def test_load_templates(template_manager):
    # check if templates are loaded
    assert "0" in template_manager.templates
    assert template_manager.templates["0"] == "(λf.λx.x)"


def test_substitute_templates(template_manager):
    code = "SUCC 0"
    substituted_code = template_manager.substitute_templates(code)
    assert substituted_code == "(λn.λf.λx.f (n f x)) (λf.λx.x)"

    code_with_multiple = "ADD 1 2"
    substituted_code = template_manager.substitute_templates(code_with_multiple)
    expected = "(λm.λn.λf.λx.m f (n f x)) (λf.λx.f x) (λf.λx.f (f x))"
    assert substituted_code == expected


def test_get_reverse_templates(template_manager):
    # Test with exact variable names
    expr_exact = Lambda("f", Lambda("x", Variable("x")))
    assert template_manager.find_template_name(expr_exact) == "0"
    
    # Test with different variable names (alpha-equivalence)
    expr_different = Lambda("a", Lambda("b", Variable("b")))
    assert template_manager.find_template_name(expr_different) == "0"
    
    # Test TRUE with different variable names
    expr_true_exact = Lambda("t", Lambda("f", Variable("t")))
    assert template_manager.find_template_name(expr_true_exact) == "TRUE"
    
    expr_true_different = Lambda("x", Lambda("y", Variable("x")))
    assert template_manager.find_template_name(expr_true_different) == "TRUE"
