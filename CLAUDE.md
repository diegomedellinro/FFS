# Football Frenzy Shop: memoria del proyecto

Tienda de jerseys de fútbol en México: footballfrenzyshop.store. Instagram y Facebook se publican desde Hermoso
(página de Facebook 1182518898280581), con zona horaria America/Mexico_City.

## Cómo trabajar con el dueño
- Responder **siempre en español**.
- Prioridades: **costo bajo y mejor ROAS**, revisar todo dos veces y contenido **gratis**. No gastar créditos de
  Higgsfield o Hermoso sin aprobación; decir el costo antes. Las búsquedas de Hermoso cuestan ~1 crédito real aunque
  estimen 6.
- Mandar las piezas para aprobación antes de programar. Cuando dice "7:20" en un reel, se refiere a las **19:20**.
- Horarios habituales: posts a las 13:30, reels a las 19:20, historias a las 12:00, 13:35 o 18:00.
- **Mismo tema en todos los reels** (el dueño lo pidió el 30 dic 2026): el texto de cada reel lleva la línea "⚽ Jerseys de futbol y playeras de futbol" y empieza
  sus hashtags con `#JerseysDeFutbol #PlayerasDeFutbol` (máximo 5 en total). La API no puede poner los "temas" propios de Instagram: los agrega él en la app.
- Estilo de marca: fondo negro con brillo rojo, fuentes Anton, MontB y Playfair, logo FF.
- Variar equipos y temporadas en cada pieza: "usar más jerseys y diferentes para crear diversidad".

## Reglas que no se rompen
- Solo usar fotos de productos de la propia tienda. No inventar datos, fechas de pedidos ni reseñas.
- No prometer entrega para Navidad o Reyes. México tarda de 7 a 13 días hábiles; no dar días para EE. UU.
- De la competencia se toma **el formato**, nunca el video, la música ni los personajes.
- No subir al repo (es **público**) datos de clientes, capturas de DMs ni la muestra de voz del dueño.
- Shopify: antes de sobrescribir varios registros, decir cuáles y cuántos, y esperar un sí.
- Las historias destacadas y los stickers (encuesta, link) los pone el dueño en la app; la API no puede.

## Herramientas propias (carpeta ads/)
- `reels_ideas.py`: reels de jerseys (raras, papá, novio, tarjeta, regalaron, top5). Voz:
  `vc/bin/python reels_ideas.py --voz <nombre>`.
- `monitos.py`: reels de monitos en pantalla dividida ("1 jersey vs 3x2").
- `caricatura.py`: serie animada con personajes propios ("La cena de fin de año", Partes 1 y 2).
- `frenzy.py`: **Frenzy**, el personaje de la marca (renders 3D del dueño en `ads/src/frenzy/`: saluda, sorpresa,
  guiño, piensa). Desde el 21 dic 2026 sale en **todos los videos menos los de monitos**. Mueve los labios con la voz
  (sincronía por volumen) y cambia de pose en cada frase. Su voz es **Chatterbox sin referencia, exaggeration 1.3,
  cfg 0.3**: no es la voz del dueño. `frenzy.talk_video([(pose, wav, subtítulo)], salida)`.
  **Versiones de Frenzy** (mismas 4 poses, renders del dueño): `barcelona` = la original, en `src/frenzy/`; `napoli` =
  Napoli del centenario, en `src/frenzy/napoli/` (22 dic 2026); `madrid` = Real Madrid local 26/27 (blanca, cuello y puños
  verdes, franjas rojas), en `src/frenzy/madrid/` (22 dic 2026). Se elige con `FRENZY_VERSION=napoli python3 kinetic.py ...`
  o `Frenzy("napoli")` (igual con `madrid`); sin decir nada sale la de Barcelona. Versión nueva: carpeta con las 4 poses de 941x1672,
  agregarla a `VERSIONES` y sacar siluetas con `FRENZY_VERSION=<nombre> python3 frenzy_mate.py hoja.jpg`. Montarle la
  foto de una jersey con código no le gustó: usar siempre los renders que él mande.
- `kinetic.py`: **estilo aprobado para los videos de Frenzy desde el #3** (21 dic 2026), "tipografía en movimiento":
  cada palabra entra al decirse, las clave van gigantes detrás de Frenzy (siluetas de `frenzy_mate.py`), texto curvo,
  cámara que se mueve y **música de fondo propia y sin letra** (versión final con `musicar.py`). Revisión
  rápida: `python3 kinetic.py mu0708 --hoja 1,2,3`; video: `python3 kinetic.py mu0708`.
