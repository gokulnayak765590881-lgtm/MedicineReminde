from kivy.utils import platform
from datetime import datetime

IS_ANDROID = (platform == 'android')

def run_on_ui_thread(func):
    return func

if IS_ANDROID:
    from jnius import autoclass, cast
    from android.runnable import run_on_ui_thread
    Context = autoclass('android.content.Context')
    Intent = autoclass('android.content.Intent')
    PendingIntent = autoclass('android.app.PendingIntent')
    AlarmManager = autoclass('android.app.AlarmManager')
    NotificationManager = autoclass('android.app.NotificationManager')
    NotificationChannel = autoclass('android.app.NotificationChannel')
    NotificationCompat = autoclass('androidx.core.app.NotificationCompat')
    Build = autoclass('android.os.Build')
    R = autoclass('android.R$drawable')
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
            channel = NotificationChannel(self.channel_id, "Medicine Reminders", NotificationManager.IMPORTANCE_HIGH)
            nm.createNotificationChannel(channel)

    def schedule_alarm(self, reminder_id, med_name, dosage, date_str, time_str, lang_code, snooze_min=5):
        if not IS_ANDROID:
            print(f"[Simulated Alarm] Scheduled for {med_name} at {date_str} {time_str}")
            return
        try:
            target_dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
            timestamp = int(target_dt.timestamp() * 1000)
            
            context = PythonActivity.mActivity
            intent = Intent(context, PythonActivity)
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
            if Build.VERSION.SDK_INT < 31 or alarm_manager.canScheduleExactAlarms():
                alarm_manager.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, timestamp, pending_intent)
            else:
                alarm_manager.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, timestamp, pending_intent)
        except Exception as e:
            print("Error scheduling alarm:", e)

    @run_on_ui_thread
    def show_notification(self, title, message, med_name, dosage, time_str, reminder_id=0, lang="en"):
        if not IS_ANDROID:
            print(f"[Simulated Notification] {title} - {message} {med_name} ({dosage})")
            return
        try:
            context = PythonActivity.mActivity
            nm = cast(NotificationManager, context.getSystemService(Context.NOTIFICATION_SERVICE))

            # Action buttons intents
            intent_taken = Intent(context, PythonActivity)
            intent_taken.setAction("ACTION_TAKEN")
            intent_taken.putExtra("reminder_id", reminder_id)
            pi_taken = PendingIntent.getActivity(context, int(reminder_id) * 2 + 1, intent_taken, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE)

            intent_snooze = Intent(context, PythonActivity)
            intent_snooze.setAction("ACTION_SNOOZE")
            intent_snooze.putExtra("reminder_id", reminder_id)
            pi_snooze = PendingIntent.getActivity(context, int(reminder_id) * 2 + 2, intent_snooze, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE)

            builder = NotificationCompat.Builder(context, self.channel_id)
            builder.setSmallIcon(R.ic_dialog_info)
            builder.setContentTitle(title)
            builder.setContentText(f"{message} {med_name} ({dosage})")
            builder.setPriority(NotificationCompat.PRIORITY_HIGH)
            builder.setAutoCancel(True)
            
            # Add buttons
            builder.addAction(R.ic_dialog_info, "TAKEN", pi_taken)
            builder.addAction(R.ic_dialog_info, "SNOOZE", pi_snooze)

            nm.notify(1001 + int(reminder_id), builder.build())
        except Exception as e:
            print("Error showing notification:", e)