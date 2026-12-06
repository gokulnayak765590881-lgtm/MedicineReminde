from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.gridlayout import GridLayout
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.app import App
from datetime import datetime
import calendar

import database as db
from translations import t
from notification_manager import NotificationManagerPython

# --- Theme Colors ---
NAVY_BG = (0.08, 0.15, 0.25, 1)
CARD_BG = (0.95, 0.96, 0.98, 1)
TEXT_DARK = (0.15, 0.2, 0.25, 1)
TEXT_LIGHT = (0.9, 0.95, 1, 1)
INPUT_BG = (0.88, 0.9, 0.93, 1)
BTN_BLUE = (0.15, 0.45, 0.75, 1)

def make_input(hint, multiline=False):
    return TextInput(
        hint_text=hint, multiline=multiline, size_hint_y=None,
        height=dp(48) if not multiline else dp(80),
        font_size=dp(16), padding=[dp(12), dp(12)],
        background_color=INPUT_BG, foreground_color=TEXT_DARK,
        hint_text_color=(0.4, 0.45, 0.5, 1), cursor_color=NAVY_BG,
    )

class RoundedCard(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=dp(16), spacing=dp(12), **kwargs)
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

class AddReminderScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.lang = "en"
        self.notif_mgr = NotificationManagerPython()
        self.build_ui()

    def on_enter(self):
        app = App.get_running_app()
        if not app.current_user_id:
            self.manager.current = "login"
            return
        user = db.get_user_by_id(app.current_user_id)
        if user:
            self.lang = user.get("language", "en")
        self.build_ui()

    def build_ui(self):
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
        top_bar.add_widget(Label(text=t(self.lang, "add_reminder"), font_size=dp(20), bold=True, color=TEXT_LIGHT))
        outer.add_widget(top_bar)

        scroll = ScrollView()
        center_v = BoxLayout(orientation="vertical", size_hint_y=None)
        center_v.bind(minimum_height=center_v.setter("height"))
        center_h = BoxLayout(orientation="horizontal", size_hint_y=None)
        center_h.bind(minimum_height=center_h.setter("height"))
        center_h.add_widget(Label(size_hint_x=1))
        
        content = BoxLayout(orientation="vertical", spacing=dp(14), size_hint=(None, None), width=dp(380))
        content.bind(minimum_height=content.setter("height"))
        content.height = content.minimum_height

        card = RoundedCard()
        
        card.add_widget(Label(text=t(self.lang, "medicine"), color=TEXT_DARK, size_hint_y=None, height=dp(20), halign="left"))
        self.med_input = make_input("e.g. Paracetamol")
        card.add_widget(self.med_input)

        card.add_widget(Label(text=t(self.lang, "dosage"), color=TEXT_DARK, size_hint_y=None, height=dp(20), halign="left"))
        self.dose_input = make_input("e.g. 1 tablet, 5 ml")
        card.add_widget(self.dose_input)

        card.add_widget(Label(text=t(self.lang, "date"), color=TEXT_DARK, size_hint_y=None, height=dp(20), halign="left"))
        self.date_str = datetime.now().strftime("%Y-%m-%d")
        self.date_btn = Button(text=self.date_str, size_hint_y=None, height=dp(48), 
                               background_normal="", background_color=INPUT_BG, color=TEXT_DARK)
        self.date_btn.bind(on_release=self.open_date_picker)
        card.add_widget(self.date_btn)

        card.add_widget(Label(text=t(self.lang, "time"), color=TEXT_DARK, size_hint_y=None, height=dp(20), halign="left"))
        self.time_str = "09:00"
        self.time_btn = Button(text=self.time_str, size_hint_y=None, height=dp(48), 
                               background_normal="", background_color=INPUT_BG, color=TEXT_DARK)
        self.time_btn.bind(on_release=self.open_time_picker)
        card.add_widget(self.time_btn)

        card.add_widget(Label(text=t(self.lang, "repeat"), color=TEXT_DARK, size_hint_y=None, height=dp(20), halign="left"))
        self.repeat_spinner = Spinner(
            text=t(self.lang, "once"),
            values=(t(self.lang, "once"), t(self.lang, "daily"), t(self.lang, "weekly")),
            size_hint_y=None, height=dp(44),
            background_normal="", background_color=INPUT_BG, color=TEXT_DARK
        )
        card.add_widget(self.repeat_spinner)

        card.add_widget(Label(text=t(self.lang, "instructions"), color=TEXT_DARK, size_hint_y=None, height=dp(20), halign="left"))
        self.inst_input = make_input("e.g. After food", multiline=True)
        card.add_widget(self.inst_input)

        save_btn = Button(text=t(self.lang, "save"), size_hint_y=None, height=dp(50),
                          background_normal="", background_color=BTN_BLUE, font_size=dp(18), bold=True)
        save_btn.bind(on_release=self.save_reminder)
        card.add_widget(save_btn)

        content.add_widget(card)
        center_h.add_widget(content)
        center_h.add_widget(Label(size_hint_x=1))
        center_v.add_widget(center_h)
        scroll.add_widget(center_v)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def open_date_picker(self, *a):
        popup_content = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(10))
        
        top_row = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        month_spin = Spinner(values=[calendar.month_name[i] for i in range(1, 13)], text="Month")
        year_spin = Spinner(values=[str(y) for y in range(2024, 2031)], text=str(datetime.now().year))
        top_row.add_widget(month_spin)
        top_row.add_widget(year_spin)
        popup_content.add_widget(top_row)

        grid = GridLayout(cols=7, spacing=dp(4), size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))
        
        scroll = ScrollView()
        scroll.add_widget(grid)
        popup_content.add_widget(scroll)

        popup = Popup(title="Select Date", content=popup_content, size_hint=(None, None), size=(dp(350), dp(450)))
        
        def update_days(*args):
            grid.clear_widgets()
            m = list(calendar.month_name).index(month_spin.text) if month_spin.text in calendar.month_name else 1
            y = int(year_spin.text) if year_spin.text.isdigit() else datetime.now().year
            cal = calendar.monthcalendar(y, m)
            
            for day in ["Mo","Tu","We","Th","Fr","Sa","Su"]:
                grid.add_widget(Label(text=day, bold=True, size_hint_y=None, height=dp(30), color=(0.8, 0.8, 0.8, 1)))
            
            for week in cal:
                for day in week:
                    if day == 0:
                        grid.add_widget(Label(text="", size_hint_y=None, height=dp(36)))
                    else:
                        d_str = f"{y}-{m:02d}-{day:02d}"
                        btn = Button(text=str(day), size_hint_y=None, height=dp(36),
                                     background_normal="", background_color=INPUT_BG, color=TEXT_DARK)
                        def set_date(instance, val=d_str):
                            self.date_str = val
                            self.date_btn.text = val
                            popup.dismiss()
                        btn.bind(on_release=set_date)
                        grid.add_widget(btn)

        month_spin.bind(text=update_days)
        year_spin.bind(text=update_days)
        update_days()
        popup.open()

    def open_time_picker(self, *a):
        popup_content = BoxLayout(orientation="vertical", spacing=dp(20), padding=dp(20))
        
        row = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(60))
        
        h_spin = Spinner(values=[f"{i:02d}" for i in range(24)], text=self.time_str.split(":")[0], 
                         background_normal="", background_color=INPUT_BG, color=TEXT_DARK)
        m_spin = Spinner(values=[f"{i:02d}" for i in range(0, 60, 5)], text=self.time_str.split(":")[1],
                         background_normal="", background_color=INPUT_BG, color=TEXT_DARK)
        
        row.add_widget(h_spin)
        row.add_widget(Label(text=":", size_hint_x=None, width=dp(20), font_size=dp(24), color=(0.8, 0.8, 0.8, 1)))
        row.add_widget(m_spin)
        
        popup_content.add_widget(Label(text="Set Time (24h format)", color=(0.8, 0.8, 0.8, 1)))
        popup_content.add_widget(row)
        
        save_btn = Button(text="OK", size_hint_y=None, height=dp(48), background_normal="", background_color=BTN_BLUE)
        popup_content.add_widget(save_btn)
        
        popup = Popup(title="Select Time", content=popup_content, size_hint=(None, None), size=(dp(300), dp(250)))
        
        def set_time(*args):
            self.time_str = f"{h_spin.text}:{m_spin.text}"
            self.time_btn.text = self.time_str
            popup.dismiss()
            
        save_btn.bind(on_release=set_time)
        popup.open()

    def save_reminder(self, *a):
        med = self.med_input.text.strip()
        dose = self.dose_input.text.strip()
        inst = self.inst_input.text.strip()
        
        if not med or not dose:
            return

        repeat_map = {t(self.lang, "once"): "once", t(self.lang, "daily"): "daily", t(self.lang, "weekly"): "weekly"}
        repeat_val = repeat_map.get(self.repeat_spinner.text, "once")

        app = App.get_running_app()
        success = db.add_reminder(app.current_user_id, med, dose, self.date_str, self.time_str, repeat_val, "", inst)
        
        if success:
            # FETCH the reminder we just saved to get its ID
            reminders = db.get_reminders(app.current_user_id)
            new_rem = reminders[-1] if reminders else None
            
            if new_rem:
                # Schedule the Android Alarm
                self.notif_mgr.schedule_alarm(
                    new_rem["id"], med, dose, self.date_str, self.time_str, self.lang
                )
                
            self.med_input.text = ""
            self.dose_input.text = ""
            self.inst_input.text = ""
            self.manager.current = "dashboard"