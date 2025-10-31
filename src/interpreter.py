from .parser import parse_code
from .evaluator import Evaluator
from .templates import TemplateManager


class Interpreter:
    def __init__(self):
        self.template_manager = TemplateManager(parse_code)
        self.evaluator = Evaluator()

    def interpret(self, code: str):
        code_with_templates = self.template_manager.substitute_templates(code)
        expr = parse_code(code_with_templates)

        last_step = None
        for step in self.evaluator.evaluate(expr):
            yield step
            last_step = step

        if last_step:  # Ensure last_step is not None
            reverse_templates = self.template_manager.get_reverse_templates()
            if last_step.__str__() in reverse_templates:
                yield f"(This is equivalent to: {reverse_templates[last_step.__str__()]})"
