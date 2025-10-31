from kivy.app import App
from kivy.uix.textinput import TextInput
from kivy.uix.boxlayout import BoxLayout

class TestInputApp(App):
    def build(self):
        layout = BoxLayout(orientation='vertical')
        self.text_input = TextInput(hint_text='Type here')
        layout.add_widget(self.text_input)
        return layout

if __name__ == '__main__':
    TestInputApp().run()
