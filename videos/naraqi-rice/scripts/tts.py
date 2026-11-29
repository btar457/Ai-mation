"""صوت الراوي: Gemini TTS بالفصحى. الاستخدام: python tts.py VOICE OUT.wav"""
import base64, json, subprocess, sys, urllib.request, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines import LINES
VOICE, OUT = sys.argv[1], sys.argv[2]
MODEL = os.environ.get("MODEL", "gemini-2.5-flash-preview-tts")
desc = ("Narrator is a professional Arabic storyteller with a deep, warm, clear and captivating voice, reciting in correct classical "
        "Modern Standard Arabic with full vowel endings, like a documentary narrator telling a mysterious spiritual tale at night. "
        "He starts with an intriguing, slightly hushed hook, builds wonder during the vision in the grave, slows down with awe at "
        "the endless rice, and delivers the last two lines slowly and gravely with a long pause before the final sentence. "
        "Clear pauses between sentences, never rushed.")
script = "\n".join(f"Narrator: {t}" for t in LINES)
body = {"contents": [{"parts": [{"text": f"TTS the following conversation. {desc}\n{script}"}]}],
        "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"multiSpeakerVoiceConfig": {"speakerVoiceConfigs": [
            {"speaker": "Narrator", "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}},
            {"speaker": "Other", "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Puck"}}}]}}}}
req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                             data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
try: r = json.load(urllib.request.urlopen(req, timeout=400))
except urllib.error.HTTPError as e: sys.exit(e.read()[:300])
p = r["candidates"][0]["content"]["parts"][0]["inlineData"]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", "-", OUT], input=base64.b64decode(p["data"]), check=True)
print("ok", OUT)
