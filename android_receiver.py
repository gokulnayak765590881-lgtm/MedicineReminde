from kivy.utils import platform
import database as db
from notification_manager import NotificationManagerPython

IS_ANDROID = (platform == 'android')

def restore_all_alarms():
    if not IS_ANDROID:
        return
        
    print("Restoring alarms after boot...")
    notif_mgr = NotificationManagerPython()
    
    # Get all pending reminders from all users
    conn = db.get_conn()
    pending = conn.execute("SELECT * FROM reminders WHERE status='pending'").fetchall()
    conn.close()
    
    for r in pending:
        notif_mgr.schedule_alarm(
            r['id'], r['medicine'], r['dosage'], 
            r['date'], r['time'], "en"
        )
    print(f"Restored {len(pending)} alarms.")