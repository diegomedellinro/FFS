import bpy, os, numpy as np
from mathutils import Vector
W, H, FPS, DUR, R, G = 1080, 1920, 30, 3, .11, 9.81
N = int(round(DUR * FPS)); HITS = [10, 24, 33]; STOP = 54; ON = 41; HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
sc = bpy.context.scene; rd = sc.render; cy = sc.cycles
rd.engine = 'CYCLES'; rd.resolution_x, rd.resolution_y, rd.fps = W, H, FPS; sc.frame_start, sc.frame_end = 0, N - 1
rd.filepath = os.path.join(os.getcwd(), 'build', 'f####'); rd.image_settings.file_format = 'PNG'
rd.resolution_percentage = 80; rd.use_motion_blur = True; rd.motion_blur_shutter = .5; rd.use_persistent_data = True
cy.samples = 16; cy.adaptive_threshold = .08; cy.use_denoising = True; cy.max_bounces = 3; cy.seed = 7
sc.view_settings.view_transform = 'Standard'

def mat(name, color, rough=.5, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    for k, v in {'Base Color': (*color, 1), 'Roughness': rough, **kw}.items(): b.inputs[k].default_value = v
    return m, m.node_tree, b
def add(op, loc, m, **kw):
    getattr(bpy.ops.mesh, f'primitive_{op}_add')(location=loc, **kw); o = bpy.context.object; o.data.materials.append(m); return o

add('plane', (0, 0, 0), mat('floor', (.006, .004, .005), .17)[0], size=12)
add('plane', (0, 1.5, 0), mat('wall', (.007, .004, .005), .8)[0], size=12, rotation=(np.pi / 2, 0, 0))
# balon: icosaedro truncado, cada vertice pertenece a la cara con mayor n.p/d
leather, nt, bs = mat('leather', (1, 1, 1), .36, **{'Coat Weight': .3, 'Coat Roughness': .15})
ball = add('ico_sphere', (0, 0, 0), leather, radius=1, subdivisions=8); me = ball.data
P = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); P /= np.linalg.norm(P, axis=1)[:, None]
g = (1 + 5 ** .5) / 2; ico = np.array([v for a in (-1, 1) for b in (-g, g) for v in [(0, a, b), (a, b, 0), (b, 0, a)]]) / (1 + g * g) ** .5
hexa = np.array([ico[i] + ico[j] + ico[k] for i in range(12) for j in range(i) for k in range(j) if min(ico[i] @ ico[j], ico[j] @ ico[k], ico[i] @ ico[k]) > .4]); hexa /= np.linalg.norm(hexa, axis=1)[:, None]
S = P @ np.concatenate([ico / 2.32744, hexa / 2.26728]).T; top = np.sort(S, 1)[:, -2:]; gap = top[:, 1] - top[:, 0]; pent = S.argmax(1) < 12
seam = np.exp(-(gap / .0065) ** 2); puff = 1 - np.exp(-gap / .05)
me.vertices.foreach_set('co', (P * (R * (.985 - .022 * seam + .015 * puff))[:, None]).ravel()); bpy.ops.object.shade_smooth()
col = np.where(pent[:, None], (.42, .002, .006, 1), (.78, .76, .75, 1)) * (1 - .9 * seam[:, None]); col[:, 3] = 1
me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', col.ravel())
va = nt.nodes.new('ShaderNodeVertexColor'); va.layer_name = 'c'; nt.links.new(va.outputs[0], bs.inputs['Base Color'])

# logo de neon: emision sumada sobre transparente, el negro del archivo desaparece
neon = bpy.data.materials.new('neon'); neon.use_nodes = True; nt = neon.node_tree; nt.nodes.clear()
tx, em, tr, ad, out = [nt.nodes.new('ShaderNode' + k) for k in ('TexImage', 'Emission', 'BsdfTransparent', 'AddShader', 'OutputMaterial')]
tx.image = bpy.data.images.load(os.path.join(HERE, '../../ads/src/logo_ff.png'))
for a, b in [(tx.outputs[0], em.inputs[0]), (em.outputs[0], ad.inputs[0]), (tr.outputs[0], ad.inputs[1]), (ad.outputs[0], out.inputs[0])]: nt.links.new(a, b)
add('plane', (0, .5, .63), neon, size=1.02, rotation=(np.pi / 2, 0, 0))
def light(loc, tgt, size, power, c):
    l = bpy.data.lights.new('l', 'AREA'); l.size, l.energy, l.color = size, power, c; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(tgt) - o.location).to_track_quat('-Z', 'Y').to_euler(); o.visible_glossy = size < 1; return l
light((-1, -1.1, 1.7), (0, 0, .2), .7, 26, (1, .93, .88)); light((.9, .35, .7), (0, 0, .2), .5, 14, (1, .05, .04)); light((-.9, .3, .5), (0, 0, .2), .4, 7, (1, .05, .04))
glow = light((0, .75, .62), (0, 1.5, .62), 1.1, 1, (1, .02, .025))

f = np.arange(N); z = np.zeros(N); vx = np.zeros(N); t0 = HITS[0] / FPS
z[:HITS[0]] = G / 2 * (t0 ** 2 - (f[:HITS[0]] / FPS) ** 2)
for a, b in zip(HITS, HITS[1:]): u = f[a:b] / FPS; z[a:b] = G / 2 * (u - a / FPS) * (b / FPS - u)
for a, b, v in zip([0] + HITS[:2], HITS, (.42, .36, .3)): vx[a:b] = v
vx[HITS[2]:STOP] = .27 * (1 - np.arange(STOP - HITS[2]) / (STOP - HITS[2]))
x = np.concatenate([[0], np.cumsum(vx)[:-1]]) / FPS; x -= x[-1]
sq = np.ones(N); I = np.zeros(N)
for h, k, a in zip(HITS, (.2, .13, .07), (.14, .22, .3)): sq[h] -= k; sq[h + 1] -= k * .35; I[h:] = np.maximum(I[h:], a * np.exp(-(f[h:] - h) / 1.8))
I[38] = .5; I[39:ON] = .03; I[ON:] = 1.1 + .7 * np.exp(-(f[ON:] - ON) / 3)
rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig); ball.parent = rig
def lp(a, sd): g = np.exp(-np.arange(-12, 13) ** 2 / (2 * sd ** 2)); return np.convolve(np.pad(a, 12, 'edge'), g / g.sum(), 'valid')
cx, cz = lp(x, 3), lp(np.clip(lp(z, 3) * .8, z - .12, z + .08), 1.1)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50
near, far = Vector((-.12, -1.25, .3)), Vector((0, -1.95, .42))
for i in range(N):
    s = np.clip((i - 14) / 34, 0, 1); s = s * s * s * (s * (6 * s - 15) + 10); p = (i / N) * .1 * s
    a = Vector((cx[i], 0, R + cz[i])); rig.location = x[i], 0, z[i] + R * sq[i]; rig.scale = sq[i] ** -.5, sq[i] ** -.5, sq[i]
    ball.rotation_euler = .35, x[i] / R, .2; cam.location = (Vector((cx[i] * .6, 0, cz[i] * .6)) + near).lerp(far + Vector((0, p, 0)), s)
    cam.rotation_euler = (a.lerp(Vector((0, 0, .42)), s) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    em.inputs[1].default_value = I[i]; glow.energy = 3 + 26 * I[i]
    for o, q in [(rig, 'location'), (rig, 'scale'), (ball, 'rotation_euler'), (cam, 'location'), (cam, 'rotation_euler'), (em.inputs[1], 'default_value'), (glow, 'energy')]: o.keyframe_insert(q, frame=i)
