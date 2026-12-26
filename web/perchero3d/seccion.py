"""Genera shopify/perchero-3d.liquid (sección del tema) a partir de index.html. Uso: python3 seccion.py
En Shopify van: sections/perchero-3d.liquid y las fotos de shopify/img en Contenido > Archivos."""
import base64, json, os, re
AQUI = os.path.dirname(os.path.abspath(__file__))
os.chdir(AQUI)
s = open('index.html').read()
def cambia(t, a, b, n=1):
    assert t.count(a) >= 1, a
    return t.replace(a, b) if n == 0 else t.replace(a, b, n)

css = re.search(r'<style>\n(.*?)</style>', s, re.S)[1]
html = re.search(r'<main>\n(.*?)</main>', s, re.S)[1]
js = re.search(r'<script type="module">\n(.*?)</script>', s, re.S)[1]

# --- estilos: todo queda dentro de .p3d para no tocar el resto del tema
fuera = (':root', 'html,body', 'body{', '*{')
reglas = [l for l in css.splitlines() if l and not l.startswith(fuera)]
def prefija(l):
    if l.startswith('@media'):
        m = re.match(r'(@media[^{]*\{)(.*)\}$', l)
        return m[1] + ''.join(prefija(r + '}') for r in m[2].split('}') if r) + '}'
    sel, resto = l.split('{', 1)
    return ','.join('.p3d ' + x for x in sel.split(',')) + '{' + resto
reglas = [prefija(l).replace('.p3d main{', '.p3d{') for l in reglas]
css = '\n'.join(reglas)
css = cambia(css, '.p3d{position:relative;height:100%;min-height:600px;',
  '.p3d{--rojo:#e21a16;--suave:#d9c9c6;color-scheme:dark;color:#fff;font:16px/1.5 Montserrat,system-ui,sans-serif;letter-spacing:0;position:relative;height:clamp(600px,88svh,820px);')
css = css.replace('.p3d h2{', '.p3d h3{').replace('.p3d h1{', '.p3d h2{color:#fff;letter-spacing:0;')
css = css.replace('.p3d h3{', '.p3d h3{color:#fff;letter-spacing:0;')
css = '.p3d *{box-sizing:border-box;min-width:0;letter-spacing:0}\n' + css

ids = sorted(set(re.findall(r'id="(\w+)"', html)) | {'lista'}, key=len, reverse=True)
for i in ids:
    css = re.sub(r'#%s\b' % i, '#p3d-' + i, css)
    html = html.replace(f'id="{i}"', f'id="p3d-{i}"')

# --- textos editables
html = html.replace('<h2 id=', '<h3 id=').replace('</h2>', '</h3>').replace('<h1>', '<h2>').replace('</h1>', '</h2>')
html = cambia(html, 'Gira el perchero y elige tu jersey', '{{ section.settings.titulo | escape }}')
html = cambia(html, 'Arrastra y toca la que te guste.', '{{ section.settings.subtitulo | escape }}')
html = cambia(html, '>La quiero<', '>{{ section.settings.boton | escape }}<')
html = cambia(html, 'href="https://footballfrenzyshop.store/collections/mas-vendidas" target="_blank" rel="noopener"', 'href="{{ routes.all_products_collection_url }}"')
html = cambia(html, 'Temporada 26/27 · <b>$800 MXN</b> · S a 4XL', 'Temporada 26/27 · <b></b>')
html = re.sub(r'\n *<p id="p3d-promo">.*?</p>', '''
    {%- assign hoy = 'now' | date: '%Y-%m-%d' -%}
    {%- if section.settings.promo != blank and hoy <= section.settings.promo_fin or section.settings.promo != blank and section.settings.promo_fin == blank %}
    <p id="p3d-promo">{{ section.settings.promo | escape }}</p>
    {%- endif %}''', html)
