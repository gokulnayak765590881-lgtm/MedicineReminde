import sqlite3
import os

DB_NAME = "medicine_reminder.db"

def get_conn():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            pin TEXT NOT NULL,
            full_name TEXT,
            age TEXT,
            mobile TEXT,
            email TEXT,
            photo TEXT,
            language TEXT DEFAULT 'en',
            voice_on INTEGER DEFAULT 1,
            notif_on INTEGER DEFAULT 1,
            snooze_min INTEGER DEFAULT 5
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            medicine TEXT NOT NULL,
            dosage TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            repeat_rule TEXT DEFAULT 'once',
            repeat_days TEXT DEFAULT '',
            instructions TEXT DEFAULT '',
            status TEXT DEFAULT 'pending',
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reminder_id INTEGER,
            user_id INTEGER,
            action TEXT,
            timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()

def add_user(username, pin, full_name=""):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO users (username, pin, full_name) VALUES (?,?,?)",
            (username, pin, full_name)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def get_user(username):
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    conn.close()
    return dict(row) if row else None

def get_user_by_id(user_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None

def get_all_users():
    conn = get_conn()
    rows = conn.execute("SELECT id, username, full_name FROM users").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def delete_user(user_id):
    conn = get_conn()
    conn.execute("DELETE FROM reminders WHERE user_id=?", (user_id,))
    conn.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit()
    conn.close()

def add_reminder(user_id, medicine, dosage, date, time, repeat_rule="once", repeat_days="", instructions=""):
    conn = get_conn()
    try:
        dup = conn.execute(
            "SELECT id FROM reminders WHERE user_id=? AND medicine=? AND date=? AND time=?",
            (user_id, medicine, date, time)
        ).fetchone()
        if dup:
            return False
        cursor = conn.execute(
            "INSERT INTO reminders (user_id, medicine, dosage, date, time, repeat_rule, repeat_days, instructions, status) VALUES (?,?,?,?,?,?,?,?,'pending')",
            (user_id, medicine, dosage, date, time, repeat_rule, repeat_days, instructions)
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()

def get_reminders(user_id):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM reminders WHERE user_id=? ORDER BY date, time", (user_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_reminder(reminder_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM reminders WHERE id=?", (reminder_id,)).fetchone()
    conn.close()
    return dict(row) if row else None

def update_reminder(reminder_id, medicine, dosage, date, time, repeat_rule, repeat_days, instructions):
    conn = get_conn()
    conn.execute(
        "UPDATE reminders SET medicine=?, dosage=?, date=?, time=?, repeat_rule=?, repeat_days=?, instructions=? WHERE id=?",
        (medicine, dosage, date, time, repeat_rule, repeat_days, instructions, reminder_id)
    )
    conn.commit()
    conn.close()

def update_status(reminder_id, status):
    conn = get_conn()
    conn.execute("UPDATE reminders SET status=? WHERE id=?", (status, reminder_id))
    conn.commit()
    conn.close()

def delete_reminder(reminder_id):
    conn = get_conn()
    conn.execute("DELETE FROM reminders WHERE id=?", (reminder_id,))
    conn.commit()
    conn.close()

def get_stats(user_id):
    conn = get_conn()
    total = conn.execute("SELECT COUNT(*) FROM reminders WHERE user_id=?", (user_id,)).fetchone()[0]
    pending = conn.execute("SELECT COUNT(*) FROM reminders WHERE user_id=? AND status='pending'", (user_id,)).fetchone()[0]
    completed = conn.execute("SELECT COUNT(*) FROM reminders WHERE user_id=? AND status='completed'", (user_id,)).fetchone()[0]
    missed = conn.execute("SELECT COUNT(*) FROM reminders WHERE user_id=? AND status='missed'", (user_id,)).fetchone()[0]
    conn.close()
    return {"total": total, "pending": pending, "completed": completed, "missed": missed}

def update_user_settings(user_id, language=None, voice_on=None, notif_on=None, snooze_min=None):
    conn = get_conn()
    if language is not None:
        conn.execute("UPDATE users SET language=? WHERE id=?", (language, user_id))
    if voice_on is not None:
        conn.execute("UPDATE users SET voice_on=? WHERE id=?", (int(voice_on), user_id))
    if notif_on is not None:
        conn.execute("UPDATE users SET notif_on=? WHERE id=?", (int(notif_on), user_id))
    if snooze_min is not None:
        conn.execute("UPDATE users SET snooze_min=? WHERE id=?", (int(snooze_min), user_id))
    conn.commit()
    conn.close()

def update_user_profile(user_id, full_name, age, mobile, email, photo=None):
    conn = get_conn()
    if photo is not None:
        conn.execute(
            "UPDATE users SET full_name=?, age=?, mobile=?, email=?, photo=? WHERE id=?",
            (full_name, age, mobile, email, photo, user_id)
        )
    else:
        conn.execute(
            "UPDATE users SET full_name=?, age=?, mobile=?, email=? WHERE id=?",
            (full_name, age, mobile, email, user_id)
        )
    conn.commit()
    conn.close()

def update_pin(user_id, new_pin):
    conn = get_conn()
    conn.execute("UPDATE users SET pin=? WHERE id=?", (new_pin, user_id))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database created:", os.path.abspath(DB_NAME))