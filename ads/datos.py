"""Serie "Datos de jerseys" con Frenzy (técnica de abrir y cerrar loops).

  travis    - #2: Clásico del 11 may 2025: el logo Cactus Jack de Travis Scott reemplazó al de Spotify; el Madrid
              iba 0-2 y el Barça ganó 4-3 con Travis en el estadio; edición limitada de 1,899 playeras (el Barça
              nació en 1899). Jersey: Retro FC Barcelona 2000/01 x Travis Scott Esqueleto, $800 (Shopify).
              Fuentes: newsroom.spotify.com 2025-05-02, fcbarcelona.com (noticias 4257581 y 4263015), ESPN.
  napoli100 - #4: el escudo del centenario del Napoli (local 26/27) junta el Corsiero del Sole (caballo, primer emblema
              del club, 1926), el 100 con los ceros en forma de infinito y el logo actual (armani.com/en/ea7/experience/
              ea7-for-napoli, footyheadlines.com). Lo del burro ("ciuccio") por perder tanto es la version popular, por
              eso se dice "cuentan que" (avvenire.it, eroicafenice.com). Jersey Napoli Local 26/27, $800 (Shopify).
              Solo voz: el video se arma en kinetic.py.
  mu0708    - #3: Cristiano 2008 ganó el B.O.A.T. (Ballon d'Or Of All Time), votación de aficionados organizada por
              France Football en 2026 por los 70 años del premio (no es un trofeo oficial); Messi 2012 quedó segundo.
              42 goles en 2007/08, Premier, Champions y Bota de Oro. Jersey: Retro Man Utd 07/08 Local Champions
              Manga Larga, $800 (Shopify). Fuentes: ballondor.com/news/posts/boat-..., worldsoccertalk.com.
  barca0809 - #1: el Barça 08/09 ganó Liga, Copa y Champions (primer triplete de un equipo español) y en 2009 ganó
              los 6 títulos que jugó (Liga, Copa, Champions, Supercopa de España, Supercopa de Europa y Mundial de
              Clubes): el primer equipo en lograrlo. Jersey: Retro FC Barcelona 08/09 Local, $800 (Shopify).

Escenas: Frenzy en pantalla completa (gancho y cierre) o gráfico de marca con Frenzy en recuadro, siempre hablando.
Uso:  vc/bin/python datos.py --voz barca0809   (genera la voz de Frenzy, Chatterbox sin referencia)
      python3 datos.py barca0809               (arma el video con labios sincronizados)
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
OUT = HERE + "out/datos/"
VOZ = os.environ.get("FRENZY_VOZ", "/tmp/claude-0/s/663685939626/scratchpad/fz/datos/")
GOLD = (233, 190, 72)

# (modo, pose, voz, subtítulo, gráfico)   modo: "full" = Frenzy completo, "pip" = gráfico + Frenzy en recuadro
EPIS = {
    # Prueba del estilo "póster en movimiento" (video en poster.py). 3x2 automático hasta el 25 ene 2027.
    # Reto de pausar (video en pausa.py): la jersey solo sale completa 5 de 500 cuadros = 1 %
    "pausa": [
        ("full", "sorpresa", "Solo el uno por ciento lo pausa en el momento exacto.", "", ""),
        ("full", "saluda", "Nivel uno. ¡Pausa cuando la jersey esté completa!", "", ""),
        ("full", "guino", "Nivel dos. ¡Ahora va más rápido!", "", ""),
        ("full", "sorpresa", "Nivel tres. ¡Este es para leyendas!", "", ""),
        ("full", "piensa", "¿En qué nivel te quedaste? ¡Comenta!", "", ""),
    ],
    "poster3x2": [
        ("full", "saluda", "Una, es para ti.", "", ""),
        ("full", "guino", "Otra, para tu papá.", "", ""),
        ("full", "piensa", "¿Y la tercera?", "", ""),
        ("full", "sorpresa", "¡La tercera es gratis!", "", ""),
        ("full", "saluda", "Llevas tres, y pagas dos.", "", ""),
    ],
    # Anuncio pagado (video en pauta3x2.py). 3x2 y 5x3 automaticos en Shopify hasta el 25 ene 2027; todas las jerseys a $800:
    # 3 = $1,600 ($533 c/u). Envio gratis a Mexico. En pauta se dice "toca el boton", no "link en mi perfil".
    "pauta3x2": [
        ("full", "sorpresa", "¡Pagué dos jerseys, y me llevé tres!", "", ""),
        ("full", "piensa", "¿Cómo? Yo solo quería la del Madrid.", "", ""),
        ("full", "sorpresa", "Pero luego vi la de Argentina, ¡y también la quise!", "", ""),
        ("full", "guino", "¿Y la tercera? Es la que traigo puesta. ¡Y me salió gratis!", "", ""),
        ("full", "saluda", "Las tres, por mil seiscientos pesos.", "", ""),
        ("full", "piensa", "¿Y el envío? ¡También es gratis, a todo México!", "", ""),
        ("full", "sorpresa", "¿Quieres más? ¡Llevas cinco, y pagas tres!", "", ""),
        ("full", "saluda", "Toca el botón, y escoge las tuyas. El descuento se aplica solo.", "", ""),
    ],
    # Video de Navidad (no es Dato): 3x2 y 5x3 activos en Shopify hasta el 25 ene 2027; envio gratis a Mexico y 33 paises
    "navidad": [
        ("full", "sorpresa", "¿Otra vez te regalaron calcetines en Navidad?", "", ""),
        ("full", "saluda", "¡Tranquilo! Feliz Navidad, futbolero.", "", ""),
        ("full", "piensa", "¿Y la jersey? Esa te la regalas tú.", "", ""),
        ("full", "guino", "Porque llevas tres, y pagas dos.", "", ""),
        ("full", "sorpresa", "¿Quieres más? ¡Llevas cinco, y pagas tres!", "", ""),
        ("full", "saluda", "Y el envío es gratis, a México y a más de treinta países.", "", ""),
        ("full", "guino", "Mándale este video al que siempre regala calcetines.", "", ""),
        ("full", "saluda", "¡Feliz Navidad! El link está en mi perfil.", "", ""),
    ],
    # Unboxing de la despedida de Messi (video en messi.py). Argentina 3-0 Benín, 6 oct 2026, su último partido con la
    # selección; su logo reemplaza al de Adidas en el pecho y el Sol de Mayo va por delante y por detrás
    # (footyheadlines.com/0528099452, soccerbible.com 25 sep 2026). Nuca y corte ajustado: foto y ficha de la tienda.
    "messi": [
        ("full", "sorpresa", "¡Adidas quitó su logo del pecho, por un solo jugador!", "", ""),
        ("full", "piensa", "¿Quién? Messi. Es la última jersey que usó con Argentina.", "", ""),
        ("full", "guino", "¿Y qué pusieron ahí? ¡El logo de Leo!", "", ""),
        ("full", "saluda", "El sol de mayo la cubre, por delante y por detrás.", "", ""),
        ("full", "sorpresa", "¿Y atrás? Messi y el diez, con su tipografía oficial.", "", ""),
        ("full", "piensa", "Pero casi nadie ve esto. Atrás del cuello dice: Argentina, diez, Messi.", "", ""),
        ("full", "guino", "Y es la versión jugador: corte ajustado, como en la cancha.", "", ""),
        ("full", "saluda", "¿La quieres? El link está en mi perfil.", "", ""),
    ],
    # Barcelona visitante 26/27 x Kobe (video en kobe.py). Logo de Kobe en lugar del de Nike, textura de piel de serpiente
    # por la mamba negra, escudo tornasol, degradado a morado y la frase "Leave the game better than you found it" dentro
    # del cuello: fcbarcelona.com/en/news/4542918, about.nike.com (24 jul 2026), si.com.
    "kobe": [
        ("full", "sorpresa", "¡Hay un mensaje de Kobe Bryant escondido en mi jersey!", "", ""),
        ("full", "piensa", "¿Dónde? Espérate, primero mira el pecho.", "", ""),
        ("full", "guino", "El logo de Kobe está en lugar del de Nike.", "", ""),
        ("full", "saluda", "¿Y la tela? Parece piel de serpiente, como el apodo de Kobe.", "", ""),
        ("full", "sorpresa", "¡Y el escudo cambia de color con la luz!", "", ""),
        ("full", "piensa", "¿Y el mensaje? Está escondido adentro del cuello.", "", ""),
        ("full", "saluda", "Dice: deja el juego mejor de como lo encontraste.", "", ""),
        ("full", "guino", "¿La quieres? El link está en mi perfil.", "", ""),
    ],
    # Real Madrid local 26/27 (video en madrid.py). Dibujos inspirados en los diamantes y perlas de la corona del escudo y lema
    # "Nuestra identidad es la elegancia": adidas citado por eldebate.com (3 jun 2026), si.com, footyheadlines.com.
    "madrid": [
        ("full", "sorpresa", "¡Hay diamantes escondidos en la jersey del Madrid!", "", ""),
        ("full", "piensa", "¿Dónde? Espérate, primero mira el escudo.", "", ""),
        ("full", "guino", "¿Ves la corona? Tiene diamantes y perlas.", "", ""),
        ("full", "sorpresa", "¡Y de ahí sacaron los dibujos de la tela!", "", ""),
        ("full", "piensa", "¿No los ves? Acércate al cuello verde.", "", ""),
        ("full", "saluda", "Y también están en las mangas.", "", ""),
        ("full", "guino", "Por eso su lema es: nuestra identidad es la elegancia.", "", ""),
        ("full", "saluda", "¿La quieres? El link está en mi perfil.", "", ""),
    ],
    # #5: final del Clausura 2013, America-Cruz Azul (26 may 2013, Azteca). Ida 0-1 y vuelta: 0-2 global, Molina expulsado al
    # 14', Mosquera 88-89', remate de cabeza del portero Moises Munoz al 90+3 (se desvio en Alejandro Castro: unos lo dan como
    # autogol, por eso se dice "la remato"), penales 4-2. Jersey Retro America 12/13 Local Chucho Benitez con el parche de la
    # final, $800 (Shopify). Fuentes: espn 366208, concacaf.com, mediotiempo.com, record.com.mx, es.wikipedia. Video: america.py.
    "america1213": [
        ("full", "sorpresa", "¿Un portero metiendo gol, en una final? ¡Sí pasó!", "", ""),
        ("full", "piensa", "¿Dónde? América contra Cruz Azul, en el año dos mil trece.", "", ""),
        ("full", "sorpresa", "América perdía dos a cero, y con un jugador menos.", "", ""),
        ("full", "guino", "¿Y se rindió? No. Al ochenta y nueve, metió el primero.", "", ""),
        ("full", "sorpresa", "¿Y el empate? ¡Subió el portero, y la remató de cabeza!", "", ""),
        ("full", "saluda", "¿Y quién ganó? ¡América, en penales!", "", ""),
        ("full", "guino", "Y esta jersey trae el parche de esa final.", "", ""),
        ("full", "saluda", "¿La quieres? El link está en mi perfil.", "", ""),
    ],
    # Las 3 del Real Madrid 26/27 sobre un video del dueño (tres_madrid.py). Tercera rosa: grafico inspirado en la artesania
    # latina (soccerbible.com, 12 ago 2026). Local blanca: diamantes y perlas de la corona en cuello y puños (footyheadlines.com).
    # Visitante verde: iniciales del club en la tela (si.com, 23 jul 2026; se lee RMCF en la foto de la tienda). $800 c/u,
    # nombre y numero opcional sin cargo en la ficha (22 dic 2026). Se dice "dorsal", no "dorsal oficial".
    "tresmadrid": [
        ("full", "sorpresa", "¡Las tres jerseys del Madrid esconden algo!", "", ""),
        ("full", "piensa", "¿Qué? Mira la rosa: su dibujo se inspira en la artesanía latina.", "", ""),
        ("full", "guino", "¿Y la blanca? En el cuello trae los diamantes de la corona.", "", ""),
        ("full", "sorpresa", "¿Y la verde? ¡Tiene las iniciales del club, escondidas en la tela!", "", ""),
        ("full", "piensa", "¿No sabes cuál elegir? Llévate las tres, y paga dos.", "", ""),
        ("full", "guino", "Y ponle el dorsal de tu jugador, ¡sin costo!", "", ""),
        ("full", "saluda", "¿Cuál te gusta más? El link está en mi perfil.", "", ""),
    ],
    "barca0809": [
        ("full", "sorpresa", "Este equipo ganó todo lo que jugó en un año.", "ganó TODO en un año", "hook"),
        ("pip", "piensa", "¿Quién? El Barcelona de dos mil nueve, con esta jersey.", "el Barça 08/09", "reveal"),
        ("pip", "saluda", "Primero ganó Liga, Copa y Champions. El primer triplete de un equipo español.",
         "el primer triplete español", "treble"),
        ("pip", "sorpresa", "Pero no paró ahí: también ganó las dos Supercopas y el Mundial de Clubes.",
         "y no paró ahí…", "six"),
        ("pip", "guino", "Seis de seis. Ningún equipo lo había hecho antes.", "6 de 6", "sixofsix"),
        ("full", "guino", "¿La tendrías? El link está en mi perfil.", "", "cta"),
    ],
    "travis": [
        ("full", "sorpresa", "Un rapero se metió a la camiseta del Barça en pleno Clásico.", "un rapero en el Clásico",
         "hook"),
        ("pip", "piensa", "¿Quién? Travis Scott. En mayo de dos mil veinticinco, su logo Cactus Jack reemplazó al de Spotify.",
         "Travis Scott × Barça", "cactus"),
        ("pip", "sorpresa", "¿Y el partido? El Madrid iba ganando dos a cero...", "el Madrid ganaba 2-0…", "score02"),
        ("pip", "saluda", "Y el Barça le dio la vuelta: cuatro a tres. Con Travis en el estadio.", "remontada 4-3",
         "score43"),
        ("pip", "guino", "Sacaron mil ochocientas noventa y nueve playeras. ¿Por qué ese número? Es el año en que nació el Barça.",
         "1,899 playeras = 1899", "units"),
        ("pip", "saluda", "Y nosotros la tenemos en versión retro, la dos mil, dos mil uno.", "retro 2000/01 × Travis Scott",
         "reveal"),
        ("full", "guino", "¿La tendrías? El link está en mi perfil.", "", "cta"),
    ],
    "napoli100": [
        ("full", "sorpresa", "¡Esta jersey esconde dos secretos en el escudo!", "", "hook"),
        ("full", "piensa", "¿El primero? Mira el cien: los ceros forman un infinito.", "", "cien"),
        ("full", "saluda", "¿Por qué? Porque el Napoli cumplió cien años.", "", "anios"),
        ("full", "piensa", "¿Y el segundo? Arriba hay un caballo escondido.", "", "caballo"),
        ("full", "sorpresa", "Era su primer símbolo. Pero cuentan que perdían tanto, que la gente les puso un burro.",
         "", "burro"),
        ("full", "guino", "¡Y cien años después, el caballo regresó!", "", "regreso"),
        ("full", "guino", "¿La tendrías? El link está en mi perfil.", "", "cta"),
    ],
    "mu0708": [
        ("full", "sorpresa", "Los aficionados ya votaron por el mejor Balón de Oro de la historia.",
         "¿el mejor Balón de Oro?", "hook"),
        ("pip", "piensa", "¿Quién ganó? Una pista: Messi quedó en segundo lugar.", "¿quién ganó?", "rank"),
        ("pip", "sorpresa", "Ganó Cristiano, el de dos mil ocho. Y fue con esta jersey.", "Cristiano 2008", "reveal"),
        ("pip", "piensa", "¿Qué hizo ese año? Metió cuarenta y dos goles, ¡y jugaba de extremo!", "¿qué hizo ese año?",
         "goals"),
        ("pip", "saluda", "Y además ganó la Premier, la Champions y la Bota de Oro.", "y además…", "titles"),
        ("pip", "guino", "Por eso la afición lo eligió como el Balón de Oro de todos los tiempos.",
         "el B.O.A.T.", "boat"),
        ("full", "guino", "¿La tendrías? El link está en mi perfil.", "", "cta"),
    ],
}

# jersey (foto de la tienda), número del episodio, pastilla con el nombre, precio en Shopify
META = {
    "barca0809": ("fcb_0809_home.png", 1, "FC BARCELONA 08/09", 800),
    "travis": ("travis_skel_v2.png", 2, "BARÇA 2000/01 × TRAVIS SCOTT", 800),
    "mu0708": ("mu0708_moscu.png", 3, "MAN UTD 07/08 · FINAL DE MOSCÚ", 800),
}


def gen_voz(name, only=None):
    """Genera varias tomas por frase, se queda con la que Whisper entiende mejor y corta el ruido del final."""
    import difflib
    import re
    import unicodedata
    import torch
    import torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    from faster_whisper import WhisperModel
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    wh = WhisperModel("small", device="cpu", compute_type="int8")

    def norm(x):
        x = unicodedata.normalize("NFD", x.lower()).encode("ascii", "ignore").decode()
        for a, b in (("cuarenta y dos", "42"), ("mil seiscientos", "1600"), ("dos mil ocho", "2008"), ("dos mil trece", "2013"), ("ochenta y nueve", "89"),
                     ("cero", "0"), ("cien", "100")):
            x = x.replace(a, b)
        num = {"dos": "2", "tres": "3", "cinco": "5", "diez": "10", "treinta": "30"}
        return [num.get(w, w) for w in re.sub(r"[^a-z0-9 ]", "", x).split()]

    os.makedirs(VOZ + name, exist_ok=True)
    for i, sc in enumerate(EPIS[name]):
        if only and i not in only:
            continue
        want, best = norm(sc[2]), None
        for seed in (7, 3, 11, 21):
            torch.manual_seed(seed)
            w = m.generate(sc[2], language_id="es", exaggeration=1.3, cfg_weight=0.3)
            a = ta.functional.resample(w, m.sr, 16000).squeeze(0).numpy()
            ws = [x for s in wh.transcribe(a, language="es", word_timestamps=True)[0] for x in s.words]
            got = [(norm(x.word) or [""])[0] for x in ws]
            last = [k for k, g in enumerate(got) if difflib.SequenceMatcher(None, g, want[-1]).ratio() > 0.7]
            if not last:
                continue
            k = last[-1]
            r = difflib.SequenceMatcher(None, " ".join(got[:k + 1]), " ".join(want)).ratio()
            if best is None or r > best[0]:
                n = int((ws[k].end + 0.18) * m.sr)
                cutw = w[:, :n].clone()
                f = min(int(0.08 * m.sr), cutw.shape[1])
                cutw[:, -f:] *= torch.linspace(1, 0, f)
                best = (r, cutw, " ".join(x.word.strip() for x in ws[:k + 1]))
            if r > 0.97:
                break
        assert best, f"ninguna toma se entendió: {sc[2]}"
        ta.save(f"{VOZ}{name}/l{i}.wav", best[1], m.sr)
        print("ok", i, round(best[0], 2), round(best[1].shape[1] / m.sr, 2), best[2], flush=True)


# ------------------------------------------------------------------ video
def build(name, hoja=None):
    """hoja: ruta de una imagen; en vez del video saca un cuadro del final de cada escena (revisión rápida)."""
    import numpy as np
    import frenzy as fz
    from generar_ads import put, ease
    from buenfin_2da50 import white, pill, RED
    from buenfin_logo import jersey
    from tiktok_serie import W, H, bg, cap, big, pixelate, glow_under

    fr = fz.Frenzy()
    B = bg()
    jf, num, pname, price = META[name]
    J = jersey(jf, 760, 0)
    Js = jersey(jf, 520, 0)
    fps, gap = 30, 0.3

    def chip(txt, w=440, h=92, on=True):
        im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], 40, fill=(28, 28, 34, 255),
                                             outline=(GOLD if on else RED) + (255,), width=6)
        im = im.resize((w, h), Image.LANCZOS)
        put(im, white(txt, 44, 0.03, "Anton.ttf"), w / 2, h / 2)
        return im

    TRE = [chip("LIGA"), chip("COPA DEL REY"), chip("CHAMPIONS")]
    SIX = TRE + [chip("SUPERCOPA DE ESPAÑA"), chip("SUPERCOPA DE EUROPA"), chip("MUNDIAL DE CLUBES")]
    tag = pill(f"DATOS DE JERSEYS #{num}", 54)
    t66 = white("6 DE 6", 260, 0.03, "Anton.ttf", GOLD)
    n1 = white("PRIMER TRIPLETE ESPAÑOL", 64, 0.02, "Anton.ttf", GOLD)
    nadie = white("NADIE LO HABÍA LOGRADO", 70, 0.02, "Anton.ttf")
    pl = pill(pname, 50 if len(pname) > 22 else 56)
    pr = pill(f"${price} · ENVÍO GRATIS", 56)
    spo = white("SPOTIFY", 150, 0.03, "Anton.ttf", (120, 120, 128))
    cj = white("CACTUS JACK", 170, 0.03, "Anton.ttf", GOLD)
    cla = pill("EL CLÁSICO · 11 MAYO 2025", 52)
    team = {"B": white("BARÇA", 90, 0.03, "Anton.ttf"), "R": white("MADRID", 90, 0.03, "Anton.ttf")}

    def score(b, r, big_=230):
        return white(f"{b}  -  {r}", big_, 0.03, "Anton.ttf", GOLD)
    S02, S43 = score(0, 2), score(4, 3)
    u1899 = white("1,899", 250, 0.03, "Anton.ttf", GOLD)
    upl = white("PLAYERAS EDICIÓN LIMITADA", 64, 0.02, "Anton.ttf")
    fund = pill("1899 · AÑO EN QUE NACIÓ EL BARÇA", 50)
    q = white("¿LA TENDRÍAS?", 120, 0.03, "Anton.ttf")
    lk = cap("link en el perfil")
    boat = white("B.O.A.T.", 250, 0.03, "Anton.ttf", GOLD)
    bsub = white("BALLON D'OR OF ALL TIME", 70, 0.02, "Anton.ttf")
    bvote = pill("VOTACIÓN DE AFICIONADOS · 2026", 50)
    r1, r2 = chip("1.  ¿?", 760, 130), chip("2.  MESSI 2012", 760, 130, on=False)
    gol = white("GOLES", 110, 0.04, "Anton.ttf")
    gsub = pill("TEMPORADA 2007/08", 52)
    NUM = {i: white(str(i), 420, 0.0, "Anton.ttf", GOLD) for i in range(43)}
    TIT = [chip("PREMIER LEAGUE", 700, 112), chip("CHAMPIONS LEAGUE", 700, 112), chip("BOTA DE ORO", 700, 112)]

    def graphic(kind, c, lt):
        if kind == "reveal":
            glow_under(c, W / 2, 820)
            cells = int(16 + 500 * ease(lt, 0.2, 0.6) ** 2)
            put(c, J if cells > 380 else pixelate(J, cells), W / 2, 820, scale=0.97 + 0.03 * ease(lt, 0, 2))
            put(c, pl, W / 2, 1250, alpha=ease(lt, 0.7, 0.2))
        elif kind == "treble":
            put(c, Js, W / 2 - 210, 900, scale=0.75)
            for i, ch in enumerate(TRE):
                put(c, ch, W / 2 + 230, 720 + i * 130, alpha=ease(lt, 0.4 + 0.7 * i, 0.15))
            put(c, n1, W / 2, 1180, alpha=ease(lt, 2.6, 0.2))
        elif kind == "six":
            for i, ch in enumerate(SIX):
                x = W / 2 - 235 + (i // 3) * 470
                put(c, ch, x, 640 + (i % 3) * 130, alpha=1.0 if i < 3 else ease(lt, 0.9 + 0.55 * (i - 3), 0.15))
            put(c, Js, W / 2, 1230, scale=0.62)
        elif kind == "cactus":
            glow_under(c, W / 2, 800, 520, GOLD, 70)
            put(c, spo, W / 2, 640)
            if lt > 1.2:  # tachado
                x = 560 * ease(lt, 1.2, 0.3)
                ImageDraw.Draw(c).line([(W / 2 - 280, 640), (W / 2 - 280 + x, 640)], fill=RED + (255,), width=16)
            put(c, cj, W / 2, 860, alpha=ease(lt, 1.8, 0.2), scale=1.2 - 0.2 * ease(lt, 1.8, 0.3))
            put(c, cla, W / 2, 1060, alpha=ease(lt, 2.6, 0.2))
        elif kind in ("score02", "score43"):
            put(c, team["B"], W / 2 - 230, 600)
            put(c, team["R"], W / 2 + 230, 600)
            if kind == "score02":
                put(c, S02, W / 2, 820, alpha=ease(lt, 0.3, 0.2))
            else:
                glow_under(c, W / 2, 820, 480, GOLD, 70)
                put(c, S43, W / 2, 820, scale=1.25 - 0.25 * ease(lt, 0, 0.3))
                put(c, pill("REMONTADA", 56), W / 2, 1020, alpha=ease(lt, 1.2, 0.2))
            put(c, Js, W / 2 - 180, 1300, scale=0.5)
        elif kind == "units":
            glow_under(c, W / 2, 760, 520, GOLD, 70)
            put(c, u1899, W / 2, 700, scale=1.2 - 0.2 * ease(lt, 0, 0.3))
            put(c, upl, W / 2, 900, alpha=ease(lt, 0.5, 0.2))
            put(c, fund, W / 2, 1060, alpha=ease(lt, 3.0, 0.2))
            put(c, Js, W / 2 - 180, 1330, scale=0.45)
        elif kind == "rank":
            glow_under(c, W / 2, 780, 520, GOLD, 70)
            put(c, r2, W / 2, 900, alpha=ease(lt, 1.6, 0.2))
            put(c, r1, W / 2, 720, scale=1.0 + 0.03 * np.sin(lt * 6))
        elif kind == "goals":
            glow_under(c, W / 2, 780, 520, GOLD, 70)
            put(c, NUM[int(round(42 * ease(lt, 1.2, 1.2)))], W / 2, 700)
            put(c, gol, W / 2, 1010)
            put(c, gsub, W / 2, 1160, alpha=ease(lt, 0.4, 0.2))
        elif kind == "titles":
            for i, ch in enumerate(TIT):
                put(c, ch, W / 2, 600 + i * 150, alpha=ease(lt, 0.9 + 0.65 * i, 0.15))
            put(c, Js, W / 2 - 220, 1360, scale=0.75)
        elif kind == "boat":
            glow_under(c, W / 2, 760, 560, GOLD, 90)
            put(c, boat, W / 2, 660, scale=1.25 - 0.25 * ease(lt, 0, 0.3))
            put(c, bsub, W / 2, 860, alpha=ease(lt, 0.5, 0.2))
            put(c, bvote, W / 2, 1000, alpha=ease(lt, 1.0, 0.2))
            put(c, Js, W / 2 - 220, 1360, scale=0.75)
        elif kind == "sixofsix":
            glow_under(c, W / 2, 800, 520, GOLD, 80)
            put(c, t66, W / 2, 760, scale=1.25 - 0.25 * ease(lt, 0, 0.3))
            put(c, nadie, W / 2, 1000, alpha=ease(lt, 1.0, 0.2))
            put(c, Js, W / 2, 1300, scale=0.5, alpha=ease(lt, 0.3, 0.2))

    def pip(frame, lt):
        """Frenzy en recuadro abajo a la derecha (cabeza y torso), con borde rojo."""
        crop = frame.crop((140, 230, 940, 1230)).resize((400, 500), Image.LANCZOS)
        m = Image.new("L", crop.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, 399, 499], 40, fill=255)
        crop.putalpha(m)
        card = Image.new("RGBA", (416, 516), (0, 0, 0, 0))
        ImageDraw.Draw(card).rounded_rectangle([0, 0, 415, 515], 46, fill=RED + (255,))
        card.alpha_composite(crop, (8, 8))
        return card

    sc = EPIS[name]
    segs, t0, files = [], 0.0, []
    tmp = VOZ + name + "/"
    for i, s in enumerate(sc):
        wav = f"{tmp}l{i}.wav"
        env = fz.envelope(wav, fps)
        d = len(env) / fps + gap + (0.6 if s[4] == "cta" else 0)
        pad = f"{tmp}p{i}.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", f"apad=whole_dur={d}", "-ar", "24000",
                        "-ac", "1", pad], check=True)
        files.append(pad)
        segs.append((t0, d, s, env, cap(s[3]) if s[3] else None))
        t0 += d
    total = t0
    open(tmp + "l.txt", "w").write("".join(f"file '{f}'\n" for f in files))
    audio = tmp + "a.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", tmp + "l.txt", audio],
                   check=True)

    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}datos-{name}.mp4"
    ff = None if hoja else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(fps), "-i", "-", "-i", audio, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", path],
                          stdin=subprocess.PIPE)
    cover = None
    sheet = []
    ks = [int((st + d - gap - 0.3) * fps) for st, d, *_ in segs] if hoja else range(int(total * fps))
    for k in ks:
        t = k / fps
        st, d, s, env, cp = max((x for x in segs if x[0] <= t), key=lambda x: x[0])
        mode, pose, _, _, kind = s
        lt = t - st
        j = int(lt * fps)
        o = float(env[j]) if j < len(env) else 0.0
        f = fr.frame(pose, o, t, k, pop=ease(lt, 0, 0.18), talk=o)
        if mode == "full":
            c = f
            if kind == "hook":
                put(c, tag, W / 2, 150, alpha=ease(lt, 0.2, 0.2))
            if kind == "cta":
                put(c, q, W / 2, 230, alpha=ease(lt, 0, 0.2))
                put(c, Js, 790, 1330, scale=0.7, alpha=ease(lt, 0.2, 0.2))
                put(c, pr, W / 2, 1720, alpha=ease(lt, 0.5, 0.2))
                put(c, lk, W / 2, 1830, alpha=ease(lt, 0.9, 0.2))
            if cp is not None:
                put(c, cp, W / 2, 1480, alpha=ease(lt, 0, 0.1))
        else:
            c = B.copy()
            graphic(kind, c, lt)
            put(c, pip(f, lt), W - 240, H - 290, alpha=ease(lt, 0, 0.12))
            if cp is not None:
                put(c, cp, W / 2, 360, alpha=ease(lt, 0, 0.1))
        if kind == "reveal" and lt > 1.6 and cover is None:
            cover = c.convert("RGB")
        if hoja:
            sheet.append(c.convert("RGB").resize((360, 640)))
            continue
        ff.stdin.write(c.convert("RGB").tobytes())
    if hoja:
        im = Image.new("RGB", (360 * len(sheet), 640))
        for i, x in enumerate(sheet):
            im.paste(x, (360 * i, 0))
        im.save(hoja)
        return
    ff.stdin.close()
    ff.wait()
    if cover:
        cover.save(f"{OUT}datos-{name}-portada.jpg", quality=88)
    print("ok", name, round(total, 1))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--voz":
        names = [x for x in a[1:] if not x.isdigit()] or list(EPIS)
        only = {int(x) for x in a[1:] if x.isdigit()}
        for n in names:
            gen_voz(n, only)
    else:
        for n in a or EPIS:
            build(n)
