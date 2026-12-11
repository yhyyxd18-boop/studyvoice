# language: Python, file: core/audio.py
import time
from jnius import autoclass, PythonJavaClass, java_method

PythonActivity = autoclass('org.kivy.android.PythonActivity')
TextToSpeech = autoclass('android.speech.tts.TextToSpeech')
Locale = autoclass('java.util.Locale')
Intent = autoclass('android.content.Intent')
RecognizerIntent = autoclass('android.speech.RecognizerIntent')

_tts = None


class _InitListener(PythonJavaClass):
    __javainterfaces__ = ['android/speech/tts/TextToSpeech$OnInitListener']
    __javacontext__ = 'app'

    @java_method('(I)V')
    def onInit(self, status):
        global _tts
        if status == 0:
            _tts.setLanguage(Locale('ar', 'SA'))


def init_tts():
    global _tts
    if _tts:
        return
    activity = PythonActivity.mActivity
    _tts = TextToSpeech(activity, _InitListener())


def speak(text: str):
    init_tts()
    if _tts:
        _tts.speak(text, TextToSpeech.QUEUE_FLUSH, None, 'utt1')


_result = {'text': None}


def listen(timeout: int = 30):
    global _result
    _result = {'text': None}
    activity = PythonActivity.mActivity
    intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
    intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,
                    RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
    intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, 'ar-SA')
    intent.putExtra(RecognizerIntent.EXTRA_PROMPT, 'تكلم الآن')
    activity.startActivityForResult(intent, 1001)
    start = time.time()
    while time.time() - start < timeout:
        time.sleep(0.3)
        if _result['text']:
            return _result['text']
    return None
