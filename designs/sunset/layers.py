"""إعلان نظارة شمسية: «ارتدِ الغروب» — الغروب داخل العدستين."""
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

W, H = 1080, 1920
FONT = "../edit/fonts/Cairo.ttf"
BEBAS = "../edit/fonts/BebasNeue.ttf"
CREAM = (255, 240, 222)
GOLD = (255, 190, 90)
CX = 525  # بعيداً عن أزرار تيك توك


def cairo(size, weight):
    f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    f.set_variation_by_axes([weight, 0])
    return f


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def tl(f, t):
    return ImageDraw.Draw(layer()).textlength(t, font=f, direction="rtl")


def centered(img, t, f, y, fill, cx=CX):
    ImageDraw.Draw(img).text((cx - tl(f, t) / 2, y), t, font=f, fill=fill, direction="rtl")


# 1) خلفية أحادية اللون (كهرماني) مع بقعة ضوء خلف المنتج، مثل مرجع GT5000
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
base = np.array([150, 48, 8], np.float32)
dark = np.array([46, 12, 4], np.float32)
spot_y = 900
d2 = (((xx - CX) / 1.0) ** 2 + ((yy - spot_y) / 1.25) ** 2) ** 0.5
k = np.clip(1 - d2 / 900, 0, 1)[..., None]
bg = dark + (base - dark) * k ** 0.9 + np.array([255, 150, 50], np.float32) * k ** 3 * 0.75
canvas = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert("RGBA")
canvas.save("L/bg.png")

# 2) عنوان ضخم مكثّف «SUNSET» يملأ العرض، والنظارة تغطي أسفله
fb = ImageFont.truetype(BEBAS, 100)
size = 100
while ImageDraw.Draw(layer()).textlength("SUNSET", font=ImageFont.truetype(BEBAS, size + 10)) < 1000:
    size += 10
fb = ImageFont.truetype(BEBAS, size)
big = layer()
bdw = ImageDraw.Draw(big)
tw = bdw.textlength("SUNSET", font=fb)
bdw.text((W / 2 - tw / 2, 400), "SUNSET", font=fb, fill=(255, 238, 220, 255))
ga = np.array(big.getchannel("A")).astype(np.float32)
ga *= np.clip(1.2 - (np.linspace(0, 1, H)[:, None] - 0.40) * 2.0, 0.15, 1)
big.putalpha(Image.fromarray(ga.astype(np.uint8)))
big.save("L/title.png")

# 3) النظارة: الغروب داخل العدستين
g = Image.open("glasses.png")
gw = 1000
g = g.resize((gw, int(g.height * gw / g.width)), Image.LANCZOS)
lens = Image.open("lens_mask.png").resize(g.size, Image.LANCZOS)
ss = Image.open("sunset.jpg").convert("RGB")
ss = ImageEnhance.Color(ss).enhance(1.0)
fill = ImageOps.fit(ss, g.size, Image.LANCZOS, centering=(0.62, 0.5))
orig = g.convert("RGB")
o = np.array(orig).astype(np.float32)
f = np.array(fill).astype(np.float32) * 0.92
lum = o.mean(2, keepdims=True) / 255
# انعكاسات العدسة الأصلية تبقى فوق الغروب (لمعان الزجاج)
spec = np.clip((lum - 0.72) / 0.28, 0, 1)
lensed = f * (1 - spec * 0.7) + 255 * spec * 0.7
# لمعة زجاجية قطرية
gloss = np.clip(1 - np.abs((np.arange(g.width)[None, :] * 0.35 + np.arange(g.height)[:, None]) - g.height * 0.55) / (g.height * 0.18), 0, 1)
lensed += (gloss[..., None] * 38)
m = np.array(lens).astype(np.float32)[..., None] / 255
out = o * (1 - m) + lensed * m
gl = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")
plain = g.convert("RGBA")
gl.putalpha(g.getchannel("A"))
gw2 = gw
gx, gy = W // 2 - gw // 2, 820
# الجسر الذهبي المزدوج بين العدستين (ضاع عند القص)
k = gw / 984
S4 = 4
br = Image.new("RGBA", (gl.width * S4, gl.height * S4), (0, 0, 0, 0))
bd = ImageDraw.Draw(br)
for (y0, sag, wd) in ((40, 12, 6), (86, 6, 5)):
    x0, x1 = 405 * k, 580 * k
    pts = [((x0 + (x1 - x0) * i / 40) * S4, (y0 * k - sag * k * np.sin(np.pi * i / 40)) * S4) for i in range(41)]
    bd.line(pts, fill=(140, 100, 55, 255), width=int((wd * k + 2) * S4), joint="curve")
    bd.line([(x, y - S4) for x, y in pts], fill=(240, 206, 150, 255), width=int(max(2, wd * k - 2) * S4), joint="curve")