- `navidad.py`: video de Navidad de Frenzy (chiste de los calcetines + 3x2 y 5x3). `navidad_props.py` dibuja el gorro de
  Santa y los calcetines. En cualquier toma de `kinetic.py` se puede poner `gorro=True`, `nieve=True` y `ver="napoli"`.
- **Promos 3x2 y 5x3**: activas en Shopify hasta el **25 de enero de 2027** (el dueño lo decidió el 22 dic 2026). No se combinan.
- **Envío**: es gratis a México y a otros 33 países, no a todo el mundo. Decir siempre "a México y más de 30 países".
- `messi.py`: desglose de un **unboxing real** con Frenzy en chico sobre el video (`clip()` = toma, zoom y foco; en `kinetic.py`
  cada toma acepta `bg=`). Las tomas del dueño van sin su audio y el video original no se sube al repo.
- `kobe.py`: detalles de la Barcelona visitante 26/27 x Kobe con las fotos de la tienda en movimiento (`foto()`). Si el video
  que mande el dueño es de otra tienda, no usarlo de fondo: hacerlo así. La voz dice "mamá" en vez de "mamba": evitar esa palabra.
- `madrid.py`: "diamantes escondidos" en la Real Madrid local 26/27 (Frenzy Madrid). Con jersey blanca: fotos más oscuras
  (`luz`) y letras chicas sobre cinta negra (`cinta()`), porque el blanco no se lee.
- `tres_madrid.py`: las 3 jerseys del Madrid 26/27 (rosa = tercera, blanca = local, verde = visitante) sobre un video del dueño.
  `toma()` = segundos del video, zoom y foco; tarjetas con el detalle de la foto de la tienda. Se dice "dorsal sin costo", no "oficial".
- `america.py`: Datos #5, final América-Cruz Azul 2013 con marcador animado propio (`marcador()`, sin escudos). Al generar
  la voz, "final con la" y "en dos mil trece" salieron mal: decir "en una final" y "en el año dos mil trece".
- `navidad_usa.py`: reel de Navidad **en inglés para EE. UU., sin Frenzy** (24 dic 2026): fondo negro/rojo con foquitos (`fondo()`), bandera
  dibujada, jerseys y tacos. En `kinetic.py`, `pose=None` = toma sin Frenzy. Voz estadounidense genérica y gratis: `voz_usa.py` (Kokoro).
  "Tacos" son los de fútbol (boots/cleats). Decir 3x2 como "buy three, pay for two" y 5x3 como "buy five, pay for three".
- `musicar.py`: **todo reel lleva música que sí se oiga** (el dueño lo pidió el 22 dic 2026; antes iba 23 dB bajo la voz y casi no
  sonaba). Agrega música propia a un video ya armado, 16.5 dB bajo la voz y 11.5 en pausas (a 11 y 6 le pareció muy fuerte), voz +2.5 dB, con ritmo y tono distintos por
  reel. Pasar siempre por aquí la versión final: sale en `out/con_musica/`. Reel nuevo: agregarlo a `SOLO_VOZ` o `FRENZY`.
- `pauta3x2.py`: **anuncio pagado** "Pagué dos jerseys y me llevé tres" (24 dic 2026), estudio y textos en `pauta_3x2_frenzy.md`.
  En pauta: decir "toca el botón" (no "link en mi perfil"), textos entre y=270 y y=1250, y solo fotos de la tienda o videos
  grabados por el dueño; nada bajado de TikTok (derechos).
- `pauta_corta.py`: versión de 12 s del anuncio 3x2 para mensajes (28 dic 2026): oferta en el primer cuadro y cierre "dime qué equipo buscas".
  Es para probarla contra `pauta3x2.py`, donde la gente ve 5 s en promedio. En pauta va sin `cierre_ff`. En la voz, "¡Tres jerseys, por..." al
  inicio sale mal: decir "¿Tres jerseys de futbol, por mil seiscientos pesos? ¡Sí!". No se sube a Meta ni se activa sin un sí del dueño.
