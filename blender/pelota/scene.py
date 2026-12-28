import bpy, os, numpy as np
from mathutils import Vector
W, H, FPS, DUR, R, G = 1280, 720, 30, 3, .11, 9.81
N = int(round(DUR * FPS)); HITS = [15, 33, 43]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
sc = bpy.context.scene; rd = sc.render; cy = sc.cycles
rd.engine = 'CYCLES'; rd.resolution_x, rd.resolution_y, rd.fps = W, H, FPS; sc.frame_start, sc.frame_end = 0, N - 1
rd.filepath = os.path.join(os.getcwd(), 'build', 'f####'); rd.image_settings.file_format = 'PNG'
rd.use_motion_blur = True; rd.motion_blur_shutter = .5; rd.use_persistent_data = True
cy.samples = 28; cy.adaptive_threshold = .04; cy.use_denoising = True; cy.max_bounces = 4; cy.seed = 7
sc.view_settings.look = 'AgX - Medium High Contrast'

def mat(name, color, rough=.5, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    for k, v in {'Base Color': (*color, 1), 'Roughness': rough, **kw}.items(): b.inputs[k].default_value = v
    return m, m.node_tree, b
def add(op, loc, m, smooth=False, scale=(1, 1, 1), **kw):
    getattr(bpy.ops.mesh, f'primitive_{op}_add')(location=loc, **kw); o = bpy.context.object; o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False); o.data.materials.append(m)
    if smooth: bpy.ops.object.shade_smooth()
    return o
def bevel(o, w): b = o.modifiers.new('b', 'BEVEL'); b.width = w; b.segments = 3

wood, nt, bs = mat('wood', (.3, .13, .05), .38)
nd = lambda kind, **v: [n := nt.nodes.new('ShaderNode' + kind), [n.inputs[k].__setattr__('default_value', x) for k, x in v.items()]][0]
co, info, off, mp = nd('TexCoord'), nd('ObjectInfo'), nd('VectorMath'), nd('Mapping', Scale=(.9, 9, 9))
fine, ring, ramp, mixc, bump = nd('TexNoise', Scale=7, Detail=10, Roughness=.72, Distortion=.6), nd('TexNoise', Scale=1.1, Detail=3, Distortion=2.5), nd('ValToRGB'), nd('Mix'), nd('Bump', Strength=.16, Distance=.004)
off.operation = 'MULTIPLY_ADD'; off.inputs[1].default_value = (9, 7, 5); mixc.inputs[0].default_value = .45
e = ramp.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .33, (.05, .018, .007, 1), .66, (.36, .17, .07, 1)
for a, b in [(info.outputs['Random'], off.inputs[0]), (co.outputs['Object'], off.inputs[2]), (off.outputs[0], mp.inputs[0]), (mp.outputs[0], fine.inputs[0]), (mp.outputs[0], ring.inputs[0]),
             (fine.outputs[0], mixc.inputs[2]), (ring.outputs[0], mixc.inputs[3]), (mixc.outputs[0], ramp.inputs[0]), (ramp.outputs[0], bs.inputs['Base Color']), (fine.outputs[0], bump.inputs['Height']), (bump.outputs[0], bs.inputs['Normal'])]: nt.links.new(a, b)
for i in range(6): bevel(add('cube', (.35, -.5 + .2 * i, -.03), wood, size=1, scale=(3, .197, .06)), .004)
add('plane', (0, 0, -.8), mat('floor', (.05, .035, .03), .6)[0], size=14)
add('plane', (0, 3.4, 1), mat('wall', (.085, .05, .042), .9)[0], size=14, rotation=(np.pi / 2, 0, 0))
for x, z, r, s, c in [(-1.9, 1.5, .07, 26, (1, .52, .2)), (-1.2, 2.05, .05, 20, (1, .6, .3)), (.15, 1.75, .06, 18, (1, .48, .18)), (1.3, 1.35, .08, 24, (1, .55, .24)), (2.2, 1.95, .05, 20, (1, .62, .33)), (.95, .42, .05, 9, (1, .5, .2)), (-.95, .5, .055, 9, (1, .5, .2)), (-1.75, .22, .04, 7, (1, .6, .3)), (1.6, .3, .04, 7, (1, .6, .3)), (.4, .72, .035, 7, (1, .6, .3))]:
    m = mat('lamp', (0, 0, 0), **{'Emission Color': (*c, 1), 'Emission Strength': s})[0]; m.cycles.emission_sampling = 'NONE'; add('uv_sphere', (x, 3.1, z), m, radius=r)
