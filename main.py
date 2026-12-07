from kivy.app import App
from kivy.uix.screenmanager import ScreenManager
from kivy.core.window import Window
from kivy.utils import platform
from kivy.clock import Clock
import os
import database as db
from login import LoginScreen, NAVY_BG
from dashboard import DashboardScreen
from add_reminder import AddReminderScreen
from profile import ProfileScreen
from settings import SettingsScreen
from notification_manager import NotificationManagerPython

class MedicineReminderApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_user_id = None
        self.notif_mgr = NotificationManagerPython()

    def set_current_user(self, user_id):
        self.current_user_id = user_id

    def on_start(self):
        if platform == 'android':
            from android import mActivity
            # Handle the intent that started the app
            self.check_intent(mActivity.getIntent())

    def check_intent(self, intent):
        if intent and intent.getAction():
            action = intent.getAction()
            rid = intent.getIntExtra("reminder_id", 0)
            
            if action.startswith("MED_REMINDER_") and rid > 0:
                reminder = db.get_reminder(rid)
                if reminder:
                    user = db.get_user_by_id(reminder["user_id"])
                    lang = (user or {}).get("language", "en")
                    if user and user.get("notif_on", 1):
                        from translations import t
                        med_name = intent.getStringExtra("med_name") or reminder["medicine"]
                        dosage = intent.getStringExtra("dosage") or reminder["dosage"]
                        time_str = intent.getStringExtra("time_str") or reminder["time"]
                        self.notif_mgr.show_notification(
                            t(lang, "notif_title"), t(lang, "notif_msg"),
                            med_name, dosage, time_str, rid, lang
                        )
                    if user and user.get("voice_on", 1):
                        from translations import t
                        text = t(lang, f"voice_{lang}", med=reminder["medicine"], dose=reminder["dosage"])
                        self.sm.get_screen("settings").voice_mgr.speak(text, lang)
                    if reminder["repeat_rule"] in ("daily", "weekly"):
                        from datetime import date, timedelta
                        step_days = 1 if reminder["repeat_rule"] == "daily" else 7
                        next_date = (date.fromisoformat(reminder["date"]) + timedelta(days=step_days)).isoformat()
                        db.update_reminder(
                            rid, reminder["medicine"], reminder["dosage"], next_date,
                            reminder["time"], reminder["repeat_rule"],
                            reminder["repeat_days"], reminder["instructions"]
                        )
                        self.notif_mgr.schedule_alarm(
                            rid, reminder["medicine"], reminder["dosage"],
                            next_date, reminder["time"], lang
                        )
            elif action == "ACTION_TAKEN" and rid > 0:
                reminder = db.get_reminder(rid)
                if reminder and reminder["repeat_rule"] in ("daily", "weekly"):
                    db.update_status(rid, "pending")
                else:
                    db.update_status(rid, "completed")
                print(f"Marked reminder {rid} as TAKEN from notification.")
                # Optional: Refresh dashboard if it's currently open
                if self.sm.current == "dashboard":
                    self.sm.get_screen("dashboard").refresh()
                    
            elif action == "ACTION_SNOOZE" and rid > 0:
                print(f"Snoozed reminder {rid} from notification.")
                # Schedule a new alarm in 5 mins
                rem = db.get_reminder(rid)
                if rem:
                    from datetime import datetime, timedelta
                    user = db.get_user_by_id(rem["user_id"])
                    snooze_min = int((user or {}).get("snooze_min", 5))
                    snooze_time = datetime.now() + timedelta(minutes=snooze_min)
                    self.notif_mgr.schedule_alarm(
                        rid, rem['medicine'], rem['dosage'], 
                        snooze_time.strftime("%Y-%m-%d"), 
                        snooze_time.strftime("%H:%M"), "en"
                    )

    def build(self):
        os.makedirs(self.user_data_dir, exist_ok=True)
        db.DB_NAME = os.path.join(self.user_data_dir, "medicine_reminder.db")
        db.init_db()
        if platform != "android":
            Window.size = (400, 750)
        Window.clearcolor = NAVY_BG

        self.sm = ScreenManager()
        self.sm.add_widget(LoginScreen(name="login"))
        self.sm.add_widget(DashboardScreen(name="dashboard"))
        self.sm.add_widget(AddReminderScreen(name="add_reminder"))
        self.sm.add_widget(ProfileScreen(name="profile"))
        self.sm.add_widget(SettingsScreen(name="settings"))
        
        self.sm.current = "login"
        return self.sm

if __name__ == "__main__":
    MedicineReminderApp().run()