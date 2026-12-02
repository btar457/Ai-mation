import sys, shutil, time
from gradio_client import Client
P = "close-up of white basmati rice being poured from a cloth sack into a large old copper pot, grains falling slowly, warm dim kitchen light, steam, cinematic, realistic, vertical"
sid = sys.argv[1]; t = time.time()
try:
    c = Client(sid, verbose=False)
    if sid.startswith("OpenKing"):
        r = c.predict(P, None, 480, 832, 49, 30, 5.0, 7, api_name="/generate_video"); v = r[0]
    else:
        v = c.predict(P, api_name="/infer")
    p = v["video"] if isinstance(v, dict) else v
    out = f"clips/test_{sid.split('/')[0]}.mp4"; shutil.copy(p, out); print("ok", sid, out, round(time.time()-t), "s")
except Exception as e: print("ERR", sid, str(e)[:300], round(time.time()-t), "s")
