"""«اقرأ»: صفحات كتاب تتحول إلى طيور تطير عبر حروف الكلمة."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FONT = "../edit/fonts/Cairo.ttf"
INK = (34, 28, 40)
CREAM = (255, 246, 232)
GOLD = (196, 120, 52)
CX = W // 2


def cairo(size, weight):
    f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    f.set_variation_by_axes([weight, 0])
    return f


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def tl(f, t):
    return ImageDraw.Draw(layer()).textlength(t, font=f, direction="rtl")


def centered(img, t, f, y, fill):
    ImageDraw.Draw(img).text((CX - tl(f, t) / 2, y), t, font=f, fill=fill, direction="rtl")


canvas = Image.open("bg.png").convert("RGBA")

# 1) «اقرأ» ضخمة بلون الحبر، خلف الطيور
word = "اقرأ"
size = 40
while tl(cairo(size + 8, 1000), word) < 960:
    size += 8
f = cairo(size, 1000)
txt = layer()
ImageDraw.Draw(txt).text((CX - tl(f, word) / 2, 40), word, font=f, fill=(*INK, 245), direction="rtl")
shadow = layer()
ImageDraw.Draw(shadow).text((CX - tl(f, word) / 2, 52), word, font=f, fill=(90, 40, 10, 90), direction="rtl")
canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(22)))
canvas.alpha_composite(txt)

# 2) الطيور والكتاب فوق الحروف
canvas.alpha_composite(Image.open("cut.png"))

# 3) النص السفلي على الخشب المعتم
dim = layer()
dd = ImageDraw.Draw(dim)
for y in range(1620, H):
    dd.line([(0, y), (W, y)], fill=(20, 12, 8, int(225 * min(1, (y - 1620) / 140))))
canvas.alpha_composite(dim)
centered(canvas, "كلُّ صفحةٍ… جناح", cairo(84, 900), 1690, (*CREAM, 255))
d = ImageDraw.Draw(canvas)
d.rectangle((CX - 34, 1812, CX + 34, 1816), fill=(*GOLD, 255))
centered(canvas, "صفحةٌ واحدة كل يوم تكفي لتطير", cairo(36, 600), 1830, (*CREAM, 205))

# 4) حبيبات خفيفة
rng = np.random.default_rng(3)
arr = np.array(canvas.convert("RGB")).astype(np.float32) + rng.normal(0, 6, (H, W, 1))
vy, vx = np.ogrid[:H, :W]
arr *= np.clip(1 - 0.3 * (((vx - W / 2) / (W * 0.7)) ** 2 + ((vy - H / 2) / (H * 0.7)) ** 2), 0.6, 1)[..., None]
Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save("poster.png")
print("saved", size)
