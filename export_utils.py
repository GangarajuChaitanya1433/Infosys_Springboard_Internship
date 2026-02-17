from gtts import gTTS
import os
import time

def text_to_speech(text, lang="en", slow=False):
    if not text or not text.strip():
        return None

    audio_file = "summary_audio.mp3"

    try:
        if os.path.exists(audio_file):
            os.remove(audio_file)

        tts = gTTS(text=text, lang=lang, slow=slow)
        tts.save(audio_file)
        time.sleep(0.3)
        return audio_file

    except Exception as e:
        # 🔴 NO CRASH — handled safely
        return None
