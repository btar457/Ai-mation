"""لقطة متحركة: صورة HiDream (مجانية) ثم تحريكها بـ Wan 2.2 I2V (حصة ZeroGPU). الاستخدام: python gen_clip.py ID"""
import os, sys, shutil, time
from gradio_client import Client, handle_file
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, "scripts"); from clips import CLIPS, STYLE
sid = sys.argv[1]; img_prompt, motion = CLIPS[sid]
img = f"images/{sid}.png"
if not os.path.exists(img):
    h = Client("HiDream-ai/HiDream-O1-Image", verbose=False)
    r = h.predict(img_prompt + ", " + STYLE, "9:16", "text, letters, watermark, cartoon, deformed hands", False, 7, 5.0, api_name="/_generate_wrapped")
    shutil.copy(r[0]["path"] if isinstance(r[0], dict) else r[0], img); print("img ok", sid, flush=True)
t = time.time()
w = Client("zerogpu-aoti/wan2-2-fp8da-aoti-faster", verbose=False)
v, _ = w.predict(handle_file(img), motion, 6, "static, still image, blurry, deformed hands, extra fingers, text, watermark", float(os.environ.get("DUR", 5.0)), 1, 1, 42, True, api_name="/generate_video")
shutil.copy(v["video"] if isinstance(v, dict) else v, f"clips/{sid}.mp4"); print("clip ok", sid, round(time.time() - t), "s", flush=True)
