"""Genera shopify/perchero-3d.liquid (sección del tema) a partir de index.html. Uso: python3 seccion.py
En Shopify van: sections/perchero-3d.liquid, assets/perchero3d-jerseys.js (nombres y relieve) y las fotos de shopify/img en Contenido > Archivos."""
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
js = cambia(js, "const J = window.JERSEYS,", "const J = window.JERSEYS.filter(j => TIENDA[clave(j)]?.hay),")
js = cambia(js, "$('det').firstChild.textContent = j.detalle + ' · ';", "$('det').firstChild.textContent = j.detalle + ' · ';\n  $('det').querySelector('b').textContent = TIENDA[clave(j)].precio;")
js = cambia(js, "tela(j.frente), tela(j.espalda)", "tela({ ...j.frente, img: TIENDA[clave(j)].frente }), tela({ ...j.espalda, img: TIENDA[clave(j)].espalda })")
js = cambia(js, "i.src = j.frente.img", "i.src = TIENDA[clave(j)].frente")
js = cambia(js, "$('ir').href = j.url;", "$('ir').href = TIENDA[clave(j)].url;")
js = cambia(js, "'La quiero: ' + j.nombre + ', abre su página en la tienda'", "$('ir').textContent.trim() + ': ' + j.nombre")
js = '''const raiz = document.getElementById('p3d-{{ section.id }}');
const TIENDA = JSON.parse(raiz.querySelector('.p3d-datos').textContent), clave = j => j.url.split('/').pop();
await new Promise(ok => {                                    // espera a que el cliente se acerque a la sección
  const o = new IntersectionObserver(x => { if (x[0].isIntersecting) { o.disconnect(); ok(); } }, { rootMargin: '500px' });
  o.observe(raiz);
});
await new Promise((ok, no) => {
  const e = document.createElement('script'); e.src = {{ 'perchero3d-jerseys.js' | asset_url | json }}; e.onload = ok; e.onerror = no; document.head.append(e);
}).catch(e => { raiz.remove(); throw e; });                   // sin las fotos no se muestra un hueco
''' + js
html = cambia(html, 'con diez jerseys', 'con jerseys')

J = json.loads(open('jerseys.js').read().split('=', 1)[1].rstrip().rstrip(';'))
handles = [j['url'].split('/')[-1] for j in J]
os.makedirs('shopify/img', exist_ok=True)
for i, j in enumerate(J):                                     # las fotos van sueltas para que el navegador las guarde
    for lado in ('frente', 'espalda'):
        open(f'shopify/img/perchero3d-{i}-{lado}.webp', 'wb').write(base64.b64decode(j[lado].pop('img').split(',', 1)[1]))
esquema = {"name": "Perchero 3D", "tag": "section", "settings": [
  {"type": "text", "id": "titulo", "label": "Título", "default": "Gira el perchero y elige tu jersey"},
  {"type": "text", "id": "subtitulo", "label": "Texto bajo el título", "default": "Arrastra y toca la que te guste."},
  {"type": "text", "id": "boton", "label": "Botón para ver la jersey", "default": "La quiero"},
  {"type": "text", "id": "promo", "label": "Texto de la promoción", "default": "Llevas 3 jerseys y pagas 2, hasta el 25 de enero."},
  {"type": "text", "id": "promo_fin", "label": "Último día de la promoción (AAAA-MM-DD)", "info": "Después de ese día el texto se quita solo.", "default": "2027-01-25"}],
  "presets": [{"name": "Perchero 3D"}]}
sal = f'''{{%- comment -%}} Perchero 3D de jerseys. Necesita assets/perchero3d-jerseys.js. Lo genera web/perchero3d/seccion.py {{%- endcomment -%}}
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Montserrat:wght@400;600;700&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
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
open('shopify/perchero3d-jerseys.js', 'w').write('window.JERSEYS=' + json.dumps(J, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(len(sal), handles)
