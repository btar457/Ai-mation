"""يجهّز الصور (تكبير 1080x1920 + قص) وخرائط العمق (Depth Anything V2) وملف film/data.js من جدول اللقطات."""
import json, os, sys
from PIL import Image, ImageEnhance, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, "scripts")
OUT = "film/assets/img"; os.makedirs(OUT, exist_ok=True)

# اقتصاصات مشتقة: (المصدر، x0، y0، العرض كنسبة)
CROPS = {"S1c": ("S1", .15, .35, .70), "S2c": ("S2", .25, .30, .55), "S5c": ("S5", .20, .25, .60), "S6h1": ("S6", .19, .38, .62), "S6h2": ("S6", .28, .45, .45), "S7c": ("S7", .35, .40, .60)}
VIDS = {"C1", "C2", "C4"}   # لقطات فيديو حقيقية (film/assets/vid/ID.webm)؛ خريطة العمق من الإطار الأول
T = [
 ("C1", ("l1", 0.0), "in", dict(vid=1, dust=.2)),
 ("S1", ("l2", 0.0), "in", dict(flick=.6, dust=.3)), ("S1c", ("l2", 8.0), "push", dict(flick=.6)),
 ("S2", ("l3", 0.0), "push", dict(dust=.7)), ("WADI", ("l3", 2.85), "in", dict(dust=.3)),
 ("S3", ("l4", 1.0), "left", dict(dust=.8, shake=.2)), ("S2c", ("l4", 5.5), "in", dict(dust=.6)),
 ("S4", ("l5", 0.0), "push", dict(rays=.6, glow=[.5, .45, .12])), ("S5", ("l5", 4.5), "in", dict(rays=.5, dust=.4)),
 ("S5c", ("l6", 0.0), "orbit", dict(rays=.6, dust=.5)),
 ("S6h1", ("l7", 0.0), "push", dict(glow=[.5, .45, .12], flick=.4)),
 ("C7", ("l8", 0.0), "push", dict(glow=[.5, .55, .13], dust=.5)),
 ("C2", ("l9", 0.0), "in", dict(vid=1)), ("C4", ("l9", 4.2), "in", dict(vid=1)), ("C5", ("l9", 8.0), "push", dict(dust=.3)),
 ("S8", ("l10", 0.0), "in", dict(flick=.7)),
 ("S7c", ("l11", 0.0), "push", dict(flick=.5)), ("C6", ("l11", 4.5), "in", dict(flick=.4)),
 ("C8", ("l12", 0.0), "push", dict(desat=.5)),
 ("S6h2", ("l13", 0.0), "in", dict(desat=.3, dust=.3)),
]
FALLBACK = {}
def src_path(i):
    for ext in ("png", "jpg"):
        if os.path.exists(f"images/{i}.{ext}"): return f"images/{i}.{ext}"

def load(i):
    if i in CROPS:
        s, x0, y0, w = CROPS[i]; im = load(s); W, H = im.size
        cw = int(W * w); ch = int(cw * 16 / 9); x = int(W * x0); y = min(int(H * y0), H - ch)
        return im.crop((x, y, x + cw, y + ch))
    p = src_path(i if i not in VIDS else i + '_f0')
    if not p and i in FALLBACK:
        print("FALLBACK", i, "->", FALLBACK[i], flush=True); return load(FALLBACK[i])
    if not p: return None
    im = Image.open(p).convert("RGB")
    if p.endswith(".jpg"): im = im.crop((0, 0, im.width, int(im.height * .92)))   # علامة Pollinations
    return im

def fit(im):
    s = max(1080 / im.width, 1920 / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - 1080) // 2, (im.height - 1920) // 2
    return ImageEnhance.Sharpness(im.crop((l, t, l + 1080, t + 1920))).enhance(1.25)

from transformers import pipeline
import sys as _s
if "--data-only" in _s.argv:
    pass
dp = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
ids = sorted(set(x[0] for x in T)); missing = []
for i in ids:
    im = load(i)
    if im is None: missing.append(i); continue
    big = fit(im)
    if i not in VIDS: big.save(f"{OUT}/{i}.jpg", quality=92)
    d = dp(big.resize((540, 960)))["depth"].convert("L").filter(ImageFilter.GaussianBlur(2.5))
    d.save(f"{OUT}/{i}_d.png"); print("prep", i, flush=True)
if missing: sys.exit(f"missing images: {missing}")

tl = json.load(open("timeline.json"))
shots = []
SEG = {x["tag"]: x for x in tl["segments"]}
def at(anc):
    tag, off = anc
    seg = SEG[tag]
    return round(min(seg["start"] + off, seg["end"] - 0.3) if off > 0 else seg["start"] + off, 3)
T = [(img, at(anc), m, o) for img, anc, m, o in T]
for k, (img, a, m, o) in enumerate(T):
    b = T[k + 1][1] if k + 1 < len(T) else tl["duration"]
    shots.append({"img": img, "a": a, "b": b, "m": m, **{k: v for k, v in o.items() if v is not None}})
open("film/data.js", "w").write("const DATA = " + json.dumps({"duration": tl["duration"], "shots": shots, "words": tl["words"], "segments": tl["segments"],
                                 }, ensure_ascii=False) + ";\n")
print("data.js ok", len(shots), "shots")
