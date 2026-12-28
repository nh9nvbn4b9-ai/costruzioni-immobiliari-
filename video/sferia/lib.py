"""Libreria Blender/Cycles per lo spot SFERIA (unità in metri, Z in alto)."""
import bpy, math, os, random, numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, 'tex')
MATS = {}

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c) + (1,)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()

def nt_new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); MATS[name] = m
    return m, nt, b

def pbr(name, col, rough=.5, metal=0, coat=0, sheen=0, emit=None, es=0, trans=0, ior=1.45, sss=0):
    m, nt, b = nt_new(name); I = b.inputs
    c = srgb(col) if isinstance(col, str) else col
    I['Base Color'].default_value = c; I['Roughness'].default_value = rough; I['Metallic'].default_value = metal
    I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .05
    I['Sheen Weight'].default_value = sheen; I['Transmission Weight'].default_value = trans; I['IOR'].default_value = ior
    if sss: I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = (.012, .005, .003); I['Subsurface Scale'].default_value = 1
    if emit: I['Emission Color'].default_value = srgb(emit); I['Emission Strength'].default_value = es
    return m

def link(nt, a, b): nt.links.new(a, b)
def node(nt, t, **k):
    n = nt.nodes.new(t)
    for a, v in k.items(): setattr(n, a, v)
    return n
