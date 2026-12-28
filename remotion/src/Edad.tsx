// "Tu primera jersey dice tu edad": carrusel 3D de jerseys de la tienda con Frenzy. Un equipo = una entrada en EQUIPOS + su carpeta en public/.
import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import barca from './edad.json';
import madrid from './edad_madrid.json';

const ROJO = '#e2141f';
const ORO = 'linear-gradient(180deg,#ffe88a,#f0a01c)';
type Jersey = {k: string; temporada: string; anio: string; frase: string; w: number; back?: boolean; foto?: string; en: number};
type Equipo = {dir: string; t: {st: number[]; dur: number[]; n: number}; franjas: [string, string]; titulo: string; cierre: string; jerseys: Jersey[]};

const JERSEYS_BARCA: Jersey[] = [
	{k: '1999', temporada: '99/00', anio: '1999', frase: 'YA PAGAS LA RENTA', w: 640, back: true, en: 0.64},
	{k: '2006', temporada: '05/06', anio: '2006', frase: 'VISTE A RONALDINHO', w: 700, back: true, en: 0.5},
	{k: '2009', temporada: '08/09', anio: '2009', frase: 'LOS VISTE GANAR TODO', w: 620, foto: '2009_c.jpg', en: 0.5},
	{k: '2011', temporada: '10/11', anio: '2011', frase: 'TU ÍDOLO ERA MESSI', w: 680, foto: '2011_b.jpg', en: 0.5},
	{k: '2016', temporada: '15/16', anio: '2015', frase: 'IBAS A LA ESCUELA', w: 600, back: true, en: 0.5},
	{k: '2027', temporada: '26/27', anio: '2026', frase: 'PÍDELE PERMISO A TU MAMÁ', w: 700, back: true, en: 0.38},
];

const JERSEYS_MADRID: Jersey[] = [
	{k: '2009', temporada: '09/10', anio: '2009', frase: 'YA TE DUELE LA ESPALDA', w: 700, back: true, en: 0.39},
	{k: '2014', temporada: '13/14', anio: '2014', frase: 'GRITASTE EL GOL DE RAMOS', w: 690, foto: '2014_c.jpg', en: 0.52},
	{k: '2015', temporada: '14/15', anio: '2015', frase: 'LA USABAS EN EL RECREO', w: 570, back: true, en: 0.33},
	{k: '2017', temporada: '16/17', anio: '2017', frase: 'ESTABAS EN LA SECUNDARIA', w: 630, foto: '2017_c.jpg', en: 0.27},
	{k: '2018', temporada: '17/18', anio: '2018', frase: 'LLORASTE POR CRISTIANO', w: 610, back: true, en: 0.46},
	{k: '2026', temporada: '26/27', anio: '2026', frase: 'PONTE A HACER LA TAREA', w: 640, foto: '2026_c.jpg', en: 0.44},
];

export const EQUIPOS: Record<'barca' | 'madrid', Equipo> = {
	barca: {dir: 'edad', t: barca, franjas: ['#a50044', '#004d98'], titulo: 'TU PRIMERA JERSEY DEL BARÇA', cierre: 'Y ETIQUETA AL MÁS VIEJO DEL GRUPO', jerseys: JERSEYS_BARCA},
	madrid: {dir: 'edad_madrid', t: madrid, franjas: ['#5b3a8c', '#c9a227'], titulo: 'TU PRIMERA JERSEY DEL MADRID', cierre: 'Y ETIQUETA A TU AMIGO MADRIDISTA', jerseys: JERSEYS_MADRID},
};
const Eq = React.createContext<Equipo>(EQUIPOS.barca);
const useEq = () => {
	const {dir, t, jerseys, ...e} = React.useContext(Eq);
	return {...e, dir, t, JERSEYS: jerseys};
};

const fuentes = delayRender('fuentes');
Promise.all(
	[['Anton', 'Anton.ttf'], ['MontB', 'MontB.ttf']].map(async ([n, f]) => {
		const face = new FontFace(n, `url(${staticFile(f)})`);
		await face.load();
		document.fonts.add(face);
	}),
).then(() => continueRender(fuentes));

