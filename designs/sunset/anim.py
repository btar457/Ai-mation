"""فيديو إعلان النظارة الشمسية: 8 ثوانٍ، 30 إطاراً/ثانية، 1080x1920."""
import os
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 8.0
L = lambda n: Image.open(f"L/{n}.png").convert("RGBA")
bg, title, gl, plain = L("bg"), L("title"), L("glasses"), L("glasses_plain")
floor, refl, top, head, sub, box, price = L("floor"), L("refl"), L("top"), L("head"), L("sub"), L("box"), L("price")
gx, gy = map(int, open("L/pos.txt").read().split())
fy = int(open("L/floor_y.txt").read())
rng = np.random.default_rng(9)
parts = [(rng.uniform(60, W - 60), rng.uniform(600, 1300), rng.uniform(2, 8), rng.uniform(20, 60), rng.uniform(0, 6.28)) for _ in range(30)]
grain = [rng.normal(0, 6, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(4)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = np.clip(1 - 0.32 * (((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2), 0.6, 1)[..., None]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def seg(t, a, b):
    return ease((t - a) / (b - a))


def fade(img, a):
    if a >= 1:
        return img
    out = img.copy()
    out.putalpha(img.getchannel("A").point(lambda v: int(v * a)))
    return out


def scaled(img, s):
    w, h = int(img.width * s), int(img.height * s)
    return img.resize((w, h), Image.LANCZOS)


os.makedirs("frames", exist_ok=True)
N = int(DUR * FPS)
for i in range(N):
    t = i / FPS
    cam = 1.0 + 0.04 * (t / DUR)  # تقريب بطيء مستمر للكاميرا
    fr = bg.copy()
    # بقعة الضوء تشتد مع ظهور المنتج
    glow_a = 0.35 + 0.65 * seg(t, 0.8, 2.2)
    if glow_a < 1:
        dark = Image.new("RGBA", (W, H), (20, 5, 2, int(150 * (1 - glow_a))))
        fr.alpha_composite(dark)
    # العنوان: ينزل من الأعلى
    a = seg(t, 0.2, 1.1)
    if a > 0:
        fr.alpha_composite(fade(title, a), (0, int(-120 * (1 - a))))
    fr.alpha_composite(fade(top, seg(t, 0.6, 1.3)))
    # الأرضية والانعكاس
    fr.alpha_composite(fade(floor, seg(t, 0.8, 1.8)))
    # النظارة: تكبر وتصعد قليلاً، ثم يشتعل الغروب داخل العدستين
    a = seg(t, 1.0, 2.2)
    if a > 0:
        s = 0.82 + 0.18 * a
        sunset = seg(t, 2.4, 3.6)
        g = Image.blend(plain, gl, sunset) if sunset < 1 else gl
        gs = scaled(g, s)
        cx, cy = gx + gl.width / 2, gy + gl.height / 2 + 60 * (1 - a)
        rf = fade(scaled(refl, s), a * 0.9)
        fr.alpha_composite(rf, (int(cx - rf.width / 2), int(fy + (s - 1) * 40)))
        fr.alpha_composite(fade(gs, a), (int(cx - gs.width / 2), int(cy - gs.height / 2)))
    # جزيئات ذهبية تصعد بعد اشتعال الغروب
    pa = seg(t, 2.6, 3.4)
    if pa > 0:
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pd = ImageDraw.Draw(pl)
        for (x, y, r, sp, ph) in parts:
            yy_ = y - sp * t
            x_ = x + 10 * np.sin(t * 1.3 + ph)
            pd.ellipse((x_ - r, yy_ - r, x_ + r, yy_ + r), fill=(255, 210, 140, int(170 * pa)))
        fr.alpha_composite(pl.filter(ImageFilter.GaussianBlur(4)))
    # النصوص تصعد تباعاً
    for lay, a0 in ((head, 3.8), (sub, 4.3), (box, 4.9), (price, 5.5)):
        a = seg(t, a0, a0 + 0.6)
        if a > 0:
            fr.alpha_composite(fade(lay, a), (0, int(40 * (1 - a))))
    # تقريب الكاميرا من المركز
    if cam > 1:
        cw, ch = int(W / cam), int(H / cam)
        fr = fr.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.LANCZOS)
    arr = np.array(fr.convert("RGB")).astype(np.float32)
    gr = np.repeat(np.repeat(grain[i % 4], 2, 0), 2, 1)
    arr = (arr + gr) * vig
    # تلاشٍ من الأسود في البداية
    arr *= min(1.0, t / 0.4)
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(f"frames/{i:04d}.jpg", quality=92)

subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", "frames/%04d.jpg",
                "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                "sunset-ad.mp4"], check=True)
print("done")
