[app]
title = Medicine Reminder
package.name = medicinereminder
package.domain = org.medicinereminder
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0

requirements = python3,kivy==2.3.2,pillow,pyjnius,android

orientation = portrait
fullscreen = 0

# Android Permissions
android.permissions = POST_NOTIFICATIONS,SCHEDULE_EXACT_ALARM,RECEIVE_BOOT_COMPLETED,WAKE_LOCK,VIBRATE
android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a

# Include the Android service for background alarms
android.services = 

[buildozer]
log_level = 2
warn_on_root = 1