const useS = () => useCurrentFrame() / useVideoConfig().fps;
const suave = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)} as const;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const useEntra = (seg: number, damping = 14) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	return spring({frame: f - seg * fps, fps, config: {damping, stiffness: 130, mass: 0.8}});
};

const Fondo: React.FC = () => {
	const {franjas} = useEq();
	const s = useS();
	return (
		<AbsoluteFill style={{background: '#070708', overflow: 'hidden'}}>
			<AbsoluteFill
				style={{
					opacity: 0.2,
					transform: 'rotate(12deg) scale(1.5)',
					background: `repeating-linear-gradient(90deg,${franjas[0]} 0 135px,${franjas[1]} 135px 270px)`,
					backgroundPositionX: s * 40,
				}}
			/>
			<AbsoluteFill style={{background: `radial-gradient(circle at 50% 44%, rgba(226,20,31,${0.62 + 0.08 * Math.sin(s * 2)}) 0%, rgba(120,8,16,.35) 32%, rgba(5,5,7,.95) 74%)`}} />
		</AbsoluteFill>
	);
};

// ángulo del carrusel: gira en el gancho, se detiene en cada jersey y vuelve a girar al final
const giro = (s: number, t: Equipo['t']) => {
	let r = interpolate(s, [0, t.st[1] - 0.35], [-400, -60], {...clamp, easing: Easing.out(Easing.quad)});
	for (let i = 0; i < 6; i++) r += interpolate(s, [t.st[i + 1] - 0.35, t.st[i + 1] + 0.3], [0, 60], suave);
	r += Math.max(0, s - t.st[7] + 0.2) ** 1.25 * 62;
	return r;
};

const Carrusel: React.FC = () => {
	const {t, dir, JERSEYS} = useEq();
	const s = useS();
	const r = giro(s, t);
	const fin = interpolate(s, [t.st[7] - 0.3, t.st[7] + 0.4], [0, 1], suave);
	const gancho = interpolate(s, [t.st[1] - 0.4, t.st[1] + 0.2], [1, 0], suave);
	const chico = Math.max(fin, gancho);
	const R = 640;
	const P = 1900; // perspectiva calculada a mano: el 3D anidado del navegador recorta imágenes
	return (
		<AbsoluteFill style={{isolation: 'isolate'}}>
			{JERSEYS.map((j, i) => {
				const a = ((i * 60 - r) * Math.PI) / 180;
				const z = Math.cos(a);
				const t0 = t.st[i + 1];
				const frente = Math.max(0, z) ** 3;
				const flip = j.back ? interpolate(s, [t0 + 0.95, t0 + 1.55], [0, 180], suave) + interpolate(s, [t.st[i + 2] - 0.35, t.st[i + 2] + 0.2], [0, 180], suave) : 0;
				const ang = flip + (1 - Math.abs(z)) * 38 * Math.sign(Math.sin(a)) + 7 * Math.sin(s * 1.7 + i) * frente;
				const atras = j.back && Math.cos((ang * Math.PI) / 180) < 0;
				const k = P / (P + R + 330 * chico - z * R);
				const x = 540 + (Math.sin(a) * R - (j.foto ? 110 * interpolate(s, [t0 + 1, t0 + 1.4], [0, 1], suave) * (1 - fin) * frente : 0)) * k;
				const y = 835 - 150 * (1 - z) * k * (0.55 + 0.45 * chico) + 8 * Math.sin(s * 2.1 + i);
				return (
					<div key={j.k} style={{position: 'absolute', left: x, top: y, zIndex: Math.round(z * 100) + 200}}>
						<Img
							src={staticFile(`${dir}/${j.k}_${atras ? 'b' : 'f'}.png`)}
							style={{
								display: 'block',
								width: j.w,
								transform: `translate(-50%,-50%) scale(${k}) perspective(${P}px) rotateY(${ang}deg) ${atras ? 'scaleX(-1)' : ''}`,
								filter: `brightness(${interpolate(z, [-1, 0.4, 1], [0.22, 0.42 + 0.25 * chico, 1])}) drop-shadow(0 24px 34px rgba(0,0,0,.65))`,
							}}
						/>
					</div>
				);
			})}
		</AbsoluteFill>
	);
};