for loc, size, power, c in [((-1.6, -1.2, 2.6), 1.1, 72, (1, .9, .78)), ((2.2, .9, 1.9), .8, 55, (1, .62, .38)), ((.6, -2.8, 1.2), 1.6, 16, (.6, .75, 1))]:
    l = bpy.data.lights.new('key', 'AREA'); l.size, l.energy, l.color = size, power, c; o = bpy.data.objects.new('key', l); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector((.2, 0, .2)) - o.location).to_track_quat('-Z', 'Y').to_euler()
w = sc.world = bpy.data.worlds.new('w'); w.color = (.012, .01, .012)

# vuelo entre piques, luego rueda y frena en el cuadro STOP
f = np.arange(N); STOP = 76; z = np.zeros(N); vx = np.zeros(N); t0 = HITS[0] / FPS
z[:HITS[0]] = G / 2 * (t0 ** 2 - (f[:HITS[0]] / FPS) ** 2)
for a, b in zip(HITS, HITS[1:]): u = f[a:b] / FPS; z[a:b] = G / 2 * (u - a / FPS) * (b / FPS - u)
for a, b, v in [(0, HITS[0], .55), (HITS[0], HITS[1], .46), (HITS[1], HITS[2], .38)]: vx[a:b] = v
vx[HITS[2]:STOP] = .32 * (1 - np.arange(STOP - HITS[2]) / (STOP - HITS[2]))
x = np.concatenate([[0], np.cumsum(vx)[:-1]]) / FPS - .32
sq = np.ones(N)
for h, k in zip(HITS, (.2, .11, .05)): sq[h] -= k; sq[h + 1] -= k * .35
rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig)
red, _, _ = mat('red', (.56, .003, .008), .32, **{'Coat Weight': .35, 'Coat Roughness': .12})
ball = add('uv_sphere', (0, 0, 0), red, True, radius=R, segments=96, ring_count=48)
seam = add('torus', (0, 0, 0), mat('seam', (.25, .002, .004), .5)[0], True, major_radius=R * .997, minor_radius=.0028, major_segments=128)
ball.parent = rig; seam.parent = ball; seam.rotation_euler = (.5, .35, 0)
def lp(a, sd): g = np.exp(-np.arange(-12, 13) ** 2 / (2 * sd ** 2)); return np.convolve(np.pad(a, 12, 'edge'), g / g.sum(), 'valid')
cx, cz = lp(x, 3), lp(np.clip(lp(z, 3) * .8, z - .1, z + .05), 1)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50; cam.data.dof.use_dof = True; cam.data.dof.focus_object = rig; cam.data.dof.aperture_fstop = 1.6
for i in range(N):
    s = i / (N - 1); s = s * s * (3 - 2 * s); tgt = Vector((cx[i], 0, R + cz[i]))
    rig.location = x[i], 0, z[i] + R * sq[i]; rig.scale = (sq[i] ** -.5, sq[i] ** -.5, sq[i]); ball.rotation_euler = 0, (x[i] - x[-1]) / R, 0
    cam.location = tgt + Vector((-.24 + .44 * s, -1.5 + .52 * s, .19 - .02 * s)); cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    for o, p in [(rig, 'location'), (rig, 'scale'), (ball, 'rotation_euler'), (cam, 'location'), (cam, 'rotation_euler')]: o.keyframe_insert(p, frame=i)
