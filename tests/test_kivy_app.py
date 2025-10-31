import pytest
from unittest.mock import patch
from src.kivy_logic import KivyLogic
from src.expressions import Variable, Lambda


@pytest.fixture
def mock_interpreter():
    with patch("src.interpreter.Interpreter") as MockInterpreter:
        yield MockInterpreter.return_value


def test_evaluate_lambda_expression_success(mock_interpreter):
    mock_interpreter.interpret.return_value = iter(
        [Variable("x"), Lambda("y", Variable("y"))]
    )

    logic = KivyLogic(interpreter=mock_interpreter)
    result = logic.evaluate_lambda_expression("λx.x")

    assert "x" in result
    assert "(λy. y)" in result

    lines = result.split("\n")
    assert lines[0] == "x"
    assert lines[1] == "(λy. y)"

    mock_interpreter.interpret.assert_called_once_with("λx.x")


def test_evaluate_lambda_expression_error(mock_interpreter):
    mock_interpreter.interpret.side_effect = Exception("Parsing error")

    logic = KivyLogic(interpreter=mock_interpreter)
    result = logic.evaluate_lambda_expression("invalid_expression")

    assert "Error: Parsing error" in result
    mock_interpreter.interpret.assert_called_once_with("invalid_expression")
