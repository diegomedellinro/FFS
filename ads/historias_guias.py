"""4 historias de guía (1080x1920): tallas de jersey, jugador vs aficionado, tallas de tacos y métodos de pago.
Uso: python3 historias_guias.py
Datos: página size-guide, faq y how-to-buy de la tienda. Tacos: tablas US -> CM de Nike y adidas (de 6 US en adelante son iguales).
"""
import os
from PIL import Image, ImageDraw
import generar_ads as g
from generar_ads import put, text
from hf_ads import badge
from chat_doctor import emoji
from buenfin_logo import shadow
from buenfin_2da50 import bg, red, white, pill, RED, GREY, WHITE
from guia_versiones import shirt, FAN, PLAYER

OUT = g.HERE + "out/historias_guias/"
W, H = 1080, 1920
MID = W / 2
MB = "MontB.ttf"


def caja(c, x0, y0, x1, y1, fill=(18, 18, 21, 240), line=(80, 22, 26, 255), r=30):
    lay = Image.new("RGBA", c.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([x0, y0, x1, y1], r, fill=fill, outline=line, width=2)
    c.alpha_composite(lay)


def tit(c, chico, a, b, px=150):
    put(c, badge(130), MID, 190)
    put(c, white(chico, 46, 0.05, MB), MID, 325)
    put(c, white(a, px, 0.02), MID, 450)
    put(c, red(b, px, 0.02), MID, 450 + px * 1.08)


def tallas():
    c = bg(W, H)
    tit(c, "GUÍA DE TALLAS", "¿CUÁL ES TU", "TALLA?")
    xs = (145, 385, 650, 905)
    y0 = 785
    for x, s in zip(xs, ("TALLA", "ESTATURA", "PESO", "PECHO*")):
        put(c, text(s, MB, 30, GREY, 0.06), x, y0 - 45)
    for i, (t, e, p, q) in enumerate((("S", "1.50 - 1.70 m", "50 - 65 kg", "48 - 50 cm"), ("M", "1.65 - 1.75 m", "60 - 70 kg", "50 - 52 cm"),
                                      ("L", "1.70 - 1.80 m", "70 - 80 kg", "52 - 55 cm"), ("XL", "1.75 - 1.85 m", "75 - 85 kg", "55 - 57 cm"),
                                      ("2XL", "1.80 - 1.90+ m", "85 - 110 kg", "57 - 60 cm"))):
        y = y0 + 50 + i * 119
        caja(c, 60, y - 53, W - 60, y + 53, r=24)
        caja(c, 60, y - 53, 230, y + 53, fill=RED + (255,), line=RED + (255,), r=24)
        put(c, text(t, "Anton.ttf", 66, WHITE, 0.01), xs[0], y)
        for x, s in zip(xs[1:], (e, p, q)):
            put(c, text(s, MB, 34, WHITE, 0), x, y)
    put(c, text("*De axila a axila, con la jersey extendida. Puede variar 1 o 2 cm.", MB, 26, GREY, 0), MID, 1405)
    put(c, white("¿ENTRE DOS TALLAS? ELIGE LA MÁS GRANDE", 38, 0.02, MB), MID, 1490)
    put(c, white("VERSIÓN JUGADOR: PIDE UNA TALLA MÁS", 38, 0.02, MB, RED), MID, 1555)
    put(c, pill("¿3XL O 4XL? ESCRÍBENOS", 54), MID, 1665)
    return c


def versiones():
    c = bg(W, H)
    tit(c, "¿CUÁL TE CONVIENE?", "AFICIONADO", "O JUGADOR")
    for x, pts, nom, corte, lines, tip in (
            (290, FAN, "AFICIONADO", "HOLGADA", ("Escudo bordado", "Para diario", "y la tribuna"), "TU TALLA DE SIEMPRE"),
            (790, PLAYER, "JUGADOR", "PEGADA AL CUERPO", ("Escudo aplicado", "Tela ligera,", "como en la cancha"), "PIDE UNA TALLA MÁS")):
        j = nom == "JUGADOR"
        caja(c, x - 235, 710, x + 235, 1530, line=(RED if j else (110, 110, 118)) + (255,))
        shirt(c, x, 895, 300, pts, 1.0, 0.0, RED if j else WHITE)
        d = ImageDraw.Draw(c)                      # flechas: hacia afuera = holgada, hacia adentro = pegada
        for sg in (-1, 1):
            a, b = (150, 112) if j else (60, 98)
            X = x + sg * b
            k = -sg if j else sg
            d.line([(x + sg * a, 960), (X, 960)], fill=WHITE + (255,), width=7)
            d.polygon([(X + k * 16, 960), (X - k * 6, 945), (X - k * 6, 975)], fill=WHITE + (255,))
        put(c, white(nom, 72, 0.02, "Anton.ttf", RED if j else WHITE), x, 1130)
        put(c, text(corte, MB, 34, WHITE, 0.03), x, 1205)
        for i, s in enumerate(lines):
            put(c, text(s, MB, 32, (205, 205, 210), 0), x, 1275 + i * 46 + (14 if i else 0))
        put(c, pill(tip, 40, bg_=RED if j else (62, 62, 70)), x, 1465)
    put(c, white("¿ERES M? EN JUGADOR PIDE L", 48, 0.02, MB), MID, 1600)
    put(c, pill("¿DUDAS? RESPONDE ESTA HISTORIA", 48), MID, 1690)
    return c


def tacos():
    c = bg(W, H)
    tit(c, "GUÍA DE TALLAS", "¿QUÉ TALLA PIDO", "EN TACOS?", 128)
    im = Image.open(g.SRC + "cleats/predator_corte.png").convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    im.thumbnail((400, 255), Image.LANCZOS)
    put(c, shadow(im, 0.6, 14), MID, 800)
    t = [("5", "23"), ("5.5", "23.5"), ("6", "24"), ("6.5", "24.5"), ("7", "25"), ("7.5", "25.5"),
         ("8", "26"), ("8.5", "26.5"), ("9", "27"), ("9.5", "27.5"), ("10", "28"), ("10.5", "28.5"), ("11", "29")]
    for col, x in enumerate((205, 540, 875)):
        put(c, text("US", MB, 30, GREY, 0.06), x - 75, 985)
        put(c, text("CM (MX)", MB, 30, GREY, 0.03), x + 70, 985)
    pos = [(k // 5, k % 5) for k in range(13)]
    for (a, b), (col, f) in zip(t, pos):
        x, y = (205, 540, 875)[col], 1060 + f * 92
        caja(c, x - 150, y - 39, x + 150, y + 39, r=20)
        caja(c, x - 150, y - 39, x - 10, y + 39, fill=RED + (255,), line=RED + (255,), r=20)
        put(c, text(a, "Anton.ttf", 48, WHITE, 0.01), x - 80, y)
        put(c, text(b, "Anton.ttf", 48, WHITE, 0.01), x + 72, y)
    put(c, text("En Nike:", MB, 28, GREY, 0), 875, 1332)
    put(c, text("5 = 23.5 y 5.5 = 24", MB, 28, GREY, 0), 875, 1372)
    put(c, text("Tallas de hombre", MB, 28, GREY, 0), 875, 1430)
    put(c, white("BUSCA EL \"CM\" EN LA ETIQUETA", 42, 0.02, MB), MID, 1535)
    put(c, white("DE LOS TACOS QUE YA USAS", 42, 0.02, MB), MID, 1590)
    put(c, pill("¿DUDAS? MÁNDANOS FOTO DE TU ETIQUETA", 44), MID, 1690)
    return c


def pagos():
    c = bg(W, H)
    tit(c, "TÚ ELIGES", "¿CÓMO PUEDO", "PAGAR?")
    for i, (ico, a, b) in enumerate((("💳", "TARJETA", "Visa y Mastercard, en la página"),
                                     ("📱", "APPLE PAY Y GOOGLE PAY", "En segundos desde tu celular"),
                                     ("💸", "MERCADO PAGO", "Con tu cuenta, en la página"),
                                     ("🏦", "TRANSFERENCIA", "Te mandamos los datos por mensaje"),
                                     ("🏪", "DEPÓSITO EN OXXO", "En efectivo; mándanos tu comprobante"))):
        y = 790 + i * 152
        caja(c, 60, y - 69, W - 60, y + 69)
        ImageDraw.Draw(c).ellipse([92, y - 52, 196, y + 52], fill=RED + (255,))
        put(c, emoji(ico, 62), 144, y)
        n, s = text(a, "Anton.ttf", 56, WHITE, 0.01), text(b, MB, 32, (205, 205, 210), 0)
        c.alpha_composite(n, (240, int(y - 24 - n.height / 2)))
        c.alpha_composite(s, (240, int(y + 40 - s.height / 2)))
    put(c, white("SOLO MANDAMOS DATOS DE PAGO DESDE", 36, 0.02, MB), MID, 1506)
    put(c, white("WHATSAPP 55 1294 1852 O INSTAGRAM @FOOTFSHOP", 31, 0.01, MB), MID, 1560)
    put(c, pill("FOOTBALLFRENZYSHOP.STORE", 56), MID, 1665)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n, f in (("1-tallas-jersey", tallas), ("2-aficionado-o-jugador", versiones), ("3-tallas-tacos", tacos), ("4-metodos-de-pago", pagos)):
        f().convert("RGB").save(OUT + n + ".jpg", quality=94, subsampling=0)
        print(n)
