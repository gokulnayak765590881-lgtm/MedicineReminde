from kivy.app import App
from kivy.uix.screenmanager import ScreenManager
from kivy.core.window import Window
from kivy.utils import platform
from kivy.clock import Clock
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
            
            if action == "ACTION_TAKEN" and rid > 0:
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
                    snooze_time = datetime.now() + timedelta(minutes=5)
                    self.notif_mgr.schedule_alarm(
                        rid, rem['medicine'], rem['dosage'], 
                        snooze_time.strftime("%Y-%m-%d"), 
                        snooze_time.strftime("%H:%M"), "en"
                    )

    def build(self):
        db.init_db()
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