- **Ritmo** (el dueño lo pidió el 24 dic 2026): transiciones con sonido bajo y videos menos rápidos. `kinetic.SFX_VOL` y
  `kinetic.SUAVE` ya vienen suaves; pocas tomas (unas 14 en 28 s) y medio segundo de aire entre frases.
- `poster.py` + `poster3x2.py`: estilo **"póster en movimiento"** (25 dic 2026, técnica de un reel que mandó el dueño): carteles crema,
  negro y rojo, recorte de la jersey sobre un círculo, texto fino + negrita palabra por palabra (`InterTight.ttf`), barridos y un
  círculo que crece. La jersey entra en blanco y negro y se pinta de color en la palabra clave. El dueño publicó la prueba 3x2 en Instagram y Facebook
  el 25 dic 2026. Revisión: `python3 poster3x2.py --hoja 1,2,3`; música con `musicar.py poster3x2`.
- `pausa.py`: reto **"Solo el 1% lo pausa en el momento exacto"** (Barcelona visitante, 25 dic 2026). La jersey cortada solo se arma en 5 de 500
  cuadros (1 % real) y ahí sale "¡Eres del 1%!"; 3 niveles y CTA de comentar el nivel. Para otra jersey: cambiar el recorte en `jersey()`.
  En la voz, "la jersey esté completa" sale mal: decir "cuando esté completa". El dueño lo publicó en Instagram y Facebook el 25 dic 2026.
- `web/perchero3d/` (fuera de ads/): **perchero 3D giratorio** para el sitio web (25 dic 2026, idea de un post que mandó el dueño): 10 jerseys con
  frente, espalda y relieve; `index.html` (three.js) + `jerseys.js` (lo genera `preparar.py` con las fotos de la tienda). El dueño lo
  aprobó el 25 dic 2026. `seccion.py` genera `shopify/perchero-3d.liquid` (español e inglés; precio y
  disponibilidad salen de la tienda) y las fotos sueltas `shopify/img/`, que ya están en Archivos de Shopify. Guardado el 25 dic 2026 en el tema
  "Dawn - Black Friday diseno (draft)", debajo del video de portada; falta que el dueño diga que sí a publicarlo.
- `tipos.py`: reel **"5 tipos de aficionado"** con Frenzy (26 dic 2026, humor de aficionado, lo más compartido del estudio): promete al #4 en el
  gancho, cada tipo trae su dibujo propio y dos jerseys, y cierra con "comenta tu número y etiqueta a tu amigo el #4". Sirve para más partes
  (cambiar tipos y jerseys). En la voz, "ya trae la jersey" sale mal: decir "llega con la jersey puesta". El dueño lo mandó publicar en Instagram y Facebook el 26 dic 2026.
