from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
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
BTN_BLUE = (0.15, 0.45, 0.75, 1)
BTN_GREEN = (0.2, 0.6, 0.5, 1)
BTN_RED = (0.8, 0.3, 0.3, 1)
BTN_ORANGE = (0.9, 0.5, 0.1, 1)

def make_rounded_bg(widget, color, radius=[dp(12)]):
    with widget.canvas.before:
        Color(*color)
        widget.rect = RoundedRectangle(radius=radius)
    widget.bind(pos=lambda *a: setattr(widget.rect, "pos", widget.pos),
                size=lambda *a: setattr(widget.rect, "size", widget.size))

class DashboardScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.lang = "en"
        self.build_ui()

    def on_enter(self):
        app = App.get_running_app()
        if not app.current_user_id:
            self.manager.current = "login"
            return
        user = db.get_user_by_id(app.current_user_id)
        if user:
            self.lang = user.get("language", "en")
        self.refresh()

    def build_ui(self):
        self.clear_widgets()
        
        # Background
        outer = BoxLayout(orientation="vertical")
        make_rounded_bg(outer, NAVY_BG, radius=[0])

        # Centered wrapper for desktop
        center_h = BoxLayout(orientation="horizontal")
        center_h.add_widget(Label(size_hint_x=1))
        
        main_layout = BoxLayout(orientation="vertical", size_hint_x=None, width=dp(400))
        
        # --- Top App Bar ---
        top_bar = BoxLayout(size_hint_y=None, height=dp(60), padding=[dp(16), dp(10)])
        self.title_lbl = Label(text=t(self.lang, "app_name"), font_size=dp(20), bold=True, color=TEXT_LIGHT, halign="left")
        self.title_lbl.bind(size=self.title_lbl.setter('text_size'))
        top_bar.add_widget(self.title_lbl)
        main_layout.add_widget(top_bar)

        # --- Scrollable Content ---
        scroll = ScrollView()
        self.content = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(16), size_hint_y=None)
        self.content.bind(minimum_height=self.content.setter("height"))

        # 1. Statistic Cards
        self.stats_layout = GridLayout(cols=2, spacing=dp(10), size_hint_y=None, height=dp(140))
        self.card_total = self.make_stat_card("0", t(self.lang, "total_reminders"), BTN_BLUE)
        self.card_pending = self.make_stat_card("0", t(self.lang, "pending"), BTN_ORANGE)
        self.card_completed = self.make_stat_card("0", t(self.lang, "completed"), BTN_GREEN)
        self.card_missed = self.make_stat_card("0", t(self.lang, "missed"), BTN_RED)
        
        self.stats_layout.add_widget(self.card_total)
        self.stats_layout.add_widget(self.card_pending)
        self.stats_layout.add_widget(self.card_completed)
        self.stats_layout.add_widget(self.card_missed)
        self.content.add_widget(self.stats_layout)

        # 2. Reminder List Header
        self.content.add_widget(Label(text="Your Reminders", font_size=dp(18), bold=True, color=TEXT_LIGHT, size_hint_y=None, height=dp(30), halign="left"))

        # 3. Reminder List Container
        self.list_layout = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
        self.list_layout.bind(minimum_height=self.list_layout.setter("height"))
        self.content.add_widget(self.list_layout)

        scroll.add_widget(self.content)
        main_layout.add_widget(scroll)

        # 4. Add Reminder Big Button
        add_btn_wrap = BoxLayout(size_hint_y=None, height=dp(70), padding=[dp(16), dp(8)])
        add_btn = Button(text="+ " + t(self.lang, "add_reminder"), font_size=dp(18), bold=True, background_normal="", background_color=BTN_BLUE, color=(1,1,1,1))
        add_btn.bind(on_release=lambda x: setattr(self.manager, "current", "add_reminder"))
        add_btn_wrap.add_widget(add_btn)
        main_layout.add_widget(add_btn_wrap)

        # 5. Bottom Navigation
        nav_bar = BoxLayout(size_hint_y=None, height=dp(60))
        make_rounded_bg(nav_bar, (0.05, 0.1, 0.15, 1), radius=[0])
        
        btn_dash = Button(text="Home", background_normal="", background_color=BTN_BLUE)
        btn_settings = Button(text=t(self.lang, "settings"), background_normal="", background_color=(0,0,0,0))
        btn_profile = Button(text=t(self.lang, "profile"), background_normal="", background_color=(0,0,0,0))
        
        btn_settings.bind(on_release=lambda x: setattr(self.manager, "current", "settings"))
        btn_profile.bind(on_release=lambda x: setattr(self.manager, "current", "profile"))
        
        nav_bar.add_widget(btn_dash)
        nav_bar.add_widget(btn_settings)
        nav_bar.add_widget(btn_profile)
        main_layout.add_widget(nav_bar)

        center_h.add_widget(main_layout)
        center_h.add_widget(Label(size_hint_x=1))
        outer.add_widget(center_h)
        self.add_widget(outer)

    def make_stat_card(self, val, title, color):
        card = BoxLayout(orientation="vertical", padding=dp(10))
        make_rounded_bg(card, CARD_BG)
        lbl_val = Label(text=val, font_size=dp(28), bold=True, color=color)
        lbl_title = Label(text=title, font_size=dp(12), color=TEXT_DARK)
        card.add_widget(lbl_val)
        card.add_widget(lbl_title)
        card.val_label = lbl_val
        return card

    def refresh(self):
        app = App.get_running_app()
        if not app.current_user_id:
            return
            
        stats = db.get_stats(app.current_user_id)
        self.card_total.val_label.text = str(stats["total"])
        self.card_pending.val_label.text = str(stats["pending"])
        self.card_completed.val_label.text = str(stats["completed"])
        self.card_missed.val_label.text = str(stats["missed"])

        self.list_layout.clear_widgets()
        reminders = db.get_reminders(app.current_user_id)
        
        if not reminders:
            self.list_layout.add_widget(Label(text=t(self.lang, "no_reminders"), color=(0.7, 0.7, 0.7, 1), size_hint_y=None, height=dp(50)))
            return

        for r in reminders:
            self.list_layout.add_widget(self.make_reminder_item(r))

    def make_reminder_item(self, r):
        item = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(6), size_hint_y=None, height=dp(110))
        make_rounded_bg(item, CARD_BG)
        
        status_colors = {"pending": BTN_ORANGE, "completed": BTN_GREEN, "missed": BTN_RED}
        status_color = status_colors.get(r["status"], BTN_BLUE)

        row1 = BoxLayout(size_hint_y=None, height=dp(30))
        row1.add_widget(Label(text=f"[b]{r['medicine']}[/b]", markup=True, font_size=dp(16), color=TEXT_DARK, halign="left"))
        row1.add_widget(Label(text=r['status'].upper(), font_size=dp(12), bold=True, color=status_color))
        item.add_widget(row1)

        details = f"{r['dosage']} | {r['date']} @ {r['time']}"
        item.add_widget(Label(text=details, font_size=dp(14), color=(0.4, 0.4, 0.4, 1), halign="left"))

        row3 = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(6))
        
        if r["status"] == "pending":
            b_taken = Button(text=t(self.lang, "taken"), background_normal="", background_color=BTN_GREEN)
            b_taken.bind(on_release=lambda x, rid=r["id"]: self.mark_taken(rid))
            row3.add_widget(b_taken)
        
        b_del = Button(text=t(self.lang, "delete"), background_normal="", background_color=BTN_RED)
        b_del.bind(on_release=lambda x, rid=r["id"]: self.delete_rem(rid))
        row3.add_widget(b_del)
        
        item.add_widget(row3)
        return item

    def mark_taken(self, reminder_id):
        db.update_status(reminder_id, "completed")
        self.refresh()

    def delete_rem(self, reminder_id):
        db.delete_reminder(reminder_id)
        self.refresh()