// año gigante tipo odómetro
const Anio: React.FC = () => {
	const {t, JERSEYS} = useEq();
	const s = useS();
	const e = useEntra(t.st[1] - 0.2);
	const sale = interpolate(s, [t.st[7] - 0.3, t.st[7]], [1, 0], clamp);
	const alto = 300;
	const i = JERSEYS.findIndex((_, q) => s < t.st[q + 2] - 0.3);
	const cual = i < 0 ? 5 : i;
	return (
		<div style={{position: 'absolute', top: 110, width: '100%', opacity: Math.min(1, e) * sale, transform: `translateY(${(1 - e) * -200}px)`}}>
			<div style={{display: 'flex', justifyContent: 'center', height: alto, overflow: 'hidden', filter: 'drop-shadow(0 10px 18px rgba(0,0,0,.6))'}}>
				{[0, 1, 2, 3].map((d) => {
					let y = Number(JERSEYS[0].anio[d]);
					for (let q = 1; q < 6; q++) {
						const paso = Number(JERSEYS[q].anio[d]) - Number(JERSEYS[q - 1].anio[d]);
						y += paso * interpolate(s, [t.st[q + 1] - 0.35 + d * 0.05, t.st[q + 1] + 0.3 + d * 0.05], [0, 1], suave);
					}
					return (
						<div key={d} style={{width: 168, height: alto, position: 'relative'}}>
							{Array.from({length: 10}, (_, n) => (
								<div key={n} style={{position: 'absolute', top: (n - y) * alto, width: '100%', height: alto, lineHeight: `${alto}px`, textAlign: 'center', fontFamily: 'Anton', fontSize: 280, color: 'white'}}>
									{n}
								</div>
							))}
						</div>
					);
				})}
			</div>
			<div style={{margin: '6px auto 0', width: 'fit-content', padding: '8px 34px', borderRadius: 40, background: ROJO, color: 'white', fontFamily: 'Anton', fontSize: 46}}>
				TEMPORADA {JERSEYS[cual].temporada}
			</div>
		</div>
	);
};

const Foto: React.FC<{i: number; src: string}> = ({i, src}) => {
	const {t, dir} = useEq();
	const s = useS();
	const e = useEntra(t.st[i + 1] + 1.1, 11);
	const sale = interpolate(s, [t.st[i + 2] - 0.4, t.st[i + 2] - 0.15], [1, 0], clamp);
	if (e * sale < 0.01) return null;
	return (
		<Img
			src={staticFile(`${dir}/${src}`)}
			style={{position: 'absolute', left: 640, top: 760, width: 370, height: 370, borderRadius: 185, objectFit: 'cover', border: '10px solid white', outline: `10px solid ${ROJO}`, boxShadow: '0 20px 50px rgba(0,0,0,.7)', transform: `scale(${e * sale}) rotate(${(1 - e) * 40}deg)`}}
		/>
	);
};

