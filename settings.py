from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.switch import Switch
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.app import App

import database as db
from translations import t
from notification_manager import NotificationManagerPython
from voice_manager import VoiceManager

# --- Theme Colors ---
NAVY_BG = (0.08, 0.15, 0.25, 1)
CARD_BG = (0.95, 0.96, 0.98, 1)
TEXT_DARK = (0.15, 0.2, 0.25, 1)
TEXT_LIGHT = (0.9, 0.95, 1, 1)
INPUT_BG = (0.88, 0.9, 0.93, 1)
BTN_BLUE = (0.15, 0.45, 0.75, 1)
BTN_GREEN = (0.2, 0.6, 0.5, 1)

LANG_LABELS = {"en": "English", "hi": "हिन्दी", "te": "తెలుగు"}

class RoundedCard(BoxLayout):
    def __init__(self, fixed_height=None, **kwargs):
        super().__init__(orientation="vertical", padding=dp(16), spacing=dp(12), **kwargs)
        if fixed_height:
            self.size_hint_y = None
            self.height = fixed_height
        else:
            self.size_hint_y = None
            self.bind(minimum_height=self.setter("height"))
            
        with self.canvas.before:
            Color(*CARD_BG)
            self.rect = RoundedRectangle(radius=[dp(16)])
        self.bind(pos=self._upd, size=self._upd)

    def _upd(self, *a):
        self.rect.pos = self.pos
        self.rect.size = self.size

def make_setting_row(label_text, widget):
    row = BoxLayout(size_hint_y=None, height=dp(48))
    lbl = Label(text=label_text, color=TEXT_DARK, halign="left", valign="middle", size_hint_x=0.6)
    lbl.bind(size=lbl.setter('text_size'))
    row.add_widget(lbl)
    row.add_widget(widget)
    return row

class SettingsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.lang = "en"
        self.user_id = None
        self.notif_mgr = NotificationManagerPython()
        self.voice_mgr = VoiceManager()

    def on_enter(self):
        app = App.get_running_app()
        if not app.current_user_id:
            self.manager.current = "login"
            return
        
        self.user_id = app.current_user_id
        user = db.get_user_by_id(self.user_id)
        if user:
            self.lang = user.get("language", "en")
        self.build_ui(user)

    def build_ui(self, user):
        self.clear_widgets()
        
        outer = BoxLayout(orientation="vertical")
        with outer.canvas.before:
            Color(*NAVY_BG)
            self.bg = RoundedRectangle(radius=[0])
        outer.bind(pos=lambda *a: setattr(self.bg, "pos", outer.pos),
                   size=lambda *a: setattr(self.bg, "size", outer.size))

        top_bar = BoxLayout(size_hint_y=None, height=dp(60), padding=[dp(16), dp(10)])
        btn_back = Button(text="< Back", size_hint=(None, 1), width=dp(80), background_normal="", background_color=(0,0,0,0))
        btn_back.bind(on_release=lambda x: setattr(self.manager, "current", "dashboard"))
        top_bar.add_widget(btn_back)
        top_bar.add_widget(Label(text=t(self.lang, "settings"), font_size=dp(20), bold=True, color=TEXT_LIGHT))
        outer.add_widget(top_bar)

        scroll = ScrollView()
        center_h = BoxLayout(orientation="horizontal", size_hint_y=None)
        center_h.bind(minimum_height=center_h.setter("height"))
        center_h.add_widget(Label(size_hint_x=1))
        
        content = BoxLayout(orientation="vertical", spacing=dp(16), size_hint=(None, None), width=dp(380))
        content.bind(minimum_height=content.setter("height"))
        content.height = content.minimum_height

        # --- General Settings ---
        card = RoundedCard()
        
        self.lang_spinner = Spinner(
            text=LANG_LABELS.get(self.lang, "English"),
            values=("English", "हिन्दी", "తెలుగు"),
            background_normal="", background_color=INPUT_BG, color=TEXT_DARK,
            size_hint=(0.4, 1)
        )
        self.lang_spinner.bind(text=self.change_language)
        card.add_widget(make_setting_row(t(self.lang, "language"), self.lang_spinner))

        self.notif_switch = Switch(active=bool(user.get("notif_on", 1)), size_hint_x=0.4)
        self.notif_switch.bind(active=self.toggle_notif)
        card.add_widget(make_setting_row(t(self.lang, "notifications"), self.notif_switch))

        self.voice_switch = Switch(active=bool(user.get("voice_on", 1)), size_hint_x=0.4)
        self.voice_switch.bind(active=self.toggle_voice)
        card.add_widget(make_setting_row(t(self.lang, "voice_reminder"), self.voice_switch))

        self.snooze_spinner = Spinner(
            text=str(user.get("snooze_min", 5)),
            values=("5", "10", "15", "20", "30"),
            background_normal="", background_color=INPUT_BG, color=TEXT_DARK,
            size_hint=(0.4, 1)
        )
        self.snooze_spinner.bind(text=self.change_snooze)
        card.add_widget(make_setting_row(t(self.lang, "snooze_duration"), self.snooze_spinner))
        
        content.add_widget(card)

        # --- Test Buttons ---
        test_card = RoundedCard(fixed_height=dp(140))
        
        btn_test_notif = Button(text=t(self.lang, "test_notification"), background_normal="", background_color=BTN_BLUE, size_hint_y=None, height=dp(48))
        btn_test_notif.bind(on_release=self.test_notif)
        test_card.add_widget(btn_test_notif)

        btn_test_voice = Button(text=t(self.lang, "test_voice"), background_normal="", background_color=BTN_GREEN, size_hint_y=None, height=dp(48))
        btn_test_voice.bind(on_release=self.test_voice)
        test_card.add_widget(btn_test_voice)

        content.add_widget(test_card)

        # --- About Card (Fixed height to prevent clipping) ---
        about_card = RoundedCard(fixed_height=dp(110))
        about_text = (
            f"[b]{t(self.lang, 'about')}[/b]\n"
            "Version 1.0.0\n"
            "© 2026 Medicine Reminder"
        )
        about_lbl = Label(
            text=about_text, 
            markup=True,
            color=TEXT_DARK, 
            halign="center", 
            valign="middle",
            font_size=dp(14)
        )
        about_lbl.bind(size=about_lbl.setter('text_size'))
        about_card.add_widget(about_lbl)
        content.add_widget(about_card)

        center_h.add_widget(content)
        center_h.add_widget(Label(size_hint_x=1))
        scroll.add_widget(center_h)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def change_language(self, spinner, text):
        for code, label in LANG_LABELS.items():
            if label == text:
                self.lang = code
                break
        db.update_user_settings(self.user_id, language=self.lang)
        user = db.get_user_by_id(self.user_id)
        self.build_ui(user)
        dashboard = self.manager.get_screen("dashboard")
        dashboard.lang = self.lang
        dashboard.build_ui()
        dashboard.refresh()

    def toggle_notif(self, switch, value):
        db.update_user_settings(self.user_id, notif_on=int(value))

    def toggle_voice(self, switch, value):
        db.update_user_settings(self.user_id, voice_on=int(value))

    def change_snooze(self, spinner, text):
        try:
            db.update_user_settings(self.user_id, snooze_min=int(text))
        except ValueError:
            pass

    def test_notif(self, *a):
        self.notif_mgr.show_notification(
            t(self.lang, "notif_title"), 
            t(self.lang, "test_msg"),
            "Paracetamol", "1 tablet", "09:00", 0, self.lang
        )

    def test_voice(self, *a):
        self.voice_mgr.speak(t(self.lang, "test_voice_msg"), self.lang)