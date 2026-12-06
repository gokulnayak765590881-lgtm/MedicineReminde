from kivy.utils import platform

IS_ANDROID = (platform == 'android')

if IS_ANDROID:
    from jnius import autoclass
    TextToSpeech = autoclass('android.speech.tts.TextToSpeech')
    Locale = autoclass('java.util.Locale')
    PythonActivity = autoclass('org.kivy.android.PythonActivity')

class VoiceManager:
    def __init__(self):
        self.tts = None
        if IS_ANDROID:
            # In a real app, you need to initialize and wait for onInit
            self.tts = TextToSpeech(PythonActivity.mActivity, None)
            self.tts.setLanguage(Locale.US)

    def speak(self, text, lang_code="en"):
        if not IS_ANDROID:
            print(f"[Simulated Voice] ({lang_code}): {text}")
            return

        if self.tts:
            if lang_code == "hi":
                self.tts.setLanguage(Locale("hi", "IN"))
            elif lang_code == "te":
                self.tts.setLanguage(Locale("te", "IN"))
            else:
                self.tts.setLanguage(Locale.US)
                
            self.tts.speak(text, TextToSpeech.QUEUE_FLUSH, None, "med_tts_id")