const Palabras: React.FC<{txt: string; desde: number; hasta?: number; top: number; max?: number; oro?: boolean; paso?: number}> = ({txt, desde, hasta = 999, top, max = 170, oro, paso = 0.1}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const s = f / fps;
	if (s < desde - 0.02 || s > hasta) return null;
	const size = Math.min(max, 2150 / txt.length);
	const sale = interpolate(s, [hasta - 0.15, hasta], [1, 0], clamp);
	return (
		<div style={{position: 'absolute', top, width: '100%', display: 'flex', justifyContent: 'center', gap: size * 0.24, opacity: sale, filter: 'drop-shadow(0 8px 14px rgba(0,0,0,.9)) drop-shadow(0 0 4px rgba(0,0,0,.8))'}}>
			{txt.split(' ').map((p, i) => {
				const e = desde < 0 ? 1 : spring({frame: f - (desde + i * paso) * fps, fps, config: {damping: 12, stiffness: 170, mass: 0.7}});
				return (
					<span key={i} style={{display: 'inline-block', fontFamily: 'Anton', fontSize: size, lineHeight: 1.25, padding: '0.2em 0.02em 0', marginTop: '-0.2em', transform: `translateY(${(1 - e) * 90}px) scale(${0.6 + 0.4 * e})`, opacity: Math.min(1, e * 1.5), ...(oro ? {backgroundImage: ORO, WebkitBackgroundClip: 'text', color: 'transparent'} : {color: 'white'})}}>
						{p}
					</span>
				);
			})}
		</div>
	);
};

const Frenzy: React.FC = () => {
	const {t, dir} = useEq();
	const f = useCurrentFrame();
	const s = f / 30;
	const i = Math.max(0, t.st.filter((x) => s >= x - 0.1).length - 1);
	const e = i === 0 ? 1 : spring({frame: f - (t.st[i] - 0.1) * 30, fps: 30, config: {damping: 11, stiffness: 170, mass: 0.7}});
	return <Img src={staticFile(`${dir}/frenzy/${String(f).padStart(4, '0')}.webp`)} style={{position: 'absolute', left: 210, top: 1165, width: 660, WebkitMaskImage: 'linear-gradient(90deg,transparent 0,black 9%)', transformOrigin: '50% 80%', transform: `scale(${0.94 + 0.06 * e}) translateY(${(1 - e) * 30}px)`}} />;
};

const Sello: React.FC<{txt: string; desde: number; top: number}> = ({txt, desde, top}) => {
	const e = useEntra(desde);
	return <div style={{position: 'absolute', top, left: 540, transform: `translateX(-50%) translateY(${(1 - e) * 300}px)`, opacity: Math.min(1, e * 2), whiteSpace: 'nowrap', background: ROJO, color: 'white', fontFamily: 'Anton', fontSize: 58, padding: '10px 40px', borderRadius: 22, boxShadow: '0 0 40px rgba(226,20,31,.7)'}}>{txt}</div>;
};

const Reel: React.FC = () => {
	const {t, dir, titulo, cierre, JERSEYS} = useEq();
	return (
	<AbsoluteFill>
		<Fondo />
		<Carrusel />
		<Anio />
		{JERSEYS.map((j, i) => (j.foto ? <Foto key={j.k} i={i} src={j.foto} /> : null))}
		<Frenzy />
		<Palabras txt={titulo} desde={-1} hasta={t.st[1] - 0.25} top={150} max={92} />
		<Palabras txt="DICE TU EDAD" desde={-1} hasta={t.st[1] - 0.25} top={265} max={190} oro />
		{JERSEYS.map((j, i) => (
			<Palabras key={j.k} txt={j.frase} desde={t.st[i + 1] + j.en * t.dur[i + 1]} hasta={t.st[i + 2] - 0.2} top={1150} max={150} oro />
		))}
		<Palabras txt="COMENTA TU AÑO" desde={t.st[7]} top={140} max={165} oro />
		<Palabras txt={cierre} desde={t.st[7] + 0.45 * t.dur[7]} top={345} max={84} paso={0.07} />
		<Sello txt="footballfrenzyshop.store" desde={t.st[7] + t.dur[7]} top={1110} />
		<Sello txt="3X2 HASTA EL 25 DE ENERO" desde={t.st[7] + t.dur[7] + 0.2} top={1236} />
		<Audio src={staticFile(`${dir}/audio.wav`)} />
	</AbsoluteFill>
);
};

export const Edad: React.FC<{equipo: 'barca' | 'madrid'}> = ({equipo}) => (
	<Eq.Provider value={EQUIPOS[equipo]}>
		<Reel />
	</Eq.Provider>
);