# comparar fechas como número: Liquid no compara textos
html = html.replace("date: '%Y-%m-%d' -%}", "date: '%Y%m%d' | plus: 0 -%}\n    {%- assign fin = section.settings.promo_fin | remove: '-' | plus: 0 -%}")
html = re.sub(r"\{%- if section\.settings\.promo != blank and hoy.*?%\}", "{%- if fin == 0 or hoy <= fin -%}", html)

# --- programa: carga cuando la sección está por verse
js = js.replace("await import('three')", "await import('https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js')")
js = cambia(js, "$ = i => document.getElementById(i)", "$ = i => raiz.querySelector('#p3d-' + i)")
js = cambia(js, "addEventListener('keydown'", "raiz.addEventListener('keydown'")
js = cambia(js, "document.querySelector('main')", "raiz", 0)
js = cambia(js, "document.querySelector(", "raiz.querySelector(", 0)
js = cambia(js, "l.id = 'lista'", "l.id = 'p3d-lista'")
js = cambia(js, "const J = window.JERSEYS,", "const J = JERSEYS.filter(j => TIENDA[clave(j)]?.hay),")
js = cambia(js, "$('det').firstChild.textContent = j.detalle + ' · ';", "$('det').firstChild.textContent = j.detalle + ' · ';\n  $('det').querySelector('b').textContent = TIENDA[clave(j)].precio;")
js = cambia(js, "tela(j.frente), tela(j.espalda)", "tela(TIENDA[clave(j)].frente), tela(TIENDA[clave(j)].espalda)")
js = cambia(js, "async function tela(l) {\n", "async function tela(foto) {\n    const t = await carga.loadAsync(foto), r = t.image.width / t.image.height, z = relieve(t.image, G);\n")
js = cambia(js, "ALTO * l.r, ALTO, G - 1, G - 1), z = bytes(l.z), p =", "ALTO * r, ALTO, G - 1, G - 1), p =")
js = cambia(js, "z[i] / 255 * .2", "z(i % G, Math.floor(i / G)) * .2")
js = cambia(js, "    const t = await carga.loadAsync(l.img);\n", "")
js = re.sub(r"  const bytes = .*\n", "", js)
js = cambia(js, "i.src = j.frente.img", "i.src = TIENDA[clave(j)].frente")
js = cambia(js, "$('ir').href = j.url;", "$('ir').href = TIENDA[clave(j)].url;")
js = cambia(js, "'La quiero: ' + j.nombre + ', abre su página en la tienda'", "$('ir').textContent.trim() + ': ' + j.nombre")
js = '''const raiz = document.getElementById('p3d-{{ section.id }}');
const TIENDA = JSON.parse(raiz.querySelector('.p3d-datos').textContent), clave = j => j.url.split('/').pop();
await new Promise(ok => {                                    // espera a que el cliente se acerque a la sección
  const o = new IntersectionObserver(x => { if (x[0].isIntersecting) { o.disconnect(); ok(); } }, { rootMargin: '500px' });
  o.observe(raiz);
});
const JERSEYS = @@JERSEYS@@;
function relieve(img, G) {                                    // infla la tela según qué tan lejos está cada punto de la orilla
  const H = 126, W = Math.round(H * img.width / img.height), k = 628 / H, c = document.createElement('canvas');
  c.width = W; c.height = H;
  const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(img, 0, 0, W, H);
  const a = x.getImageData(0, 0, W, H).data, d = new Float32Array(W * H), q = Math.SQRT2;
  const v = (i, j) => i < 0 || j < 0 || i >= W || j >= H ? 0 : d[j * W + i];
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) d[j * W + i] = a[(j * W + i) * 4 + 3] > 128 ? Math.min(v(i - 1, j) + 1, v(i, j - 1) + 1, v(i - 1, j - 1) + q, v(i + 1, j - 1) + q) : 0;
  for (let j = H - 1; j >= 0; j--) for (let i = W - 1; i >= 0; i--) d[j * W + i] = Math.min(v(i, j), v(i + 1, j) + 1, v(i, j + 1) + 1, v(i + 1, j + 1) + q, v(i - 1, j + 1) + q);
  let z = d.map(n => { const t = 1 - Math.min(1, Math.max(0, n * k - 16) / 155); return Math.sqrt(1 - t * t); });
  for (let n = 0; n < 2; n++) z = z.map((_, p) => {           // suaviza
    const i = p % W, j = (p - i) / W; let s = 0;
    for (let y = -1; y < 2; y++) for (let w = -1; w < 2; w++) s += z[Math.min(H - 1, Math.max(0, j + y)) * W + Math.min(W - 1, Math.max(0, i + w))];
    return s / 9;
  });
  return (i, j) => z[Math.min(H - 1, Math.floor((j + .5) * H / G)) * W + Math.min(W - 1, Math.floor((i + .5) * W / G))];
}
''' + js
html = cambia(html, 'con diez jerseys', 'con jerseys')

