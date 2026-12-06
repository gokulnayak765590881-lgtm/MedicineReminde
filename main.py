from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.core.window import Window
from kivy.metrics import dp

import database as db
from login import LoginScreen, NAVY_BG
from dashboard import DashboardScreen
from add_reminder import AddReminderScreen
from profile import ProfileScreen

class PlaceholderScreen(Screen):
    def __init__(self, name="placeholder", **kwargs):
        super().__init__(name=name, **kwargs)
        layout = BoxLayout(orientation="vertical", padding=dp(20), spacing=dp(10))
        layout.add_widget(Label(text=f"{name.capitalize()} Screen (Coming soon)", font_size=dp(22), color=(1,1,1,1)))
        back = Button(text="Back to Dashboard", size_hint_y=None, height=dp(48))
        back.bind(on_release=lambda x: setattr(self.manager, "current", "dashboard"))
        layout.add_widget(back)
        self.add_widget(layout)

class MedicineReminderApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_user_id = None

    def set_current_user(self, user_id):
        self.current_user_id = user_id

    def build(self):
        db.init_db()
        Window.size = (400, 750)
        Window.clearcolor = NAVY_BG

        self.sm = ScreenManager()
        self.sm.add_widget(LoginScreen(name="login"))
        self.sm.add_widget(DashboardScreen(name="dashboard"))
        self.sm.add_widget(AddReminderScreen(name="add_reminder"))
        self.sm.add_widget(ProfileScreen(name="profile"))
        
        self.sm.add_widget(PlaceholderScreen(name="settings"))
        
        self.sm.current = "login"
        return self.sm

if __name__ == "__main__":
    MedicineReminderApp().run()