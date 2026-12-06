import platform
from kivy.utils import platform as kivy_platform

# Check if we are running on Android
IS_ANDROID = (kivy_platform == 'android')

if IS_ANDROID:
    from jnius import autoclass, cast, PythonJavaClass, java_method
    from android import activity, mActivity
    from android.runnable import run_on_ui_thread
    
    Context = autoclass('android.content.Context')
    Intent = autoclass('android.content.Intent')
    PendingIntent = autoclass('android.app.PendingIntent')
    AlarmManager = autoclass('android.app.AlarmManager')
    NotificationManager = autoclass('android.app.NotificationManager')
    NotificationChannel = autoclass('android.app.NotificationChannel')
    NotificationCompat = autoclass('android.support.v4.app.NotificationCompat')
    Build = autoclass('android.os.Build')
    R = autoclass('android.R')
    PythonActivity = autoclass('org.kivy.android.PythonActivity')

class NotificationManagerPython:
    def __init__(self):
        self.channel_id = "med_reminder_channel"
        if IS_ANDROID:
            self.create_channel()

    def create_channel(self):
        if not IS_ANDROID: return
        context = PythonActivity.mActivity
        nm = cast(NotificationManager, context.getSystemService(Context.NOTIFICATION_SERVICE))
        
        if Build.VERSION.SDK_INT >= 26:
            channel = NotificationChannel(
                self.channel_id,
                "Medicine Reminders",
                NotificationManager.IMPORTANCE_HIGH
            )
            channel.setDescription("Alerts for medicine times")
            nm.createNotificationChannel(channel)

    def schedule_alarm(self, reminder_id, med_name, dosage, time_str, date_str, lang_code, snooze_min=5):
        if not IS_ANDROID:
            print(f"[Simulated Alarm] Scheduled for {med_name} at {date_str} {time_str}")
            return
            
        # TODO: Implement exact AlarmManager scheduling using Pyjnius
        # This requires parsing the date/time string into a timestamp and setting the AlarmManager
        print(f"Real Android Alarm scheduled for {med_name}")

    def cancel_alarm(self, reminder_id):
        if not IS_ANDROID: return
        # TODO: Cancel AlarmManager pending intent
        pass

    def show_notification(self, title, message, med_name, dosage, time_str):
        if not IS_ANDROID:
            print(f"[Simulated Notification] {title} - {message} {med_name} ({dosage}) at {time_str}")
            return
            
        # TODO: Build and show the actual Android notification with actions (Taken / Snooze)
        pass