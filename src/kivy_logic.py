from src.interpreter import Interpreter

class KivyLogic:
    def __init__(self, interpreter: Interpreter = None):
        self.interpreter = interpreter if interpreter else Interpreter()

    def evaluate_lambda_expression(self, expression_str: str) -> str:
        try:
            steps = []
            for step in self.interpreter.interpret(expression_str):
                steps.append(str(step))
            return "\n".join(steps)
        except Exception as e:
            return f"Error: {e}"