"""Promo 3x2 estilo tendedero: 3 jerseys colgadas sobre cielo azul.
usage: python3 promo_3x2_tendedero.py <carpeta_con_recortes_png>
Recortes: barca_golf.png, argentina.png, barca_tercera.png (hechos con cutout.py)."""
import sys, os, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import hf_ads

HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda n, s: ImageFont.truetype(os.path.join(HERE, "fonts", n), s)
SRC = sys.argv[1] if len(sys.argv) > 1 else "."
OUT = os.path.join(HERE, "out", "promo_3x2_tendedero")
os.makedirs(OUT, exist_ok=True)
W = H = 1080
RED = (230, 38, 46)


def sky():
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(96 + 70 * t), int(160 + 52 * t), int(226 + 22 * t)))
    clouds = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(clouds)
    for x, y, rx, ry in [(150, 640, 260, 60), (900, 700, 300, 70), (520, 760, 380, 60), (80, 300, 180, 40), (980, 330, 200, 45)]:
        cd.ellipse([x - rx, y - ry, x + rx, y + ry], fill=(255, 255, 255, 70))
    im.paste(clouds.filter(ImageFilter.GaussianBlur(40)), (0, 0), clouds.filter(ImageFilter.GaussianBlur(40)))
    return im.convert("RGBA")


def rope_y(x):
    return 505 + 28 * math.sin(math.pi * x / W)


def text_c(img, txt, font, y, fill, shadow=True):
    d = ImageDraw.Draw(img)
    w = d.textlength(txt, font=font)
    x = (W - w) / 2
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((x, y + 6), txt, font=font, fill=(10, 40, 90, 90))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d.text((x, y), txt, font=font, fill=fill)


def pin():
    p = Image.new("RGBA", (30, 78), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle([2, 0, 27, 77], 6, fill=(196, 150, 98), outline=(140, 98, 58), width=2)
    d.line([(15, 4), (15, 74)], fill=(150, 108, 66), width=2)
    d.rectangle([4, 30, 25, 38], fill=(170, 170, 175))
    return p


def hang(img, jersey, cx, w, rot):
    j = jersey.resize((w, int(jersey.height * w / jersey.width)), Image.LANCZOS)
    j = j.rotate(rot, resample=Image.BICUBIC, expand=True)
    top = int(rope_y(cx)) - 22
    x = int(cx - j.width / 2)
    a = j.split()[3]
    sh = Image.new("RGBA", j.size, (15, 50, 100, 0))
    sh.putalpha(a.point(lambda v: v * 0.22))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), (x + 6, top + 12))
    img.alpha_composite(j, (x, top))
    return x, top, j.width


def main():
    img = sky()
    text_c(img, "TENEMOS", F("Anton.ttf", 108), 26, (255, 255, 255))
    text_c(img, "3X2", F("Anton.ttf", 250), 128, RED)

    # cuerda
    d = ImageDraw.Draw(img)
    pts = [(x, rope_y(x)) for x in range(-10, W + 11, 6)]
    d.line(pts, fill=(150, 118, 78), width=7)
    d.line([(x, y - 2) for x, y in pts], fill=(196, 164, 118), width=2)

    files = ["barca_golf.png", "argentina.png", "barca_tercera.png"]
    js = [Image.open(os.path.join(SRC, f)).convert("RGBA") for f in files]
    for jersey, cx, rot in zip(js, [200, 540, 880], [3, -1.5, -3]):
        w = 330
        x, top, jw = hang(img, jersey, cx, w, rot)
        for px in (cx - w * 0.29, cx + w * 0.29):
            p = pin()
            img.alpha_composite(p, (int(px - 15), int(rope_y(px)) - 40))

    text_c(img, "Llevas 3 y pagas 2", F("Poppins-Bold.ttf", 78), 862, RED, shadow=False)
    sub = "Se aplica solo en el carrito · Envío gratis a todo México"
    text_c(img, sub, F("Poppins-Bold.ttf", 30), 970, (255, 255, 255))
    b = hf_ads.badge(104)
    img.alpha_composite(b, (W - b.width - 22, 18))

    out = os.path.join(OUT, "promo-3x2-tendedero.jpg")
    img.convert("RGB").save(out, quality=94)
    print(out)


if __name__ == "__main__":
    main()
