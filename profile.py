from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.app import App

import database as db
from translations import t

# --- Theme Colors ---
NAVY_BG = (0.08, 0.15, 0.25, 1)
CARD_BG = (0.95, 0.96, 0.98, 1)
TEXT_DARK = (0.15, 0.2, 0.25, 1)
TEXT_LIGHT = (0.9, 0.95, 1, 1)
INPUT_BG = (0.88, 0.9, 0.93, 1)
BTN_BLUE = (0.15, 0.45, 0.75, 1)
BTN_RED = (0.8, 0.3, 0.3, 1)

def make_input(hint):
    return TextInput(
        hint_text=hint, multiline=False, size_hint_y=None, height=dp(48),
        font_size=dp(16), padding=[dp(12), dp(12)],
        background_color=INPUT_BG, foreground_color=TEXT_DARK,
        hint_text_color=(0.4, 0.45, 0.5, 1), cursor_color=NAVY_BG,
    )

def make_label(text):
    # Left-aligned label for forms
    lbl = Label(
        text=text, color=TEXT_DARK, size_hint_y=None, height=dp(24), 
        halign="left", valign="middle"
    )
    lbl.bind(size=lbl.setter('text_size'))
    return lbl

class RoundedCard(BoxLayout):
    def __init__(self, fixed_height=None, **kwargs):
        super().__init__(orientation="vertical", padding=dp(16), spacing=dp(10), **kwargs)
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

class ProfileScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.lang = "en"
        self.user_id = None
        self.build_ui()

    def on_enter(self):
        app = App.get_running_app()
        if not app.current_user_id:
            self.manager.current = "login"
            return
        self.user_id = app.current_user_id
        user = db.get_user_by_id(self.user_id)
        if user:
            self.lang = user.get("language", "en")
            self.load_user_data(user)
        self.update_stats()

    def build_ui(self):
        self.clear_widgets()
        
        outer = BoxLayout(orientation="vertical")
        with outer.canvas.before:
            Color(*NAVY_BG)
            self.bg = RoundedRectangle(radius=[0])
        outer.bind(pos=lambda *a: setattr(self.bg, "pos", outer.pos),
                   size=lambda *a: setattr(self.bg, "size", outer.size))

        # Top Bar
        top_bar = BoxLayout(size_hint_y=None, height=dp(60), padding=[dp(16), dp(10)])
        btn_back = Button(text="< Back", size_hint=(None, 1), width=dp(80), background_normal="", background_color=(0,0,0,0))
        btn_back.bind(on_release=lambda x: setattr(self.manager, "current", "dashboard"))
        top_bar.add_widget(btn_back)
        top_bar.add_widget(Label(text=t(self.lang, "profile"), font_size=dp(20), bold=True, color=TEXT_LIGHT))
        outer.add_widget(top_bar)

        scroll = ScrollView()
        center_h = BoxLayout(orientation="horizontal", size_hint_y=None)
        center_h.bind(minimum_height=center_h.setter("height"))
        center_h.add_widget(Label(size_hint_x=1))
        
        content = BoxLayout(orientation="vertical", spacing=dp(14), size_hint=(None, None), width=dp(380))
        content.bind(minimum_height=content.setter("height"))
        content.height = content.minimum_height

        # --- Profile Info Card ---
        info_card = RoundedCard()
        
        # Username display
        info_card.add_widget(make_label(t(self.lang, "username")))
        self.username_lbl = Label(text="", color=BTN_BLUE, bold=True, size_hint_y=None, height=dp(24), halign="left")
        self.username_lbl.bind(size=self.username_lbl.setter('text_size'))
        info_card.add_widget(self.username_lbl)

        info_card.add_widget(make_label(t(self.lang, "full_name")))
        self.name_input = make_input(t(self.lang, "full_name"))
        info_card.add_widget(self.name_input)

        info_card.add_widget(make_label(t(self.lang, "age")))
        self.age_input = make_input(t(self.lang, "age"))
        info_card.add_widget(self.age_input)

        info_card.add_widget(make_label(t(self.lang, "mobile")))
        self.mobile_input = make_input(t(self.lang, "mobile"))
        info_card.add_widget(self.mobile_input)

        info_card.add_widget(make_label(t(self.lang, "email")))
        self.email_input = make_input(t(self.lang, "email"))
        info_card.add_widget(self.email_input)

        save_btn = Button(text=t(self.lang, "save_changes"), size_hint_y=None, height=dp(48),
                          background_normal="", background_color=BTN_BLUE, bold=True)
        save_btn.bind(on_release=self.save_profile)
        info_card.add_widget(save_btn)

        content.add_widget(info_card)

        # --- Stats Card ---
        # FIX: Gave it a fixed height so it doesn't overlap text
        stats_card = RoundedCard(fixed_height=dp(130))
        stats_title = Label(text="My Statistics", color=NAVY_BG, bold=True, font_size=dp(16), size_hint_y=None, height=dp(26))
        stats_card.add_widget(stats_title)
        
        self.stats_lbl = Label(text="", color=TEXT_DARK, font_size=dp(15), halign="center", valign="top")
        self.stats_lbl.bind(size=self.stats_lbl.setter('text_size'))
        stats_card.add_widget(self.stats_lbl)
        
        content.add_widget(stats_card)

        # --- Actions Card ---
        action_card = RoundedCard(fixed_height=dp(130))
        
        pin_btn = Button(text=t(self.lang, "change_pin"), size_hint_y=None, height=dp(48),
                         background_normal="", background_color=BTN_BLUE)
        pin_btn.bind(on_release=self.change_pin)
        action_card.add_widget(pin_btn)

        logout_btn = Button(text=t(self.lang, "logout"), size_hint_y=None, height=dp(48),
                            background_normal="", background_color=BTN_RED, bold=True)
        logout_btn.bind(on_release=self.logout)
        action_card.add_widget(logout_btn)

        content.add_widget(action_card)

        center_h.add_widget(content)
        center_h.add_widget(Label(size_hint_x=1))
        scroll.add_widget(center_h)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def load_user_data(self, user):
        self.username_lbl.text = user["username"]
        self.name_input.text = user.get("full_name") or ""
        self.age_input.text = user.get("age") or ""
        self.mobile_input.text = user.get("mobile") or ""
        self.email_input.text = user.get("email") or ""

    def update_stats(self):
        if not self.user_id: return
        stats = db.get_stats(self.user_id)
        txt = f"Total Reminders: {stats['total']}\n"
        txt += f"Completed: {stats['completed']}\n"
        txt += f"Pending: {stats['pending']}"
        self.stats_lbl.text = txt

    def save_profile(self, *a):
        db.update_user_profile(
            self.user_id,
            self.name_input.text.strip(),
            self.age_input.text.strip(),
            self.mobile_input.text.strip(),
            self.email_input.text.strip()
        )
        # Simple feedback
        popup = Popup(title="Success", content=Label(text=t(self.lang, "saved")), size_hint=(0.6, 0.3))
        popup.open()

    def change_pin(self, *a):
        content = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(10))
        new_pin = make_input("New PIN")
        content.add_widget(new_pin)
        
        btn = Button(text="Save", size_hint_y=None, height=dp(48), background_normal="", background_color=BTN_BLUE)
        content.add_widget(btn)
        
        popup = Popup(title="Change PIN", content=content, size_hint=(0.8, 0.4))
        
        def save_pin(*args):
            if new_pin.text.strip():
                db.update_pin(self.user_id, new_pin.text.strip())
                popup.dismiss()
        btn.bind(on_release=save_pin)
        popup.open()

    def logout(self, *a):
        app = App.get_running_app()
        app.set_current_user(None)
        self.manager.current = "login"