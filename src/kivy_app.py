from kivy.uix.boxlayout import BoxLayout
from kivy.app import App
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.scatter import Scatter
from kivy.graphics import Color, Line
from kivy.core.window import Window
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.slider import Slider
from kivy.clock import Clock

from src.kivy_logic import KivyLogic
from src.interpreter import Interpreter
from src.tromp_diagram import TrompDiagram


class LambdaDiagramApp(App):
    def build(self):
        self.tromp_diagram = TrompDiagram(size_hint_y=1)
        self.layout = LambdaDiagramLayout(tromp_diagram=self.tromp_diagram)

        root_scatter = Scatter(do_rotation=False, do_scale=False)
        root_scatter.size_hint_y = 1 # Set size_hint_y directly on the Scatter widget
        root_scatter.add_widget(self.tromp_diagram)

        self.layout.add_widget(root_scatter)

        return self.layout

    def on_start(self):
        # Request focus for the text input after the app has started
        self.layout.expression_input.focus = True
        # Bind keyboard to always direct input to the text field
        Window.bind(on_key_down=self.layout.on_keyboard_down)


class LambdaDiagramLayout(BoxLayout):
    def __init__(self, tromp_diagram, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.padding = 10
        self.spacing = 10

        # Input section
        self.expression_input = TextInput(
            hint_text="Enter lambda expression",
            multiline=False,
            size_hint_y=None,
            height=40,
        )
        self.expression_input.bind(on_text_validate=self.evaluate_expression)
        self.add_widget(self.expression_input)

        # Control buttons
        control_box = BoxLayout(size_hint_y=None, height=40, spacing=5)

        self.evaluate_button = Button(text="Evaluate")
        self.evaluate_button.bind(on_press=self.evaluate_expression)
        control_box.add_widget(self.evaluate_button)

        self.play_pause_button = Button(text="Play", disabled=True)
        self.play_pause_button.bind(on_press=self.toggle_play_pause)
        control_box.add_widget(self.play_pause_button)

        self.restart_button = Button(text="Restart", disabled=True)
        self.restart_button.bind(on_press=self.restart_evaluation)
        control_box.add_widget(self.restart_button)

        self.step_forward_button = Button(text="Step >", disabled=True)
        self.step_forward_button.bind(on_press=self.step_forward)
        control_box.add_widget(self.step_forward_button)

        self.step_backward_button = Button(text="< Step", disabled=True)
        self.step_backward_button.bind(on_press=self.step_backward)
        control_box.add_widget(self.step_backward_button)

        # Zoom buttons
        self.zoom_in_btn = Button(text='+', size_hint_x=None, width=40)
        self.zoom_in_btn.bind(on_press=lambda x: self.diagram.zoom_in())
        control_box.add_widget(self.zoom_in_btn)

        self.zoom_out_btn = Button(text='-', size_hint_x=None, width=40)
        self.zoom_out_btn.bind(on_press=lambda x: self.diagram.zoom_out())
        control_box.add_widget(self.zoom_out_btn)

        self.add_widget(control_box)

        # Speed control
        speed_box = BoxLayout(size_hint_y=None, height=40, spacing=5)
        speed_box.add_widget(Label(text="Speed:", size_hint_x=0.2))
        self.speed_slider = Slider(min=0.1, max=3, value=1, step=0.1)
        speed_box.add_widget(self.speed_slider)
        self.add_widget(speed_box)

        # Step info
        self.step_info_label = Label(text="Step: 0 / 0", size_hint_y=None, height=30)
        self.add_widget(self.step_info_label)

        # Current expression text
        self.expression_label = Label(text="", size_hint_y=None, height=40)
        self.add_widget(self.expression_label)

        self.diagram = tromp_diagram # Assign the passed tromp_diagram
        # The tromp_diagram is added to the layout via the Scatter in LambdaDiagramApp.build

        self.logic = KivyLogic(interpreter=Interpreter())

        # Evaluation state
        self.steps = []
        self.current_step = 0
        self.is_playing = False
        self.play_event = None

    def on_keyboard_down(self, instance, keyboard, keycode, text, modifiers):
        # Always keep focus on the text input
        self.expression_input.focus = True
        # Let the TextInput handle the key event
        return False

    def evaluate_expression(self, instance):
        expression_text = self.expression_input.text
        try:
            # Collect all evaluation steps
            self.steps = list(self.logic.interpreter.interpret(expression_text))
            self.current_step = 0
            self.update_display()

            # Enable controls
            self.play_pause_button.disabled = False
            self.restart_button.disabled = False
            self.step_forward_button.disabled = False
            self.step_backward_button.disabled = False

        except Exception as e:
            self.expression_label.text = f"Error: {str(e)}"
            self.steps = []

    def update_display(self):
        if self.steps and 0 <= self.current_step < len(self.steps):
            step = self.steps[self.current_step]
            self.step_info_label.text = (
                f"Step: {self.current_step + 1} / {len(self.steps)}"
            )
            self.expression_label.text = str(step)
            self.diagram.set_expression(step)
        else:
            self.step_info_label.text = "Step: 0 / 0"
            self.expression_label.text = ""

    def toggle_play_pause(self, instance):
        if self.is_playing:
            self.pause_evaluation()
        else:
            self.play_evaluation()

    def play_evaluation(self):
        if not self.steps:
            return
        self.is_playing = True
        self.play_pause_button.text = "Pause"
        interval = 1.0 / self.speed_slider.value
        self.play_event = Clock.schedule_interval(self._auto_step, interval)

    def pause_evaluation(self):
        self.is_playing = False
        self.play_pause_button.text = "Play"
        if self.play_event:
            self.play_event.cancel()
            self.play_event = None

    def _auto_step(self, dt):
        if self.current_step < len(self.steps) - 1:
            self.current_step += 1
            self.update_display()
        else:
            self.pause_evaluation()

    def restart_evaluation(self, instance):
        self.pause_evaluation()
        self.current_step = 0
        self.update_display()

    def step_forward(self, instance):
        if self.current_step < len(self.steps) - 1:
            self.pause_evaluation()
            self.current_step += 1
            self.update_display()

    def step_backward(self, instance):
        if self.current_step > 0:
            self.pause_evaluation()
            self.current_step -= 1
            self.update_display()