brs = br.resize(gl.size, Image.LANCZOS)
gl.alpha_composite(brs)
plain.alpha_composite(brs)
gl.save("L/glasses.png"); plain.save("L/glasses_plain.png")
open("L/pos.txt","w").write(f"{gx} {gy}")
# انعكاس على أرضية لامعة مثل مرجع السيارة
floor_y = gy + gl.height + 30
fl = layer()
fd = ImageDraw.Draw(fl)
for y in range(floor_y, H):
    fd.line([(0, y), (W, y)], fill=(20, 6, 2, int(min(200, (y - floor_y) * 0.9))))
fl.save("L/floor.png")
ref = ImageOps.flip(gl)
ra = np.array(ref.getchannel("A")).astype(np.float32)
ra *= np.clip(0.45 - np.linspace(0, 1, ref.height)[:, None] * 0.9, 0, 1)
ref.putalpha(Image.fromarray(ra.astype(np.uint8)))
ref.filter(ImageFilter.GaussianBlur(3)).save("L/refl.png"); open("L/floor_y.txt","w").write(str(floor_y))
# جزيئات ضوء ذهبية متطايرة للحيوية (مثل أوراق الماتشا)
rngp = np.random.default_rng(9)
pl = layer()
pd = ImageDraw.Draw(pl)
for _ in range(28):
    x, y = rngp.uniform(60, W - 60), rngp.uniform(560, 1250)
    r = rngp.uniform(2, 9)
    pd.ellipse((x - r, y - r, x + r, y + r), fill=(255, 210, 140, int(rngp.uniform(60, 200))))


# 4) النصوص على طبقات منفصلة
t1 = layer(); d = ImageDraw.Draw(t1)
small = ImageFont.truetype(BEBAS, 34)
line = "GOLD AVIATOR  ·  COLLECTION 2026"
d.text((W / 2 - d.textlength(line, font=small) / 2, 300), line, font=small, fill=(*CREAM, 210))
t1.save("L/top.png")
t2 = layer()
centered(t2, "ارتدِ الغروب", cairo(104, 1000), 1300, (*CREAM, 255), cx=W / 2)
t2.save("L/head.png")
t3 = layer()
centered(t3, "نظارة شمسية  ·  طيّار ذهبي", cairo(44, 800), 1445, (*GOLD, 255), cx=W / 2)
t3.save("L/sub.png")
t4 = layer(); d = ImageDraw.Draw(t4)
bx0, by0, bx1, by1 = 120, 1525, W - 200, 1645
d.rounded_rectangle((bx0, by0, bx1, by1), 18, outline=(*CREAM, 150), width=2)
cols = [("عدسات", "مستقطبة"), ("حماية", "UV400"), ("إطار", "ذهبي")]
cw = (bx1 - bx0) / 3
for i, (a1, a2) in enumerate(cols):
    cxx = bx1 - cw * (i + 0.5)
    centered(t4, a1, cairo(30, 600), by0 + 16, (*CREAM, 190), cx=cxx)
    centered(t4, a2, cairo(40, 900), by0 + 56, (*GOLD, 255), cx=cxx)
    if i < 2:
        d.line((bx1 - cw * (i + 1), by0 + 22, bx1 - cw * (i + 1), by1 - 22), fill=(*CREAM, 90), width=2)
t4.save("L/box.png")
t5 = layer()
centered(t5, "٤٥٬٠٠٠ د.ع  ·  اطلبها الآن", cairo(46, 900), 1672, (*CREAM, 255), cx=(bx0 + bx1) / 2)
t5.save("L/price.png")
raise SystemExit
# 5) حبيبات خفيفة وتعتيم أطراف
rng = np.random.default_rng(2)
arr = np.array(canvas.convert("RGB")).astype(np.float32) + rng.normal(0, 6, (H, W, 1))
vig = 1 - 0.32 * (((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
arr *= np.clip(vig, 0.6, 1)[..., None]
Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save("poster.png")
print("ok", size)