J = json.loads(open('jerseys.js').read().split('=', 1)[1].rstrip().rstrip(';'))
handles = [j['url'].split('/')[-1] for j in J]
os.makedirs('shopify/img', exist_ok=True)
for i, j in enumerate(J):                                     # las fotos van sueltas para que el navegador las guarde
    for lado in ('frente', 'espalda'):
        open(f'shopify/img/perchero3d-{i}-{lado}.webp', 'wb').write(base64.b64decode(j[lado].pop('img').split(',', 1)[1]))
js = js.replace('@@JERSEYS@@', '[\n' + ',\n'.join('  ' + json.dumps({k: j[k] for k in ('nombre', 'detalle', 'url')}, ensure_ascii=False) for j in J) + ']')
esquema = {"name": "Perchero 3D", "tag": "section", "settings": [
  {"type": "text", "id": "titulo", "label": "Título", "default": "Gira el perchero y elige tu jersey"},
  {"type": "text", "id": "subtitulo", "label": "Texto bajo el título", "default": "Arrastra y toca la que te guste."},
  {"type": "text", "id": "boton", "label": "Botón para ver la jersey", "default": "La quiero"},
  {"type": "text", "id": "promo", "label": "Texto de la promoción", "default": "Llevas 3 jerseys y pagas 2, hasta el 25 de enero."},
  {"type": "text", "id": "promo_fin", "label": "Último día de la promoción (AAAA-MM-DD)", "info": "Después de ese día el texto se quita solo.", "default": "2027-01-25"}],
  "presets": [{"name": "Perchero 3D"}]}
# --- inglés: la tienda se ve en los dos idiomas
EN = {'Barcelona visitante': 'Barcelona Away', 'Real Madrid visitante': 'Real Madrid Away', 'América 110 años': 'América 110th Anniversary', 'Francia 1998': 'France 1998',
  'Real Madrid tercera': 'Real Madrid Third', 'México dorada': 'Mexico Gold', 'Napoli local': 'Napoli Home', 'Chivas visitante': 'Chivas Away',
  'Temporada 26/27': '2026/27 season', 'Edición de aniversario': 'Anniversary edition', 'Edición 2025': '2025 edition'}
for v in [j['nombre'] for j in J] + [j['detalle'] for j in J]:
    if v not in EN and v not in ('Argentina 2006', 'AC Milan 06/07') and not v.startswith('Retro, '): raise SystemExit('Falta en inglés: ' + v)