- `rosa.py`: jersey concepto rosa del Barcelona 25/26 con Frenzy sobre un video que mandó el dueño (26 dic 2026). Guion de intriga ("no la vas a
  ver en la cancha" -> ¿por qué? -> detalles -> ¿te la pondrías?). Sobre jersey rosa el texto rojo se pierde: usar blanco (`BLA`) y dorado.
  Generar la voz en un solo proceso: dos a la vez con 4 hilos se frenan entre sí. Programado en Instagram y Facebook para el 26 dic 2026 a las 16:00.
- `carrusel_kobe.py`: **carrusel sencillo de producto** (26 dic 2026, "no le pongas mucho diseño"): 4 láminas (frente, espalda, escudo, frase del
  cuello) con fotos de la tienda recortadas sobre negro y rojo, logo chico y texto solo en la portada. El dueño prefirió sus propias fotos: `carrusel_kobe_fotos.py`
  (dice que él las tomó y que también controla Ultra Football). Salen en `out/carrusel_kobe/fotos-1..4.jpg`. El dueño lo mandó publicar en Instagram y Facebook el 26 dic 2026.
- `cr9.py`: reel **"Cristiano no siempre fue el 7 del Madrid"** con Frenzy Madrid (27 dic 2026): dato histórico + intriga (usó el 9 en 2009/10
  porque el 7 era de Raúl; 33 goles ese año; 451 en total según realmadrid.com). Sirve de molde para otros "¿sabías qué dorsal usó?".
  `contador()` = número que sube; `cr9_recortes.py` recorta espaldas de la tienda; `raul()` es un dibujo (no vendemos esa jersey). La foto b1_2
  de la 09/10 en la tienda trae una mancha azul junto a la manga. Programado en Instagram y Facebook para el 27 dic 2026 a las 15:00.
- `adivina.py`: reel de reto **"¿Adivinas la jersey con un solo pedacito?"** con Frenzy (27 dic 2026): 3 pedazos en una lupa, de fácil a casi
  imposible, con cuenta 3-2-1; la 1 y la 2 se revelan y la 3 no, para que comenten. Respuesta de la 3: espalda de la PSG Quinta Jordan 25/26.
  Sirve de serie: cambiar `src/adivina1..3.jpg`, las reveladas y la voz. En la voz, "reconoces estas jerseys" y "Zidane" salen mal: decir
  "adivinas la jersey" y escribir "Zidán". El dueño lo mandó publicar en Instagram y Facebook el 27 dic 2026.
- `historias_fin_anio.py`: 5 historias del 28 dic 2026 al 1 ene 2027 (respuesta de "adivina", Messi 06 o Zidane 98, trío 3x2, último día del 10 %,
  propósitos 2027 con Frenzy). `recorte()` saca siluetas de fotos con fondo claro. El 10 % automático de Shopify termina el 31 dic 2026 a las 23:59
  y no se combina con 3x2 ni 5x3. Programadas en Instagram y Facebook (28 a las 18:00; las demás a las 12:00).
- `remotion/` + `edad_prep.py`: primer reel hecho con **Remotion** (27 dic 2026, lo pidió el dueño): **"Tu primera jersey del Barça dice tu edad"**,
  carrusel 3D de 6 jerseys (99/00 a 26/27) con Frenzy y año tipo odómetro. `npm i` en `remotion/`, `python3 edad_prep.py` (audio, cuadros de Frenzy y
  tiempos), `npx remotion render Edad ...` y música con `musicar.py edad_prep`. Sirve de plantilla por equipo.
  El 3D anidado del navegador recorta imágenes: la perspectiva se calcula a mano. Navegador: `chromium_headless_shell-*/.../chrome-headless-shell.real`.
  En la voz salen mal "primera jersey del Barça", "tú ya pagas" y "Messi era": decir "del Barcelona", "entonces ya pagas la renta" y "tu ídolo era Messi".
  Programado en Instagram y Facebook para el 28 dic 2026 a las 12:00.
  **Versión Real Madrid** (27 dic 2026): `EDAD=madrid python3 edad_prep.py`, composición `EdadMadrid`, `EDAD=madrid python3 musicar.py edad_madrid`.
  Equipo nuevo: una entrada en `EQUIPOS` (`Edad.tsx`), su carpeta en `public/` y sus frases. En la voz, "jersey del Madrid" sale mal: decir "del Real Madrid" (semilla 21).
  La del Madrid quedó programada en Instagram y Facebook para el 2 ene 2027 a las 19:00.
- `blender/pelota/`: toma de prueba en 3D (28 dic 2026) con la skill **nano-code2video** de Nvidia (NVlabs/nanolize, carpeta `nano-code2video/skill`,
  Apache 2.0) y Blender 5.3.1 oficial. `bash render.sh` -> `out/final.mp4`. La skill (`~/.claude/skills/`) y Blender (`/opt`) se borran al cerrar la sesión:
  hay que volver a instalarlos. Sin tarjeta gráfica: motor Cycles, unos 15 a 20 s por cuadro a 1280x720.
- `blender/cierre_ff/`: **cierre vertical de 3 s** (28 dic 2026): balón blanco y rojo que pica tres veces y enciende el logo como neón. `out/final.mp4`
  (1080x1920, con su sonido) se pega al final de un reel; `bash render.sh` tarda ~30 min (calcula a 864x1536 y amplía). **Aprobado por el dueño el 28 dic 2026**: va al
  final de los reels nuevos. Se pega después de la música: `python3 cierre.py out/con_musica/reel.mp4 salida.mp4` (suma 2.7 s). Los ya programados no lo llevan.
- `regalo_madrid.py`: reel **"El regalo perfecto no exis... ¡espérate!"** (28 dic 2026): Real Madrid local 26/27 sobre un video del dueño, con Frenzy Madrid
  en chico (`fs=.50`) y **tema nuevo propio** en `musica()` (dembow con guitarra y flauta, se calla en el "¡espérate!"). Gancho: al mover la tela sale un
  dibujo escondido en las letras de Emirates. La del video es versión Player: decirlo. Si el video trae letrero arriba, recortarlo con zoom de 1.27.
  La voz deja balbuceos al final de las frases: recortarlos. "Hoyitos" sale mal: decir "agujeritos". El dueño lo mandó publicar en
  Instagram y Facebook el 28 dic 2026, con CTA "haz tu pedido por mensaje o en el sitio web".
- `post_pick3_en.py`: post de foto **en inglés** "Pick 3. Pay for 2." (28 dic 2026) con 6 jerseys numeradas y Frenzy al centro; sale en 4:5 y 1:1.
  Para otra ronda: cambiar `JER`. El envío gratis sí incluye EE. UU. (revisado en Shopify).
- `propositos.py`: reel **"El propósito de cada afición"** (28 dic 2026, humor Liga MX de Año Nuevo): una libreta por afición (`hoja()`) con propósito,
  barra de avance y sello (América, Chivas, Cruz Azul, Pumas, Tigres), y el último, "dejar de comprar jerseys", que se promete en el gancho. Para más
  partes: cambiar `EQ`, las frases y los tiempos `P`. En la voz, "los del América" se confunde: decir "los americanistas".
  Programado en Instagram y Facebook para el 29 dic 2026 a las 11:00.
- `retro.py`: reel **"Jerseys retro que cuentan una historia"** con Frenzy en chico (29 dic 2026), look de cinta VHS (`vhs()`: estática, renglones,
  grano, contador "PLAY 2007" y adelantado), fotos tipo polaroid (`polaroid()`) y **música vintage propia** (`musica()`: soul de vinil que empieza
  como radio vieja). Fondo: video del dueño (dice que es suyo y que él lo subió a Pinterest); trae un letrero en medio que se tapa con la
  etiqueta `dymo()`. En la voz, "¡Kaká!" solo suena a otra palabra: decir "¡Ricardo Kaká!". Del video no vendemos la Atlético de la telaraña, la Real
  Madrid negra 06/07 ni la Barcelona crema: solo se ofrecen Atlético 04/05 local, Milan 06/07, United 07/08 y Barcelona 08/09.
  Programado en Instagram y Facebook para el 29 dic 2026 a las 15:00.
- `francia.py`: reel **"Con esta jersey se despidió una leyenda"** (29 dic 2026): Francia visitante 2006, final del Mundial, sobre un video del dueño y
  con Frenzy en chico. Marcador de transmisión (`bug()`), penal picado animado (`cancha()`), tarjeta roja dibujada, sacudida en el cabezazo y blanco y
  negro después. Música propia con acordeón francés que se calla y deja un latido antes del cabezazo. Cierra con "¿genio o villano?". La jersey 2006
  **no está en la tienda** (solo la 1998), por eso no se ofrece. En la voz, "Zidán" y "Un cabezazo" salen mal: escribir "Zinedine Zidane" y "Le da un cabezazo".
  Programado en Instagram y Facebook para el 30 dic 2026 a las 15:00.
- `ciegas.py`: reel de reto **"Ranking a ciegas"** con Frenzy (29 dic 2026): tablero del 1 al 5, silueta con "?" y al final la Barcelona 08/09 de Messi
  solo alcanza el 5. Sirve de serie: cambiar `JER`, las frases y los tiempos `P`. Sonidos propios (`sfx()`: ding, redoble, trombón) y música de concurso.
  Jersey blanca sobre foto blanca: el recorte sale del contorno fino de la foto. En la voz, "cinco jerseys", "Santos, la de Neymar" y "Toluca, año dos mil"
  salen mal: decir "estas cinco", "El Santos de Neymar" y "El Toluca, del año dos mil".
  Programado en Instagram y Facebook para el 3 ene 2027 a las 19:20.
- `historias_guias.py`: 4 historias fijas de guía (29 dic 2026): tallas de jersey, aficionado o jugador, tallas de tacos (US a CM) y métodos de pago.
  Datos de las páginas size-guide, faq y how-to-buy. En tacos la tienda solo maneja US; el CM sale de la tabla de Nike y de una de adidas en una tienda (iguales de 6 US en
  adelante). El dueño las mandó publicar en Instagram y Facebook el 29 dic 2026.
- `historia_garantia.py`: historia fija de la **garantía** (30 dic 2026), igual por mensaje que en la web: rastreo, reenvío o reembolso si no llega (lo ofrece el dueño),
  cambio sin costo si llega dañada o equivocada, y cambio de talla con envío de regreso a cargo del cliente. Con nombre y número, solo por defecto o error.
  El dueño la mandó publicar en Instagram y Facebook el 30 dic 2026.
- `historia_anio_nuevo.py`: historia **"¡Feliz Año Nuevo 2027!"** (31 dic 2026) con Frenzy guiñando y `fuegos()` artificiales propios. La pose `saluda` trae el brazo cortado
  a la izquierda: en láminas usar `guino`. Programada en Instagram y Facebook para el 1 ene 2027 a las 00:00.
- `portada_destacada.py`: portadas de las destacadas (ícono blanco y rojo sobre brillo rojo): clientes, envíos, promos, tallas, versiones, tacos y pagos.
- `felices.py`: reel **"Éramos felices y no lo sabíamos"** (29 dic 2026), Milan 06/07, **sin Frenzy y sin voz**: textos al ritmo de música propia (100 bpm),
  jersey recortada tipo calcomanía, tarjetas con detalles ("En 2007: sin renta, sin deudas, sin juntas, solo futbol y Kaká"), pausa en blanco y negro y cierre
  "Mándaselo al amigo con el que veías el futbol". Se corre con `python3 felices.py video.mp4` (el video no se sube al repo). Tarda ~2 min: correrlo en segundo plano.
  El video vino de TikTok; se le avisó del riesgo de derechos y lo mandó publicar en Instagram y Facebook el 29 dic 2026.
- `psg.py`: reel **"¿Estrellas o equipo?"** con Frenzy (29 dic 2026): el PSG ganó la Champions cuando ya se habían ido Messi, Neymar y Mbappé (5-0 al
  Inter en 2025; 1-1 y penales contra el Arsenal en 2026). Decir siempre "con el PSG": Messi y Neymar sí la ganaron con el Barcelona. Tarjetas de dorsal
  (`carta()`), copa (`copa()`), marcador y fondo de París de noche con confeti (`paris()`), todo dibujo propio; música house a la francesa. En la voz,
  "fueron campeones" sale mal: decir "ganaron la Champions". Sirve de molde para otros equipos.
  Programado en Instagram y Facebook para el 4 ene 2027 a las 19:20.
- `nomas.py`: reel **"Ya no voy a comprar más jerseys / La jersey:"** (Barcelona visitante 26/27, 29 dic 2026), **edición mínima, sin Frenzy, sin voz y sin cierre**: el
  video casi intacto, tres letreros tipo app y música trap propia con el golpe en el corte. Molde para otra jersey: cambiar el video, `CORTE` y `B` (pulso que cae en los
  cortes). `python3 nomas.py video.mp4` (el video vino de TikTok y no se sube al repo). El dueño confirmó que el video es suyo. Programado en Instagram y Facebook para el 30 dic 2026 a las 11:00.
- `historias_precio.py`: historias de **jerseys con precio** (4 numeradas por tema, "responde con el número y te mando el link", $800 y 3 por $1,600) y de
  **reseñas de Loox** tal cual (30 dic 2026). Las fotos y nombres de clientes van fuera del repo. No usar reseñas cuya foto muestre la cuenta de otra persona.
  Las 6 de precio, programadas en Instagram y Facebook del 2 al 7 ene 2027 a las 12:00. Las fotos de clientes las sube el dueño con el link de Hermoso (`getUploadUrl`).
  Otra ronda de precio: cambiar `PRECIO`. Ninguna reseña de Loox trae la marca de compra verificada: no ponerlo en las historias.
- **Links de pago para mensajes** (29 dic 2026): `https://footballfrenzyshop.store/es-mx/cart/ID_VARIANTE:1,ID_VARIANTE:1` abre el pago con la jersey, la talla y el
  descuento ya puestos. Siempre con `/es-mx/`: sin eso abre en dólares y con Estados Unidos. El ID sale de `/es-mx/products/<jersey>.js`. Los mensajes con nombres
  de clientes no se suben al repo. No hacer cientos de consultas seguidas al carrito: la tienda las bloquea un rato.
- `dragon.py`: reel de Año Nuevo **"No estrenes calzones, ¡estrena dragón!"** (30 dic 2026): Real Madrid tercera 14/15 manga larga Ronaldo, con Frenzy Madrid.
  Calzón rojo = amor, amarillo = dinero, y para el futbol, dragón. `bestia()` enciende el dibujo de la tela como brasa, `cuello()` acerca la firma de Yohji Yamamoto
  (dato comprobado), `calzon()` y `noche()` (fuegos artificiales y tendedero) son dibujo propio; música propia: cumbia que se vuelve tambores. En la voz, "En Año Nuevo:"
  y "o dragón" salen mal: decir "Ya viene el Año Nuevo" y "o el dragón". Final con cierre: `out/dragon/estrena-dragon-final.mp4`.
  Programado en Instagram y Facebook para el 31 dic 2026 a las 14:00.
- `reyes.py`: reel de Día de Reyes **"Nunca puse mi equipo ni mi talla"** con Frenzy (30 dic 2026): pide "una jersey" y le traen calcetines, talla de bebé y la del
  rival; cierre "comenta tu equipo y tu talla" y 3x2. `noche()` (Reyes en camello), `carta()`, `regalo()` y `corona()` son dibujo propio; música bolero-cha propia. En la voz,
  "una jersey" sola sale mal: decir "una jersey de futbol". Final con cierre: `out/reyes/carta-a-los-reyes-final.mp4`.
  Programado en Instagram y Facebook para el 5 ene 2027 a las 19:20.
- `elevador.py`: reel **"¿Qué pasó en este elevador?"** con Frenzy y la Manchester United 98/99 (2 ene 2027): final de Champions 1999; el presidente de la UEFA bajó al 90 con el
  Bayern ganando y se perdió los dos goles. `mono()` (señor, llora, baila, patea), `puerta()`, `tiro()` y `cancha()` son dibujo propio; música: bossa de elevador que se corta con
  tambores en los goles. La jersey de la tienda es la de liga: decir "de esa temporada", nunca "la de la final". Los dos goles fueron con el pie. En la voz, "Esta es la jersey" y
  "en la espalda" salen mal: decir "Y así es la jersey de futbol" y "atrás, el número siete". Final con cierre: `out/elevador/el-elevador-1999-final.mp4`.
  Programado en Instagram y Facebook para el 3 ene 2027 a las 16:00.
- `kaka.py`: reel "La jersey del Balón de Oro".
- La voz clonada del dueño (Chatterbox) corre en el entorno temporal de la sesión. Siempre verificar con Whisper que
  se entienda; si una frase sale mal, cambiar la redacción, porque la voz siempre sale igual.
- Para publicar: subir el archivo a Hermoso con la URL raw de GitHub fijada a un commit, verificar que los bytes
  coincidan y luego `schedule_post`.

## Qué se hace viral (investigación del 21 dic 2026, detalle en ads/virales_investigacion.md)
1. **Una jersey icónica en 10 a 20 s**: Kaká Milan 06/07 aparece 3 veces en el top (4.1 M vistas).
2. **Dato histórico como gancho**: "Arsenal 2004: 38 partidos, 0 derrotas" (866 mil).
3. **Series animadas por partes**: "Parte 1" (3.2 M). La Parte 1 siempre tiene más vistas que la 2.
4. **Humor de aficionado mexicano y Liga MX**: es lo que más se comparte (24 mil compartidos).
5. **Ángulo regalo**: "el regalo perfecto sí existe" (6 mil compartidos).
6. **Posts de foto**: funcionan mejor la "evolución de la jersey" y las comparaciones de un equipo grande.
7. Las cuentas chicas también pegan: importa más el formato que los seguidores.
8. No hacer animaciones de 6 a 11 minutos ni polémicas como "las jerseys ya no duran".
9. **Técnica de retención "abrir y cerrar loops"** (reel de @seo.bros, 2.2 M vistas): cada frase responde la duda
   anterior y abre una nueva ("¿qué?", "¿por qué?"), así nadie se va. Usarla en los guiones de voz de los reels.

Ideas pendientes de esa investigación: reel de Kaká "La jersey del Balón de Oro", serie "Datos de jerseys", monitos
"Tipos de aficionados", Parte 3 de la caricatura, carrusel "Evolución de la jersey" y "¿Cuál es la mejor jersey de 2026?".
