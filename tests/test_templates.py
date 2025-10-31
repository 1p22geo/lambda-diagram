import pytest
from src.templates import TemplateManager
from src.expressions import Variable, Lambda, Application


def mock_parse_code(code_str):
    if code_str == "(λf.λx.x)":
        return Lambda("f", Lambda("x", Variable("x")))
    elif code_str == "(λf.λx.f x)":
        return Lambda("f", Lambda("x", Application(Variable("f"), Variable("x"))))
    elif code_str == "(λf.λx.f (f x))":
        return Lambda(
            "f",
            Lambda(
                "x",
                Application(Variable("f"), Application(Variable("f"), Variable("x"))),
            ),
        )
    return Variable(
        code_str.replace("(", "")
        .replace(")", "")
        .replace("λ", "")
        .replace(".", "")
        .replace(" ", "")
    )


@pytest.fixture
def template_manager():
    return TemplateManager(mock_parse_code)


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
    reverse_templates = template_manager.get_reverse_templates()
    assert str(Lambda("f", Lambda("x", Variable("x")))) in reverse_templates
    assert reverse_templates[str(Lambda("f", Lambda("x", Variable("x"))))] == "0"
