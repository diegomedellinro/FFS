"""Historia de la garantía (1080x1920): 30 días, igual por mensaje que en la página web.
Uso: python3 historia_garantia.py
Datos: política de reembolso y de envío de la tienda. "Si no te llega: otra o tu dinero" lo ofrece el dueño por mensaje (30 dic 2026).
"""
import os
from PIL import ImageDraw
import generar_ads as g
from generar_ads import put, text
from hf_ads import badge
from chat_doctor import emoji
from buenfin_2da50 import bg, red, white, pill, RED, GREY, WHITE
from historias_guias import caja, W, H, MID, MB

OUT = g.HERE + "out/historias_guias/"


def garantia():
    c = bg(W, H)
    put(c, badge(130), MID, 175)
    put(c, white("COMPRA CON CONFIANZA", 46, 0.05, MB), MID, 300)
    put(c, white("30 DÍAS DE", 140, 0.02), MID, 412)
    put(c, red("GARANTÍA", 150, 0.02), MID, 592)
    for i, (ico, a, b) in enumerate((("🚚", "TU PEDIDO LLEVA RASTREO", "Te mandamos tu número de guía"),
                                     ("📦", "¿NO TE LLEGA?", "Te enviamos otra o te devolvemos tu dinero"),
                                     ("✅", "¿LLEGA DAÑADA O EQUIVOCADA?", "Te la cambiamos sin costo"),
                                     ("📏", "¿QUIERES OTRA TALLA?", "La cambias; tú pagas solo el envío de regreso"))):
        y = 795 + i * 158
        caja(c, 60, y - 71, W - 60, y + 71)
        ImageDraw.Draw(c).ellipse([88, y - 52, 192, y + 52], fill=RED + (255,))
        put(c, emoji(ico, 60), 140, y)
        n, s = text(a, "Anton.ttf", 54, WHITE, 0.01), text(b, MB, 31, (212, 212, 217), 0)
        c.alpha_composite(n, (226, int(y - 25 - n.height / 2)))
        c.alpha_composite(s, (226, int(y + 40 - s.height / 2)))
    put(c, white("VALE IGUAL SI PIDES", 40, 0.03, MB), MID, 1398)
    put(c, pill("POR MENSAJE O EN LA PÁGINA WEB", 60), MID, 1492)
    for k, s in enumerate(("Cambios: sin usar, sin lavar y con etiquetas.", "Con nombre y número: solo por defecto o error de impresión.")):
        put(c, text(s, MB, 28, GREY, 0), MID, 1590 + k * 38)
    put(c, white("FOOTBALLFRENZYSHOP.STORE", 42, 0.04, MB), MID, 1700)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    garantia().convert("RGB").save(OUT + "5-garantia.jpg", quality=94, subsampling=0)
