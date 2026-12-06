from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp

import database as db
from translations import t

LANG_LABELS = {"en": "English", "hi": "हिन्दी", "te": "తెలుగు"}

# --- Theme Colors ---
NAVY_BG = (0.08, 0.15, 0.25, 1)
CARD_BG = (0.95, 0.96, 0.98, 1)
TEXT_DARK = (0.15, 0.2, 0.25, 1)
TEXT_LIGHT = (0.9, 0.95, 1, 1)
INPUT_BG = (0.88, 0.9, 0.93, 1)
BTN_BLUE = (0.15, 0.45, 0.75, 1)
BTN_GREEN = (0.2, 0.6, 0.5, 1)
BTN_RED = (0.8, 0.3, 0.3, 1)

def make_input(hint, password=False):
    return TextInput(
        hint_text=hint,
        password=password,
        multiline=False,
        size_hint_y=None,
        height=dp(48),
        font_size=dp(16),
        padding=[dp(12), dp(12)],
        background_color=INPUT_BG,
        foreground_color=TEXT_DARK,
        hint_text_color=(0.4, 0.45, 0.5, 1),
        cursor_color=NAVY_BG,
    )

def make_button(text, bg=BTN_BLUE, fg=(1, 1, 1, 1)):
    return Button(
        text=text,
        size_hint_y=None,
        height=dp(48),
        font_size=dp(15),
        background_normal="",
        background_color=bg,
        color=fg,
    )

class RoundedCard(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=dp(16), spacing=dp(10), **kwargs)
        self.size_hint_y = None
        with self.canvas.before:
            Color(*CARD_BG)
            self.rect = RoundedRectangle(radius=[dp(16)])
        self.bind(pos=self._upd, size=self._upd)
        self.bind(minimum_height=self._upd_height)

    def _upd(self, *a):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def _upd_height(self, *a):
        self.height = self.minimum_height

