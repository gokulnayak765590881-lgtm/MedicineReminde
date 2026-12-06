from kivy.utils import platform
from datetime import datetime

IS_ANDROID = (platform == 'android')

# Define a dummy decorator for Windows
def run_on_ui_thread(func):
    return func

if IS_ANDROID:
    from jnius import autoclass, cast
    from android import mActivity
    from android.runnable import run_on_ui_thread

    Context = autoclass('android.content.Context')
    Intent = autoclass('android.content.Intent')
    PendingIntent = autoclass('android.app.PendingIntent')
    AlarmManager = autoclass('android.app.AlarmManager')
    NotificationManager = autoclass('android.app.NotificationManager')
    NotificationChannel = autoclass('android.app.NotificationChannel')
    NotificationCompat = autoclass('androidx.core.app.NotificationCompat')
    Build = autoclass('android.os.Build')
    R = autoclass('android.R')
    PythonActivity = autoclass('org.kivy.android.PythonActivity')

class NotificationManagerPython:
    def __init__(self):
        self.channel_id = "med_reminder_channel"
        self.notification_id = 1001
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

    def schedule_alarm(self, reminder_id, med_name, dosage, date_str, time_str, lang_code, snooze_min=5):
        if not IS_ANDROID:
            print(f"[Simulated Alarm] Scheduled for {med_name} at {date_str} {time_str}")
            return
            
        try:
            target_dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
            timestamp = int(target_dt.timestamp() * 1000)
            
            context = PythonActivity.mActivity
            intent = Intent(context, autoclass('org.kivy.android.PythonActivity'))
            intent.setAction(f"MED_REMINDER_{reminder_id}")
            intent.putExtra("reminder_id", reminder_id)
            intent.putExtra("med_name", med_name)
            intent.putExtra("dosage", dosage)
            intent.putExtra("time_str", time_str)
            intent.putExtra("lang_code", lang_code)

            pending_intent = PendingIntent.getActivity(
                context, reminder_id, intent, 
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE
            )

            alarm_manager = cast(AlarmManager, context.getSystemService(Context.ALARM_SERVICE))
            
            if Build.VERSION.SDK_INT >= 31:
                if alarm_manager.canScheduleExactAlarms():
                    alarm_manager.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, timestamp, pending_intent)
                else:
                    alarm_manager.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, timestamp, pending_intent)
            else:
                alarm_manager.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, timestamp, pending_intent)
        except Exception as e:
            print("Error scheduling alarm:", e)

    def cancel_alarm(self, reminder_id):
        if not IS_ANDROID: return
        try:
            context = PythonActivity.mActivity
            intent = Intent(context, autoclass('org.kivy.android.PythonActivity'))
            pending_intent = PendingIntent.getActivity(
                context, reminder_id, intent, 
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE
            )
            alarm_manager = cast(AlarmManager, context.getSystemService(Context.ALARM_SERVICE))
            alarm_manager.cancel(pending_intent)
        except Exception as e:
            print("Error cancelling alarm:", e)

    @run_on_ui_thread
    def show_notification(self, title, message, med_name, dosage, time_str, reminder_id=0):
        if not IS_ANDROID:
            print(f"[Simulated Notification] {title} - {message} {med_name} ({dosage}) at {time_str}")
            return
            
        try:
            context = PythonActivity.mActivity
            nm = cast(NotificationManager, context.getSystemService(Context.NOTIFICATION_SERVICE))

            intent = Intent(context, autoclass('org.kivy.android.PythonActivity'))
            pending_intent = PendingIntent.getActivity(
                context, 0, intent, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE
            )

            builder = NotificationCompat.Builder(context, self.channel_id)
            builder.setSmallIcon(R.drawable.icon)
            builder.setContentTitle(title)
            builder.setContentText(f"{message} {med_name} ({dosage})")
            builder.setPriority(NotificationCompat.PRIORITY_HIGH)
            builder.setAutoCancel(True)
            builder.setContentIntent(pending_intent)
            
            builder.addAction(R.drawable.icon, "TAKEN", pending_intent)
            builder.addAction(R.drawable.icon, "SNOOZE", pending_intent)

            nm.notify(self.notification_id + int(reminder_id), builder.build())
        except Exception as e:
            print("Error showing notification:", e)