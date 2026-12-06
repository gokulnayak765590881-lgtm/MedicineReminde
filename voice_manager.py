from kivy.utils import platform

IS_ANDROID = (platform == 'android')

# Define a dummy decorator for Windows
def run_on_ui_thread(func):
    return func

if IS_ANDROID:
    from jnius import autoclass, PythonJavaClass, java_method
    from android.runnable import run_on_ui_thread
    TextToSpeech = autoclass('android.speech.tts.TextToSpeech')
    Locale = autoclass('java.util.Locale')
    PythonActivity = autoclass('org.kivy.android.PythonActivity')

    class TTSListener(PythonJavaClass):
        __javainterfaces__ = ['android/speech/tts/TextToSpeech$OnInitListener']
        
        def __init__(self, callback):
            super().__init__()
            self.callback = callback

        @java_method('(I)V')
        def onInit(self, status):
            if status == TextToSpeech.SUCCESS:
                self.callback()

class VoiceManager:
    def __init__(self):
        self.tts = None
        if IS_ANDROID:
            self.listener = TTSListener(self.on_tts_init)
            self.tts = TextToSpeech(PythonActivity.mActivity, self.listener)

    def on_tts_init(self):
        print("TTS Initialized successfully")

    @run_on_ui_thread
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