class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.lang = "en"
        self.build_ui()

    def build_ui(self):
        self.clear_widgets()

        outer = BoxLayout(orientation="vertical")
        with outer.canvas.before:
            Color(*NAVY_BG)
            self.bg = RoundedRectangle(radius=[0])
        outer.bind(pos=lambda *a: setattr(self.bg, "pos", outer.pos),
                   size=lambda *a: setattr(self.bg, "size", outer.size))

        scroll = ScrollView(size_hint=(1, 1))
        
        # Vertical wrapper to manage height inside the scroll
        center_v = BoxLayout(orientation="vertical", size_hint_y=None)
        center_v.bind(minimum_height=center_v.setter("height"))
        
        # Horizontal wrapper to center content side-to-side
        center_h = BoxLayout(orientation="horizontal", size_hint_y=None)
        center_h.bind(minimum_height=center_h.setter("height"))
        
        # Spacer left, content, spacer right
        center_h.add_widget(Label(size_hint_x=1))
        
        content = BoxLayout(orientation="vertical", spacing=dp(14),
                            size_hint=(None, None), size_hint_x=None,
                            width=dp(380))
        content.bind(minimum_height=content.setter("height"))
        content.height = content.minimum_height

        # Language row
        lang_row = BoxLayout(size_hint_y=None, height=dp(40))
        lang_row.add_widget(Label())
        self.lang_spinner = Spinner(
            text=LANG_LABELS[self.lang],
            values=("English", "हिन्दी", "తెలుగు"),
            size_hint=(None, 1),
            width=dp(120),
            background_normal="",
            background_color=BTN_BLUE,
            color=(1,1,1,1)
        )
        self.lang_spinner.bind(text=self.on_lang_change)
        lang_row.add_widget(self.lang_spinner)
        content.add_widget(lang_row)

        # Logo + titles
        logo = Label(
            text="Rx",
            font_size=dp(40),
            bold=True,
            color=BTN_GREEN,
            size_hint_y=None,
            height=dp(60),
        )
        content.add_widget(logo)

        content.add_widget(Label(
            text=t(self.lang, "app_name"),
            font_size=dp(26),
            bold=True,
            size_hint_y=None,
            height=dp(38),
            color=TEXT_LIGHT,
        ))
        content.add_widget(Label(
            text=t(self.lang, "welcome"),
            font_size=dp(14),
            size_hint_y=None,
            height=dp(24),
            color=(0.7, 0.8, 0.9, 1),
        ))

        # Card
        card = RoundedCard()
        card.add_widget(make_input(t(self.lang, "username")))
        self.user_input = card.children[-1]
        card.add_widget(make_input(t(self.lang, "password"), password=True))
        self.pin_input = card.children[-1]

        self.user_spinner = Spinner(
            text=t(self.lang, "select_user"),
            values=[],
            size_hint_y=None,
            height=dp(44),
            background_normal="",
            background_color=INPUT_BG,
            color=TEXT_DARK,
        )
        self.user_spinner.bind(text=self.on_user_pick)
        card.add_widget(self.user_spinner)
        self.refresh_users()

        save_btn = make_button(t(self.lang, "save_login"), BTN_BLUE)
        save_btn.bind(on_release=self.do_save_login)
        card.add_widget(save_btn)

        row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        b1 = make_button(t(self.lang, "remove_login_now"), BTN_GREEN)
        b1.bind(on_release=self.do_remove_now)
        b2 = make_button(t(self.lang, "remove_login_forever"), BTN_RED)
        b2.bind(on_release=self.do_remove_forever)
        row.add_widget(b1)
        row.add_widget(b2)
        card.add_widget(row)

        add_btn = make_button(t(self.lang, "add_user"), BTN_GREEN)
        add_btn.bind(on_release=self.do_add_user)
        card.add_widget(add_btn)

        content.add_widget(card)
        
        # Add content to horizontal wrap, then to vertical wrapper, then scroll
        center_h.add_widget(content)
        center_h.add_widget(Label(size_hint_x=1))
        
        center_v.add_widget(center_h)
        scroll.add_widget(center_v)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def refresh_users(self):
        users = db.get_all_users()
        self.user_spinner.values = [u["username"] for u in users]
        if not users:
            self.user_spinner.text = t(self.lang, "select_user")

    def on_user_pick(self, spinner, text):
        if text and text != t(self.lang, "select_user"):
            self.user_input.text = text

    def on_lang_change(self, spinner, text):
        for code, label in LANG_LABELS.items():
            if label == text:
                self.lang = code
                break
        self.build_ui()

    def show_msg(self, title, msg):
        Popup(title=title, content=Label(text=msg), size_hint=(0.8, 0.3)).open()

    def do_save_login(self, *a):
        username = self.user_input.text.strip()
        pin = self.pin_input.text.strip()
        if not username or not pin:
            self.show_msg("Error", t(self.lang, "invalid"))
            return
        user = db.get_user(username)
        if user:
            if user["pin"] != pin:
                self.show_msg("Error", t(self.lang, "wrong_pin"))
                return
            user_id = user["id"]
        else:
            if not db.add_user(username, pin):
                self.show_msg("Error", t(self.lang, "user_exists"))
                return
            user = db.get_user(username)
            user_id = user["id"]
        from kivy.app import App
        App.get_running_app().set_current_user(user_id)
        self.manager.current = "dashboard"

    def do_remove_now(self, *a):
        from kivy.app import App
        App.get_running_app().set_current_user(None)
        self.pin_input.text = ""
        self.show_msg("Info", "Logged out. Profile kept.")

    def do_remove_forever(self, *a):
        username = self.user_input.text.strip()
        if not username:
            self.show_msg("Error", t(self.lang, "invalid"))
            return
        user = db.get_user(username)
        if not user:
            self.show_msg("Error", t(self.lang, "wrong_pin"))
            return
        content = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(10))
        content.add_widget(Label(text=t(self.lang, "confirm_delete")))
        row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        yes = make_button(t(self.lang, "confirm"), BTN_RED)
        no = make_button(t(self.lang, "cancel"), (0.5, 0.5, 0.5, 1))
        row.add_widget(yes)
        row.add_widget(no)
        content.add_widget(row)
        popup = Popup(title="Confirm", content=content, size_hint=(0.85, 0.35))

        def do_yes(*x):
            db.delete_user(user["id"])
            popup.dismiss()
            self.refresh_users()
            self.user_input.text = ""
            self.pin_input.text = ""
            self.show_msg("Done", "User removed forever.")

        yes.bind(on_release=do_yes)
        no.bind(on_release=lambda *x: popup.dismiss())
        popup.open()

    def do_add_user(self, *a):
        content = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        u = make_input(t(self.lang, "username"))
        p = make_input(t(self.lang, "password"), password=True)
        f = make_input(t(self.lang, "full_name"))
        content.add_widget(u)
        content.add_widget(p)
        content.add_widget(f)
        row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        save = make_button(t(self.lang, "save"), BTN_BLUE)
        cancel = make_button(t(self.lang, "cancel"), (0.5, 0.5, 0.5, 1))
        row.add_widget(save)
        row.add_widget(cancel)
        content.add_widget(row)
        popup = Popup(title=t(self.lang, "add_user"), content=content, size_hint=(0.9, 0.5))

        def do_save(*x):
            un = u.text.strip()
            pn = p.text.strip()
            fn = f.text.strip()
            if not un or not pn:
                self.show_msg("Error", t(self.lang, "invalid"))
                return
            if not db.add_user(un, pn, fn):
                self.show_msg("Error", t(self.lang, "user_exists"))
                return
            popup.dismiss()
            self.refresh_users()
            self.show_msg("Done", t(self.lang, "saved"))

        save.bind(on_release=do_save)
        cancel.bind(on_release=lambda *x: popup.dismiss())
        popup.open()