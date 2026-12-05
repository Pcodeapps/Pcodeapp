# ساخت آیکون و صفحهٔ شروع برنامه از روی logo.png
# این فایل را GitHub Actions خودش اجرا می‌کند؛ لازم نیست کاری با آن بکنید.
import glob, os, sys
from PIL import Image, ImageDraw

RES = sys.argv[1] if len(sys.argv) > 1 else "android/app/src/main/res"
BG = (21, 23, 36)  # #151724
logo = Image.open("logo.png").convert("RGB")
W = logo.width

def legacy(size):
    m = int(W * 0.09)                       # کمی بزرگ‌تر از لوگوی کامل
    return logo.crop((m, m, W - m, W - m)).resize((size, size), Image.LANCZOS)

def rounded(img, radius_ratio):
    s = img.width
    mask = Image.new("L", (s * 4, s * 4), 0)
    d = ImageDraw.Draw(mask)
    if radius_ratio >= 0.5:
        d.ellipse((0, 0, s * 4 - 1, s * 4 - 1), fill=255)
    else:
        d.rounded_rectangle((0, 0, s * 4 - 1, s * 4 - 1), radius=int(s * 4 * radius_ratio), fill=255)
    mask = mask.resize((s, s), Image.LANCZOS)
    out = img.convert("RGBA"); out.putalpha(mask)
    return out

dens = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
for name, k in dens.items():
    d = os.path.join(RES, "mipmap-" + name)
    os.makedirs(d, exist_ok=True)
    s = int(48 * k)
    rounded(legacy(s), 0.22).save(os.path.join(d, "ic_launcher.png"))
    rounded(legacy(s), 0.5).save(os.path.join(d, "ic_launcher_round.png"))
    f = int(108 * k)                          # آیکون تطبیقی اندروید ۸ به بالا
    logo.resize((f, f), Image.LANCZOS).save(os.path.join(d, "ic_launcher_foreground.png"))

vals = os.path.join(RES, "values")
os.makedirs(vals, exist_ok=True)
with open(os.path.join(vals, "ic_launcher_background.xml"), "w") as fh:
    fh.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
             '    <color name="ic_launcher_background">#151724</color>\n</resources>\n')

# صفحهٔ شروع
for p in glob.glob(os.path.join(RES, "drawable*", "splash.png")):
    w, h = Image.open(p).size
    canvas = Image.new("RGB", (w, h), BG)
    s = int(min(w, h) * 0.45)
    canvas.paste(logo.resize((s, s), Image.LANCZOS), ((w - s) // 2, (h - s) // 2))
    canvas.save(p)

print("icons done")