js = cambia(js, "$('nom').textContent = j.nombre", "$('nom').textContent = tr(j.nombre)")
js = cambia(js, "= j.detalle + ' · '", "= tr(j.detalle) + ' · '")
js = cambia(js, "+ ': ' + j.nombre", "+ ': ' + tr(j.nombre)")
js = cambia(js, "i.alt = j.nombre", "i.alt = tr(j.nombre)")
js = cambia(js, "si ? 'Ver frente' : 'Ver espalda'", "si ? '{{ t_frente }}' : '{{ t_espalda }}'")
js = cambia(js, "const JERSEYS = [", "const EN = " + json.dumps(EN, ensure_ascii=False) + ";\nconst tr = t => {{ ingles | json }} ? EN[t] || t : t;\nconst JERSEYS = [")
html = html.replace('section.settings.', 't_')
html = html.replace('t_promo_fin', 'section.settings.promo_fin')
for a, b in [('Perchero giratorio con jerseys. Usa las flechas para cambiar de jersey.', '{{ t_canvas }}'), ('Colgando las jerseys…', '{{ t_carga }}'),
  ('Controles del perchero', '{{ t_nav }}'), ('Jersey anterior', '{{ t_ant }}'), ('Jersey siguiente', '{{ t_sig }}'), ('>Ver espalda<', '>{{ t_espalda }}<'),
  ('Barcelona visitante', '&nbsp;'), ('Temporada 26/27 · ', '&nbsp;')]:
    html = cambia(html, a, b)
TX = [('titulo', None, None), ('subtitulo', None, None), ('boton', None, None), ('promo', None, None),
  ('canvas', 'Perchero giratorio con jerseys. Usa las flechas para cambiar de jersey.', 'Rotating rack of jerseys. Use the arrow keys to change jersey.'),
  ('carga', 'Colgando las jerseys…', 'Hanging the jerseys…'), ('nav', 'Controles del perchero', 'Rack controls'), ('ant', 'Jersey anterior', 'Previous jersey'),
  ('sig', 'Jersey siguiente', 'Next jersey'), ('espalda', 'Ver espalda', 'See back'), ('frente', 'Ver frente', 'See front')]
liq = "{%- liquid\n  assign ingles = false\n  if request.locale.iso_code == 'en'\n    assign ingles = true\n  endif\n"
for cual in (1, 2):
    liq += ('  if ingles == false\n' if cual == 1 else '  else\n')
    for t in TX:
        liq += f"    assign t_{t[0]} = " + (f"'{t[cual]}'" if t[1] else f"section.settings.{t[0]}{'_en' if cual == 2 else ''}") + '\n'
liq += '  endif\n-%}\n'
ing = {'titulo': 'Spin the rack, pick your jersey', 'subtitulo': 'Drag and tap the one you like.', 'boton': 'I want it', 'promo': 'Get 3 jerseys, pay for 2. Ends January 25.'}
esquema['settings'] += [{'type': 'text', 'id': k + '_en', 'label': next(x['label'] for x in esquema['settings'] if x['id'] == k) + ' (inglés)', 'default': v} for k, v in ing.items()]
sal = f'''{{%- comment -%}} Perchero 3D de jerseys. Usa las fotos perchero3d-N-frente/espalda.webp de Archivos. Lo genera web/perchero3d/seccion.py {{%- endcomment -%}}
{liq}<link href="https://fonts.googleapis.com/css2?family=Anton&family=Montserrat:wght@400;600;700&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
<style>
{css}
</style>
<div class="p3d" id="p3d-{{{{ section.id }}}}">
{html}  {{%- assign lista = '{",".join(handles)}' | split: ',' -%}}
  <script type="application/json" class="p3d-datos">{{ {{%- for h in lista -%}}{{%- assign p = all_products[h] -%}}{{%- assign foto = 'perchero3d-' | append: forloop.index0 -%}}
    {{{{ h | json }}}}: {{ "hay": {{{{ p.available | default: false | json }}}}, "precio": {{{{ p.price | money_with_currency | strip_html | json }}}}, "url": {{{{ p.url | json }}}}, "frente": {{{{ foto | append: "-frente.webp" | file_url | json }}}}, "espalda": {{{{ foto | append: "-espalda.webp" | file_url | json }}}} }}{{%- unless forloop.last -%}},{{%- endunless -%}}
  {{%- endfor -%}} }}</script>
</div>
<script type="module">
{js}</script>
{{% schema %}}
{json.dumps(esquema, ensure_ascii=False, indent=2)}
{{% endschema %}}
'''
os.makedirs('shopify', exist_ok=True)
open('shopify/perchero-3d.liquid', 'w').write(sal)
print(len(sal), handles)
