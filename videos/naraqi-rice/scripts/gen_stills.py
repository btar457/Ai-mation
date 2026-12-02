import os, sys, shutil
from gradio_client import Client
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, "scripts"); from stills import STILLS, STYLE; from clips import CLIPS, STYLE as CST
jobs = [(k, STILLS[k] + ", " + STYLE) for k in STILLS] + [(k, CLIPS[k][0] + ", " + CST) for k in ("C3","C5","C6","C7","C8")]
c = Client("HiDream-ai/HiDream-O1-Image", verbose=False)
for k, p in jobs:
    if os.path.exists(f"images/{k}.png"): continue
    try:
        r = c.predict(p, "9:16", "text, letters, watermark, cartoon, deformed hands, extra fingers", False, 11, 5.0, api_name="/_generate_wrapped")
        shutil.copy(r[0]["path"] if isinstance(r[0], dict) else r[0], f"images/{k}.png"); print("ok", k, flush=True)
    except Exception as e: print("ERR", k, str(e)[:150], flush=True)
print("DONE")