def ramp(nt, fac, stops):
    r = node(nt, 'ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for el, (p, c) in zip(e, stops): el.position = p; el.color = srgb(c) if isinstance(c, str) else c
    link(nt, fac, r.inputs[0]); return r.outputs[0]
def coords(nt, scale=(1, 1, 1), rot=(0, 0, 0)):
    g = node(nt, 'ShaderNodeNewGeometry'); mp = node(nt, 'ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale; mp.inputs['Rotation'].default_value = rot
    link(nt, g.outputs['Position'], mp.inputs[0]); return mp.outputs[0]
def noise(nt, vec, scale, detail=6, rough=.55, dist=0):
    n = node(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = dist; link(nt, vec, n.inputs['Vector']); return n.outputs[0]
def bump(nt, b, h, s=.2, d=.01):
    n = node(nt, 'ShaderNodeBump'); n.inputs['Strength'].default_value = s; n.inputs['Distance'].default_value = d
    link(nt, h, n.inputs['Height']); link(nt, n.outputs[0], b.inputs['Normal'])
def rrough(nt, b, h, lo, hi):
    r = node(nt, 'ShaderNodeMapRange'); r.inputs['To Min'].default_value = lo; r.inputs['To Max'].default_value = hi
    link(nt, h, r.inputs[0]); link(nt, r.outputs[0], b.inputs['Roughness'])

def ph(name, base, size=2.0, rough_mul=1, bumpy=1, tint=None, rot=0):
    """Materiale da mappe Poly Haven (CC0) in tex/<base>_{diff,rough,nor}.jpg, proiezione a scatola in metri."""
    d = f'{TEX}/{base}_diff.jpg'
    if not os.path.exists(d): return None
    m, nt, b = nt_new(name); v = coords(nt, (1/size,)*3, (0, 0, rot))
    def im(suf, col):
        p = f'{TEX}/{base}_{suf}.jpg'
        if not os.path.exists(p): return None
        t = node(nt, 'ShaderNodeTexImage', projection='BOX', projection_blend=.1); t.image = bpy.data.images.load(p, check_existing=True)
        if not col: t.image.colorspace_settings.name = 'Non-Color'
        link(nt, v, t.inputs[0]); return t.outputs[0]
    c = im('diff', True)
    if tint:
        mx = node(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1
        link(nt, c, mx.inputs[6]); mx.inputs[7].default_value = srgb(tint); c = mx.outputs[2]
    link(nt, c, b.inputs['Base Color']); r = im('rough', False)
    if r:
        mm = node(nt, 'ShaderNodeMath', operation='MULTIPLY'); mm.inputs[1].default_value = rough_mul; link(nt, r, mm.inputs[0]); link(nt, mm.outputs[0], b.inputs['Roughness'])
    h = im('disp', False)
    if h: bump(nt, b, h, .5*bumpy, .008)
    return m

def wood(name, a, b_, rough=.35, axis='x', planks=None, coat=.1):
    m, nt, b = nt_new(name); s = {'x': (1, 9, 9), 'y': (9, 1, 9), 'z': (9, 9, 1)}[axis]
    v = coords(nt, s); n1 = noise(nt, v, 1.6, 8, .6, 1.5); col = ramp(nt, n1, [(.3, a), (.7, b_)])
    n2 = noise(nt, coords(nt, tuple(x*6 for x in s)), 4, 3)
    if planks:
        br = node(nt, 'ShaderNodeTexBrick'); br.offset = .37; I = br.inputs
        I['Color1'].default_value = (.55, .55, .55, 1); I['Color2'].default_value = (1.1, 1.1, 1.1, 1); I['Mortar'].default_value = (.12, .1, .08, 1)
        I['Scale'].default_value = 1; I['Mortar Size'].default_value = .0015; I['Brick Width'].default_value = planks[0]; I['Row Height'].default_value = planks[1]; I['Bias'].default_value = 0
        link(nt, coords(nt, (1, 1, 1), (0, 0, 0 if axis == 'x' else math.pi/2)), I['Vector'])
        mx = node(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = .75
        link(nt, col, mx.inputs[6]); link(nt, br.outputs[0], mx.inputs[7]); col = mx.outputs[2]
    link(nt, col, b.inputs['Base Color']); rrough(nt, b, n2, rough-.08, rough+.12); bump(nt, b, n2, .12, .002); b.inputs['Coat Weight'].default_value = coat
    return m

def marble(name, base, vein, scale=.7, rough=.08):
    m, nt, b = nt_new(name); v = coords(nt)
    n = noise(nt, v, scale, 12, .62, 2.2); a = node(nt, 'ShaderNodeMath', operation='SUBTRACT'); a.inputs[1].default_value = .5; link(nt, n, a.inputs[0])
    ab = node(nt, 'ShaderNodeMath', operation='ABSOLUTE'); link(nt, a.outputs[0], ab.inputs[0])
    c1 = ramp(nt, ab.outputs[0], [(0, vein), (.022, base)]); c2 = ramp(nt, noise(nt, v, scale*2.2, 8), [(.3, '#cfcac2'), (.65, '#ffffff')])
    mx = node(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = .5
    link(nt, c1, mx.inputs[6]); link(nt, c2, mx.inputs[7]); link(nt, mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = .3; return m

def fabric(name, a, b_, scale=260, bs=.5, sheen=.5):
    m, nt, b = nt_new(name); v = coords(nt); n = noise(nt, v, scale, 2); n2 = noise(nt, v, scale*.09, 4)
    link(nt, ramp(nt, n2, [(.3, a), (.7, b_)]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; b.inputs['Sheen Weight'].default_value = sheen
    bump(nt, b, n, bs, .004); return m

def plaster(name, a, b_, rough=.85):
    m, nt, b = nt_new(name); v = coords(nt); n = noise(nt, v, 1.3, 9, .6, .6)
    link(nt, ramp(nt, n, [(.25, a), (.75, b_)]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; bump(nt, b, noise(nt, v, 18, 6), .08, .01); return m

def archglass(name, tint='#f2f7f8', refl=1.0):
    """Vetro architettonico: trasparente per la luce, riflessi Fresnel."""
    m, nt, b = nt_new(name); nt.nodes.remove(b); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    t = node(nt, 'ShaderNodeBsdfTransparent'); t.inputs[0].default_value = srgb(tint); g = node(nt, 'ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = 0
    f = node(nt, 'ShaderNodeFresnel'); ge = node(nt, 'ShaderNodeNewGeometry'); io = node(nt, 'ShaderNodeMapRange'); io.inputs['To Min'].default_value = 1.45; io.inputs['To Max'].default_value = 1/1.45; link(nt, ge.outputs['Backfacing'], io.inputs[0]); link(nt, io.outputs[0], f.inputs[0]); mx = node(nt, 'ShaderNodeMixShader')
    mm = node(nt, 'ShaderNodeMath', operation='MULTIPLY'); mm.inputs[1].default_value = refl; link(nt, f.outputs[0], mm.inputs[0])
    link(nt, mm.outputs[0], mx.inputs[0]); link(nt, t.outputs[0], mx.inputs[1]); link(nt, g.outputs[0], mx.inputs[2]); link(nt, mx.outputs[0], out.inputs[0]); return m

def add(ob, mat=None):
    bpy.context.scene.collection.objects.link(ob)
    if mat: ob.data.materials.append(MATS[mat] if isinstance(mat, str) else mat)
    return ob
def meshob(name, v, f, mat=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.update()
    if smooth: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    return add(bpy.data.objects.new(name, me), mat)
def box(x0, y0, z0, x1, y1, z1, mat, bev=0, seg=3, sub=0, name='box'):
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = meshob(name, v, f, mat)
    if bev:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = seg; o.data.polygons.foreach_set('use_smooth', [True]*6)
        w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = False
    return o
def lathe(cx, cy, prof, mat, n=64, name='lathe'):
    v = [(cx+r*math.cos(2*math.pi*i/n), cy+r*math.sin(2*math.pi*i/n), z) for r, z in prof for i in range(n)]
    f = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
    f += [tuple(range(n))[::-1], tuple((len(prof)-1)*n+i for i in range(n))]
    o = meshob(name, v, f, mat, True); e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(40); return o
def cyl(cx, cy, z0, z1, r, mat, n=48): return lathe(cx, cy, [(r, z0), (r, z1)], mat, n)
def sphere(c, r, mat, seg=48):
    prof = [(max(1e-4, r*math.sin(math.pi*i/24)), c[2]-r*math.cos(math.pi*i/24)) for i in range(25)]
    return lathe(c[0], c[1], prof, mat, seg)
def cushion(x0, y0, z0, x1, y1, z1, mat, puff=.25, rot=None, seed=0):
    """Cuscino morbido: griglia rigonfia con pieghe leggere."""
    n = 28; rnd = np.random.RandomState(seed); ph_ = rnd.rand(6)*6.28; hx, hy, hz = (x1-x0)/2, (y1-y0)/2, (z1-z0)/2; c = Vector(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); V = []; F = []
    ax = int(np.argmin([hx, hy, hz])); H = [hx, hy, hz]; o = [i for i in range(3) if i != ax]
    for s in (-1, 1):
        for i in range(n+1):
            for j in range(n+1):
                u, w = -1+2*i/n, -1+2*j/n; e = ((1-abs(u)**5)*(1-abs(w)**5))**.42
                p = [0, 0, 0]; wr = .035*math.sin(5*u+ph_[0]+2*w)*math.sin(4*w+ph_[1]); q = 1-puff*.12*(abs(u*w)**2)
                p[o[0]] = u*H[o[0]]*q; p[o[1]] = w*H[o[1]]*q; p[ax] = s*H[ax]*(e*(1-puff*.35+puff*.6*(1-u*u)*(1-w*w))+wr*e); V.append(Vector(p))
    N = (n+1)**2
    for s in range(2):
        for i in range(n):
            for j in range(n):
                a = s*N+i*(n+1)+j; q = (a, a+1, a+n+2, a+n+1); F.append(q if s else q[::-1])
    if rot: V = [rot @ p for p in V]
    ob = meshob('cush', [p+c for p in V], F, mat, True); w = ob.modifiers.new('w', 'WELD'); w.merge_threshold = .002; r = ob.modifiers.new('r', 'REMESH') if False else None
    return ob
def tube(pts, r, mat, cyclic=False, name='tube'):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 5; s = cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_cyclic_u = cyclic; s.use_smooth = True; return add(bpy.data.objects.new(name, cu), mat)
def area(loc, look, w, h, power, col=(1, .9, .78), spread=180, vis=False):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size = w; l.size_y = h; l.energy = power; l.color = col; l.spread = math.radians(spread)
    o = add(bpy.data.objects.new('a', l)); o.location = loc; o.rotation_euler = (Vector(look)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = vis; return o
def spot(loc, look, power, angle=50, col=(1, .86, .68), blend=.7, r=.03):
    l = bpy.data.lights.new('s', 'SPOT'); l.energy = power; l.spot_size = math.radians(angle); l.spot_blend = blend; l.color = col; l.shadow_soft_size = r
    o = add(bpy.data.objects.new('s', l)); o.location = loc; o.rotation_euler = (Vector(look)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def camera(lens=24, fstop=None, focus=3):
    c = bpy.data.cameras.new('cam'); c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.lens = lens; c.clip_end = 6000; c.clip_start = .01
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus
    o = add(bpy.data.objects.new('cam', c)); bpy.context.scene.camera = o; return o
def aim(cam, loc, look, roll=0):
    cam.location = loc; q = (Vector(look)-Vector(loc)).to_track_quat('-Z', 'Y'); cam.rotation_euler = (q @ __import__('mathutils').Quaternion((0, 0, 1), roll)).to_euler()
def setup(w, h, spp=48, bounces=6, view='AgX', look='AgX - Medium High Contrast', exposure=0):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = min(bounces, 5); c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 3; c.transparent_max_bounces = 10
    c.sample_clamp_indirect = 4; c.caustics_reflective = False; c.caustics_refractive = False; c.blur_glossy = 1; c.use_light_tree = False
    s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.render.fps = 24; s.render.use_persistent_data = True
    s.view_settings.view_transform = view; s.view_settings.look = look; s.view_settings.exposure = exposure; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 96
def shoot(path, frame=None):
    s = bpy.context.scene
    if frame is not None: s.frame_set(frame)
    s.render.filepath = path; bpy.ops.render.render(write_still=True)
def ease(t): t = max(0, min(1, t)); return t*t*t*(t*(6*t-15)+10)
def lerp(a, b, t): return a+(b-a)*t
