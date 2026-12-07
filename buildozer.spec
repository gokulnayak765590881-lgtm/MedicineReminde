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

android.permissions = POST_NOTIFICATIONS,SCHEDULE_EXACT_ALARM,RECEIVE_BOOT_COMPLETED,WAKE_LOCK,VIBRATE
android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.build_tools_version = 36.0.0
android.sdk_path = .buildozer/android/platform/android-sdk
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
android.accept_sdk_license = True

android.accept_sdk_license = True

android.skip_update = True
