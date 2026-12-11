# language: Python, file: main.py
import threading, time
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.properties import StringProperty
from kivy.clock import Clock
from kivy.metrics import dp

from core.llm import Llm
from core.audio import speak, listen
from data import db


class RootWidget(BoxLayout):
    status = StringProperty('اضغط للتحدث')
    busy = False

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.llm = Llm()
        self.session = int(time.time())
        db.init()

    def add_message(self, role: str, text: str):
        mine = role == 'user'
        lbl = Label(
            text=text,
            color=(0.1, 0.1, 0.15, 1),
            font_size='14sp',
            size_hint_y=None,
            text_size=(dp(320), None),
            halign='right' if mine else 'left',
            padding=(dp(12), dp(10)),
        )
        lbl.bind(texture_size=lambda inst, val: setattr(inst, 'height', val[1] + dp(10)))
        wrapper = BoxLayout(size_hint_y=None, height=lbl.height, padding=(dp(6), dp(3)))
        if mine:
            wrapper.add_widget(Label())
            wrapper.add_widget(lbl)
        else:
            wrapper.add_widget(lbl)
            wrapper.add_widget(Label())
        self.ids.messages_box.add_widget(wrapper)
        self.ids.scroll.scroll_y = 0
        db.save(self.session, role, text)

    def on_talk_press(self):
        if self.busy:
            return
        self.busy = True
        threading.Thread(target=self._talk_worker, daemon=True).start()

    def _talk_worker(self):
        Clock.schedule_once(lambda dt: setattr(self, 'status', 'يسمع…'))
        q = listen()
        if not q:
            Clock.schedule_once(lambda dt: setattr(self, 'status', 'لم أسمع شيئاً'))
            self.busy = False
            return
        Clock.schedule_once(lambda dt: self.add_message('user', q))
        Clock.schedule_once(lambda dt: setattr(self, 'status', 'يفكر…'))
        try:
            ans = self.llm.ask(q)
        except Exception as e:
            Clock.schedule_once(lambda dt: setattr(self, 'status', f'خطأ: {e}'))
            self.busy = False
            return
        Clock.schedule_once(lambda dt: self.add_message('ai', ans))
        Clock.schedule_once(lambda dt: setattr(self, 'status', 'يتحدث…'))
        speak(ans)
        Clock.schedule_once(lambda dt: setattr(self, 'status', 'اضغط للتحدث'))
        self.busy = False

    def on_new_session(self):
        self.llm.reset()
        self.session = int(time.time())
        self.ids.messages_box.clear_widgets()
        self.status = 'جلسة جديدة'


class StudyVoiceApp(App):
    def build(self):
        return RootWidget()


if __name__ == '__main__':
    StudyVoiceApp().run()
