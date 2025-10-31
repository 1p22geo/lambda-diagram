from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout
from kivy.graphics import Color, Line, Ellipse, Rectangle
from kivy.core.window import Window
from src.expressions import Expression, Variable, Lambda, Application


class TrompDiagramContent(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.expression = None
        self.zoom_level = 1.0

        # Visual parameters
        self.row_height = 40
        self.col_width = 30
        self.line_width = 2.5
        self.margin = 60

    def set_expression(self, expression: Expression):
        self.expression = expression
        self.redraw()

    def redraw(self):
        self.canvas.clear()
        if not self.expression:
            return

        # First pass: collect all variables in order (bottom row)
        var_list = []
        self._collect_variables(self.expression, var_list)

        # Count lambda depth
        max_depth = self._count_lambda_depth(self.expression)

        # Calculate dimensions with zoom
        width = (len(var_list) * self.col_width + 2 * self.margin) * self.zoom_level
        height = ((max_depth + 3) * self.row_height + 2 * self.margin) * self.zoom_level

        # Set widget size to content size
        self.size = (width, height)

        # Position diagram (lambdas at TOP, variables at BOTTOM)
        x_offset = self.margin * self.zoom_level
        y_offset = height - self.margin * self.zoom_level  # Start from top

        with self.canvas:
            # Build variable position map
            var_positions = {
                i: x_offset + i * self.col_width * self.zoom_level
                for i in range(len(var_list))
            }

            # Build the structure
            structure = {"lambdas": [], "applications": [], "stem": None}
            _, _, root_bottom_y = self._build_structure(
                self.expression,
                0,
                var_list,
                var_positions,
                x_offset,
                y_offset,
                {},
                0,
                structure,
            )

            if len(var_list) > 0:
                stem_x = var_positions[0]
                stem_top_y = root_bottom_y
                deepest_lambda_y = (
                    y_offset - (max_depth - 1) * self.row_height * self.zoom_level
                )
                stem_bottom_y = (
                    min(deepest_lambda_y, stem_top_y)
                    - self.row_height * 0.5 * self.zoom_level
                )
                structure["stem"] = {
                    "x": stem_x,
                    "top_y": stem_top_y,
                    "bottom_y": stem_bottom_y,
                }

            # Draw everything with consistent style
            Color(0.85, 0.9, 1.0)
            self._render_structure(structure)

    def _collect_variables(self, expr: Expression, var_list: list):
        if isinstance(expr, Variable):
            var_list.append(expr)
        elif isinstance(expr, Lambda):
            self._collect_variables(expr.body, var_list)
        elif isinstance(expr, Application):
            self._collect_variables(expr.func, var_list)
            self._collect_variables(expr.arg, var_list)

    def _count_lambda_depth(self, expr: Expression, depth: int = 0) -> int:
        if isinstance(expr, Variable):
            return depth
        elif isinstance(expr, Lambda):
            return self._count_lambda_depth(expr.body, depth + 1)
        elif isinstance(expr, Application):
            return max(
                self._count_lambda_depth(expr.func, depth),
                self._count_lambda_depth(expr.arg, depth),
            )
        return depth

    def _build_structure(
        self,
        expr: Expression,
        depth: int,
        var_list: list,
        var_positions: dict,
        x_offset: float,
        y_offset: float,
        bindings: dict,
        var_index: int,
        structure: dict,
    ):
        if isinstance(expr, Variable):
            var_name = expr.name
            var_x = var_positions[var_index]

            if var_name in bindings:
                bind_depth = bindings[var_name]
                lambda_y = y_offset - bind_depth * self.row_height * self.zoom_level
                return (var_index + 1, 0, lambda_y)
            else:
                # Free variable - use a position above the top
                free_y = y_offset + self.row_height * 0.5 * self.zoom_level
                return (var_index + 1, 0, free_y)

            return (var_index + 1, 0, y_offset)

        elif isinstance(expr, Lambda):
            var_name = expr.var
            lambda_y = y_offset - depth * self.row_height * self.zoom_level

            new_bindings = bindings.copy()
            new_bindings[var_name] = depth

            start_idx = var_index
            end_idx, body_app_depth, body_bottom_y = self._build_structure(
                expr.body,
                depth + 1,
                var_list,
                var_positions,
                x_offset,
                y_offset,
                new_bindings,
                var_index,
                structure,
            )

            if end_idx > start_idx:
                start_x = (
                    var_positions[start_idx] - self.col_width * 0.3 * self.zoom_level
                )
                end_x = (
                    var_positions[end_idx - 1] + self.col_width * 0.3 * self.zoom_level
                )
                structure["lambdas"].append(
                    {"y": lambda_y, "start_x": start_x, "end_x": end_x}
                )

            return (end_idx, body_app_depth, body_bottom_y)

        elif isinstance(expr, Application):
            func_start_idx = var_index
            func_end_idx, func_app_depth, func_bottom_y = self._build_structure(
                expr.func,
                depth,
                var_list,
                var_positions,
                x_offset,
                y_offset,
                bindings,
                var_index,
                structure,
            )

            arg_start_idx = func_end_idx
            arg_end_idx, arg_app_depth, arg_bottom_y = self._build_structure(
                expr.arg,
                depth,
                var_list,
                var_positions,
                x_offset,
                y_offset,
                bindings,
                func_end_idx,
                structure,
            )

            this_app_depth = 1 + max(func_app_depth, arg_app_depth)
            max_lambda_depth = self._count_lambda_depth(self.expression)
            app_y = (
                y_offset
                - (max_lambda_depth + this_app_depth)
                * self.row_height
                * self.zoom_level
            )

            if func_end_idx > func_start_idx and arg_end_idx > arg_start_idx:
                left_x = var_positions[func_start_idx]
                right_x = var_positions[arg_start_idx]
                structure["applications"].append(
                    {
                        "y": app_y,
                        "left_x": left_x,
                        "right_x": right_x,
                        "func_bottom_y": func_bottom_y,
                        "arg_bottom_y": arg_bottom_y,
                    }
                )

            return (arg_end_idx, this_app_depth, app_y)

        return (var_index, 0, y_offset)

    def _render_structure(self, structure: dict):
        for lam in structure["lambdas"]:
            Line(
                points=[lam["start_x"], lam["y"], lam["end_x"], lam["y"]],
                width=self.line_width * 1.3 * self.zoom_level,
            )

        # Draw applications with same style
        for app in structure["applications"]:
            # Horizontal application line
            Line(
                points=[app["left_x"], app["y"], app["right_x"], app["y"]],
                width=self.line_width * 1.3 * self.zoom_level,
            )
            # Vertical line connecting to function
            Line(
                points=[app["left_x"], app["y"], app["left_x"], app["func_bottom_y"]],
                width=self.line_width * 1.3 * self.zoom_level,
            )
            # Vertical line connecting to argument
            Line(
                points=[app["right_x"], app["y"], app["right_x"], app["arg_bottom_y"]],
                width=self.line_width * 1.3 * self.zoom_level,
            )

        # Draw stem line (root expression stem)
        if structure["stem"]:
            stem = structure["stem"]
            Line(
                points=[stem["x"], stem["top_y"], stem["x"], stem["bottom_y"]],
                width=self.line_width * 1.3 * self.zoom_level,
            )


class TrompDiagram(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.expression = None
        self.zoom_level = 1.0

        # Directly add content, Scatter will handle panning
        self.content = TrompDiagramContent()
        self.add_widget(self.content)

        # Background
        with self.canvas.before:
            Color(0.08, 0.08, 0.12, 0)
            self.bg_rect = Rectangle(pos=self.pos, size=self.size)

        self.bind(pos=self._update_bg, size=self._update_bg)

        # Bind keyboard shortcuts
        Window.bind(on_key_down=self._on_keyboard_down)

    def _update_bg(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size

    def set_expression(self, expression: Expression):
        self.expression = expression
        self.content.set_expression(expression)

    def zoom_in(self):
        self.zoom_level = min(3.0, self.zoom_level * 1.2)
        self._apply_zoom()

    def zoom_out(self):
        self.zoom_level = max(0.3, self.zoom_level / 1.2)
        self._apply_zoom()

    def reset_zoom(self):
        self.zoom_level = 1.0
        self._apply_zoom()

    def _apply_zoom(self):
        self.content.zoom_level = self.zoom_level
        if self.content.expression:
            self.content.redraw()

    def _on_keyboard_down(self, window, key, scancode, codepoint, modifiers):
        if "ctrl" in modifiers:
            if codepoint == "+" or codepoint == "=":  # = is unshifted +
                self.zoom_in()
                return True
            elif codepoint == "-":
                self.zoom_out()
                return True
        return False
