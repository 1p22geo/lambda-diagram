import re
import json
import os
from .expressions import alpha_equivalent


class TemplateManager:
    def __init__(self, parser_func):
        self.parser_func = parser_func
        self.templates = self._load_templates()
        self.reverse_templates = None

    def _load_templates(self) -> dict:
        script_dir = os.path.dirname(__file__)
        templates_path = os.path.join(script_dir, "data", "templates.json")
        try:
            with open(templates_path, "r") as f:
                return json.load(f)
        except FileNotFoundError:
            print(
                f"Warning: templates.json not found at {templates_path}. No templates loaded."
            )
            return {}
        except json.JSONDecodeError:
            print(
                f"Warning: Error decoding templates.json at {templates_path}. No templates loaded."
            )
            return {}

    def substitute_templates(self, code: str) -> str:
        for name, expr_str in self.templates.items():
            code = re.sub(r"\b" + re.escape(name) + r"\b", expr_str, code)
        return code

    def get_reverse_templates(self) -> dict:
        if self.reverse_templates is None:
            self.reverse_templates = {
                name: self.parser_func(expr_str)
                for name, expr_str in self.templates.items()
            }
        return self.reverse_templates

    def find_template_name(self, expr) -> str:
        reverse_templates = self.get_reverse_templates()
        for name, template_expr in reverse_templates.items():
            if alpha_equivalent(expr, template_expr):
                return name
        return None

