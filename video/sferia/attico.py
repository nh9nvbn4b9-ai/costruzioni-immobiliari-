"""Attico di lusso: soggiorno a doppia altezza, cucina, camera, bagno, terrazza con piscina, città al crepuscolo."""
from lib import *
import lib
H = 5.8      # altezza soggiorno
def P(name, base, fallback, **k):
    m = ph(name, base, **k)
    return m or fallback()
def materials():
    P('floor', 'floor', lambda: wood('floor', '#8a6a4a', '#b08d66', .28, 'y', (2.4, .22)), size=2.6, rough_mul=.75)
    P('walnut', 'walnut', lambda: wood('walnut', '#3a2415', '#6a452b', .38, 'z'), size=1.6)
    P('stone', 'stone', lambda: plaster('stone', '#a79c8d', '#c9bfb0', .5), size=2.4)
    P('wall', 'wall', lambda: plaster('wall', '#cfc6b9', '#ded7cc'), size=3, bumpy=.4)
    P('deck', 'deck', lambda: plaster('deck', '#8d857a', '#a59c90', .45), size=2.4)
    P('boucle', 'boucle', lambda: fabric('boucle', '#d8d0c3', '#efe9df', 190, .9), size=.5, tint='#fff6ea')
    marble('marble', '#eceae6', '#a39a8c', .55); marble('dark', '#17181b', '#6e5a3c', .4, .1)
    fabric('wool', '#4a443e', '#635b52', 160, .8); fabric('ochre', '#8f6a35', '#a87f45'); fabric('navy', '#1c2740', '#27344f'); fabric('linen', '#ddd6ca', '#f2ede4', 420, .25)
    fabric('rug', '#c0b6a8', '#cbc1b3', 90, 1); pbr('ceil', '#cfc8bd', .9); pbr('black', '#0d0d0f', .35, .2); pbr('brass', '#c9a15a', .22, 1); pbr('steel', '#b9bcc0', .25, 1); pbr('ceramic', '#f3f0ea', .12, coat=.5)
    fabric('maglione', '#131b2e', '#1d2840', 210, 1.0, .8)
    pbr('glow', '#ffffff', emit='#ffd9a3', es=14); pbr('glowsoft', '#ffffff', emit='#ffcf94', es=5); pbr('fire', '#ffffff', emit='#ff8a2b', es=22)
    archglass('glass'); archglass('rail', '#eaf3f3'); pbr('leaf', '#2c4a22', .45, coat=.15); pbr('leaf2', '#4b6b33', .45); pbr('trunk', '#5a4634', .9); pbr('soil', '#1b1410', 1)
    m, nt, b = nt_new('art'); v = coords(nt, (1, .35, .5)); link(nt, ramp(nt, noise(nt, v, 1.1, 9, .55, 2.5), [(.3, '#0f1a2e'), (.45, '#24406a'), (.52, '#e3bc69'), (.58, '#e9dfcf'), (.75, '#c9b79d')]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .7
    w, nt, b = nt_new('water'); b.inputs['Base Color'].default_value = srgb('#0d3a48'); b.inputs['Roughness'].default_value = .02; b.inputs['Coat Weight'].default_value = 1
    b.inputs['Emission Color'].default_value = srgb('#1f8fa6'); b.inputs['Emission Strength'].default_value = .35; bump(nt, b, noise(nt, coords(nt), 2.2, 3), .1, .05)

def world(rot=0, strength=1.0):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    tc = node(nt, 'ShaderNodeTexCoord'); hd = f'{TEX}/sky.hdr'
    if os.path.exists(hd):
        e = node(nt, 'ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(hd, check_existing=True); mp = node(nt, 'ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = rot
        link(nt, tc.outputs['Generated'], mp.inputs[0]); link(nt, mp.outputs[0], e.inputs[0]); link(nt, e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength; return
    sx = node(nt, 'ShaderNodeSeparateXYZ'); link(nt, tc.outputs['Generated'], sx.inputs[0])
    sky = ramp(nt, sx.outputs[2], [(0, '#e8955a'), (.035, '#f0a868'), (.11, '#c98a86'), (.26, '#5f6f9c'), (.6, '#1f2f57'), (1, '#101a38')])
    mp = node(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.4, 1.4, 9); link(nt, tc.outputs['Generated'], mp.inputs[0])
    cl = noise(nt, mp.outputs[0], 1.7, 10, .6, .5); mk = ramp(nt, cl, [(.48, (0, 0, 0, 1)), (.72, (1, 1, 1, 1))])
    cc = ramp(nt, sx.outputs[2], [(0, '#ffb070'), (.12, '#e79a83'), (.35, '#6d6c92'), (1, '#27335a')])
    mx = node(nt, 'ShaderNodeMix', data_type='RGBA'); link(nt, mk, mx.inputs[0]); link(nt, sky, mx.inputs[6]); link(nt, cc, mx.inputs[7]); link(nt, mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = .85*strength

def city(seed=4, ground=-135):
    """Skyline: palazzi strumentati in un'unica mesh, finestre accese procedurali, foschia atmosferica con la distanza."""
    m, nt, b = nt_new('city'); g = node(nt, 'ShaderNodeNewGeometry'); s = node(nt, 'ShaderNodeSeparateXYZ'); link(nt, g.outputs['Position'], s.inputs[0]); n = node(nt, 'ShaderNodeSeparateXYZ'); link(nt, g.outputs['Normal'], n.inputs[0])
    def M(op, a, b_=None):
        k = node(nt, 'ShaderNodeMath', operation=op)
        for i, x in enumerate((a, b_)):
            if x is None: continue
            if isinstance(x, (int, float)): k.inputs[i].default_value = x
            else: link(nt, x, k.inputs[i])
        return k.outputs[0]
    ax = M('ABSOLUTE', n.outputs[0]); u = M('ADD', M('MULTIPLY', s.outputs[1], ax), M('MULTIPLY', s.outputs[0], M('SUBTRACT', 1, ax)))
    cu, cz = M('DIVIDE', u, 2.6), M('DIVIDE', s.outputs[2], 3.4); fu, fz = M('FRACT', cu), M('FRACT', cz)
    mask = M('MULTIPLY', M('MULTIPLY', M('GREATER_THAN', fu, .14), M('LESS_THAN', fu, .9)), M('MULTIPLY', M('GREATER_THAN', fz, .28), M('LESS_THAN', fz, .86)))
    cx = node(nt, 'ShaderNodeCombineXYZ'); link(nt, M('FLOOR', cu), cx.inputs[0]); link(nt, M('FLOOR', cz), cx.inputs[1]); link(nt, g.outputs['Random Per Island'], cx.inputs[2])
    wn = node(nt, 'ShaderNodeTexWhiteNoise'); link(nt, cx.outputs[0], wn.inputs[0]); lit = M('GREATER_THAN', wn.outputs[0], .66); side = M('LESS_THAN', M('ABSOLUTE', n.outputs[2]), .5)
    em = M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', mask, lit), side), M('ADD', .5, M('MULTIPLY', wn.outputs[0], 2.2)))
    link(nt, ramp(nt, wn.outputs[1] if False else wn.outputs[0], [(.66, '#ffb765'), (.85, '#ffd9a0'), (1, '#dfe9ff')]), b.inputs['Emission Color']); link(nt, em, b.inputs['Emission Strength'])
    link(nt, ramp(nt, g.outputs['Random Per Island'], [(0, '#34363d'), (.35, '#6b625a'), (.7, '#4d5564'), (1, '#8d8172')]), b.inputs['Base Color'])
    link(nt, M('SUBTRACT', .7, M('MULTIPLY', M('MULTIPLY', mask, side), .6)), b.inputs['Roughness'])
    out = next(k for k in nt.nodes if k.type == 'OUTPUT_MATERIAL'); lp = node(nt, 'ShaderNodeCameraData'); mr = node(nt, 'ShaderNodeMapRange'); mr.inputs[1].default_value = 120; mr.inputs[2].default_value = 2600; mr.inputs[4].default_value = .93
    link(nt, lp.outputs['View Distance'], mr.inputs[0]); hz = node(nt, 'ShaderNodeEmission'); hz.inputs[0].default_value = srgb('#c98f78'); hz.inputs[1].default_value = .55; ms = node(nt, 'ShaderNodeMixShader')
    link(nt, M('POWER', mr.outputs[0], .7), ms.inputs[0]); link(nt, b.outputs[0], ms.inputs[1]); link(nt, hz.outputs[0], ms.inputs[2]); link(nt, ms.outputs[0], out.inputs[0])
    R = random.Random(seed); V = []; F = []
    def bx(x, y, w, d, z0, z1):
        k = len(V); V.extend([(a, c, z) for a in (x-w/2, x+w/2) for c in (y-d/2, y+d/2) for z in (z0, z1)]); F.extend([tuple(k+i for i in q) for q in [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3)]])
    for i in range(-34, 35):
        for j in range(-34, 35):
            x, y = 10+i*62+R.uniform(-6, 6), -20+j*62+R.uniform(-6, 6); d = math.hypot(x-10, y)
            if d < 56: continue
            h = R.uniform(22, 58)*(1+.35*R.random())
            if R.random() < .09: h = R.uniform(80, 128 if d < 420 else 215)
            tall = h > 78
            for q in range(1 if tall else R.choice((2, 3, 4))):
                w = R.uniform(26, 38) if tall else R.uniform(16, 27); ox = 0 if tall else ((q % 2)*2-1)*13; oy = 0 if tall else ((q//2)*2-1)*13; hh = h if tall else h*R.uniform(.7, 1.1)
                bx(x+ox, y+oy, w, w*R.uniform(.7, 1.1), ground, ground+hh)
                if tall: bx(x, y, w*.6, w*.5, ground+hh, ground+hh+R.uniform(4, 14))
    meshob('city', V, F, 'city')
    m, nt, b = nt_new('street'); v = coords(nt, (1/62, 1/62, 1)); sx = node(nt, 'ShaderNodeSeparateXYZ'); link(nt, v, sx.inputs[0]); b.inputs['Base Color'].default_value = srgb('#1b1a1c')
    lines = [M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', M('FRACT', M('ADD', sx.outputs[i], .34 if i == 0 else .82)), .5)), .016) for i in (0, 1)]
    link(nt, M('ADD', .03, M('MULTIPLY', M('MAXIMUM', *lines), M('ADD', .35, M('MULTIPLY', M('GREATER_THAN', noise(nt, coords(nt), .5, 1), .56), 3.4)))), b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = srgb('#ff9a45'); meshob('gnd', [(-4000, -4000, ground), (4000, -4000, ground), (4000, 4000, ground), (-4000, 4000, ground)], [(0, 1, 2, 3)], 'street')
    # corpo della torre sotto l'attico
    box(-4, -7.2, ground, 33, 16, -.45, 'city')

def plant(x, y, z, h=2.2, seed=0, r=.24, n=26):
    """Pianta da interno (strelitzia): foglie ampie curvate."""
    R = random.Random(seed); lathe(x, y, [(r*.72, z), (r, z+.38), (r*1.02, z+.4), (r*.92, z+.4), (r*.9, z+.35)], 'ceramic'); cyl(x, y, z+.33, z+.36, r*.88, 'soil')
    for i in range(n):
        a = R.uniform(0, 6.28); L = h*R.uniform(.45, 1); lean = R.uniform(.12, .5); st = [Vector((x, y, z+.35)) + Vector((math.cos(a)*lean*L*t**1.8, math.sin(a)*lean*L*t**1.8, (L-.35)*t*.75)) for t in np.linspace(0, 1, 8)]; tube(st, .009, 'leaf2')
        d = Vector((math.cos(a), math.sin(a), 0)); up = Vector((0, 0, 1)); side = d.cross(up); ll = R.uniform(.45, .7)*h/2.2; wd = ll*.2; V = []; F = []
        for k in range(13):
            t = k/12; c = st[-1]+d*(ll*(.25*t+.75*t*t)*.8)+up*(ll*(.75*t-.75*t**3)); w_ = wd*math.sin(math.pi*min(1, t*.93+.05))**.7
            for s in (-1, -.5, 0, .5, 1): V.append(c+side*(s*w_)+up*(.18*abs(s)*w_))
        for k in range(12):
            for s in range(4): q = k*5+s; F.append((q, q+1, q+6, q+5))
        meshob('leaf', V, F, R.choice(('leaf', 'leaf', 'leaf2')), True)

def sofa(x, y, w, d, ang, mat='boucle', seats=3, pil=('ochre', 'navy')):
    before = set(bpy.data.objects); box(-w/2, -d/2, .07, w/2, d/2, .26, mat, .05, 5); sw = (w-.44)/seats
    for i in range(seats): cushion(-w/2+.22+i*sw, -d/2-.02, .24, -w/2+.22+(i+1)*sw, d/2-.26, .47, mat, .3, seed=i); cushion(-w/2+.23+i*sw, d/2-.42, .42, -w/2+.21+(i+1)*sw, d/2-.12, .84, mat, .5, Matrix.Rotation(-.16, 3, 'X'), seed=9+i)
    for s in (-1, 1): box(min(s*w/2, s*(w/2-.22)), -d/2, .07, max(s*w/2, s*(w/2-.22)), d/2, .6, mat, .07, 6)
    box(-w/2, d/2-.2, .07, w/2, d/2, .74, mat, .07, 6)
    for i, p in enumerate(pil): cushion(-w/2+.3+i*(w-1.1), -.02, .47, -w/2+.8+i*(w-1.1), .16, .92, p, .9, Matrix.Rotation(-.35, 3, 'X') @ Matrix.Rotation(.12*(1-2*i), 3, 'Y'), seed=20+i)
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(ang, 4, 'Z')
    for o in set(bpy.data.objects)-before: o.matrix_world = M @ o.matrix_world
def armchair(x, y, ang): sofa(x, y, 1.02, .9, ang, 'ochre', 1, ())

def slats(x0, x1, y, z0, z1, mat='walnut', w=.035, gap=.02, d=.04, axis='x'):
    V = []; F = []; x = x0
    while x < x1-w:
        k = len(V); q = [(a, b, z) for a in (x, x+w) for b in (y-d, y) for z in (z0, z1)]
        V += q if axis == 'x' else [(b, a, z) for a, b, z in q]; f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; F += [tuple(k+i for i in p) for p in f]; x += w+gap
    meshob('slats', V, F, mat)

def living(props=True):
    # involucro: x 0..11, y 0 (vetrata sud)..9.5
    box(0, 0, -.45, 11, 14, 0, 'floor'); box(-.3, 0, 0, 0, 14, H, 'wall'); box(11, 0, 0, 11.3, 14, H, 'wall'); box(-.3, -.6, H, 11.3, 14, H+.4, 'ceil'); box(0, 13.7, 0, 11, 14, H, 'wall')
    for i in (0, 1, 3, 4): x = i*2.75; box(x-.03, -.05, 0, x+.03, .05, H, 'black')
    box(0, -.05, 0, 11, .05, .06, 'black'); box(0, -.05, H-.1, 11, .05, H, 'black')
    # la campata centrale (x 2.75-8.25) è aperta: la camera la attraversa
    for a in (0, 8.25): box(a, -.012, .06, a+2.75, .012, H-.1, 'glass')
    # soppalco con libreria
    box(0, 8.2, 2.75, 11, 13.7, 3.05, 'ceil'); box(0, 8.12, 2.72, 11, 8.2, 3.08, 'walnut'); box(0, 8.24, 3.05, 11, 8.255, 4.05, 'rail'); box(0, 8.225, 4.04, 11, 8.27, 4.08, 'brass')
    box(.2, 8.14, 2.70, 10.8, 8.16, 2.72, 'glow')
    slats(0, 11, 13.7, 3.05, H)
    for r in range(4):
        z = 3.35+r*.56; box(1.2, 13.25, z, 9.8, 13.65, z+.03, 'walnut'); box(1.2, 13.6, z+.03, 9.8, 13.63, z+.045, 'glow'); R = random.Random(r)
        x = 1.3
        while x < 9.6:
            if R.random() < .25: x += R.uniform(.2, .6); continue
            w = R.uniform(.02, .05); h = R.uniform(.2, .34); box(x, 13.35, z+.03, x+w, 13.58, z+.03+h, R.choice(('linen', 'navy', 'ochre', 'wool', 'boucle', 'black'))); x += w+.003
    # parete sinistra: camino in marmo scuro
    box(0, 2.6, 0, .35, 6.4, H, 'dark'); box(.3, 3.2, .45, .37, 5.8, .95, 'black'); R = random.Random(3)
    V = []; F = []
    for i in range(70):
        y = 3.35+i*2.3/70+R.uniform(-.02, .02); h = R.uniform(.08, .3); k = len(V); V += [(.375, y-.022, .5), (.375, y+.022, .5), (.377, y+R.uniform(-.02, .02), .5+h)]; F.append((k, k+1, k+2))
    meshob('fire', V, F, 'fire'); area((.45, 4.5, .7), (3, 4.5, .4), 2.2, .3, 60, (1, .45, .15)); slats(0, 2.6, .04, 0, H, axis='y'); slats(6.4, 8.2, .04, 0, H, axis='y')
    # parete destra: opera d'arte
    box(10.9, 2.6, 1.1, 10.97, 6.2, 4.3, 'black', .01);
    box(10.86, 2.66, 1.16, 10.9, 6.14, 4.24, 'art'); spot((9.6, 4.4, 5.7), (10.9, 4.4, 2.6), 90, 70)
    # salotto
    box(2.2, 2.2, 0, 8.4, 6.9, .018, 'rug', .008); sofa(5.4, 6.2, 3.6, 1.05, 0, seats=3); sofa(7.9, 4.0, 2.6, 1.0, -math.pi/2, seats=2, pil=('linen',)); armchair(3.05, 3.5, 2.0)
    cyl(5.2, 4.1, .3, .36, .62, 'marble', 96); cyl(5.2, 4.1, .018, .3, .3, 'brass'); cyl(4.5, 3.55, .22, .27, .36, 'dark', 72); cyl(4.5, 3.55, .018, .22, .05, 'brass')
    if props: box(5.0, 4.0, .36, 5.35, 4.25, .385, 'navy', .004); box(5.02, 4.02, .385, 5.32, 4.22, .41, 'linen', .004); lathe(5.45, 4.35, [(.05, .36), (.085, .43), (.07, .52), (.03, .57), (.04, .6)], 'ceramic')
    lathe(4.45, 3.5, [(.09, .27), (.14, .3), (.15, .33)], 'brass')
    # lampadario: anello dorato e sfere (firma SFERIA)
    c = (5.4, 4.6, 4.1); ring = [(c[0]+1.15*math.cos(a), c[1]+1.15*math.sin(a), c[2]) for a in np.linspace(0, 2*math.pi, 97)[:-1]]; tube(ring, .022, 'brass', True); tube([(p[0], p[1], p[2]-.024) for p in ring], .009, 'glow', True)
    ring2 = [(c[0]+.72*math.cos(a), c[1]+.72*math.sin(a), c[2]-.42+.12*math.cos(a)) for a in np.linspace(0, 2*math.pi, 97)[:-1]]; tube(ring2, .018, 'brass', True); tube([(p[0], p[1], p[2]-.02) for p in ring2], .008, 'glow', True)
    for i in range(3):
        a = i*2.094; tube([(c[0]+1.15*math.cos(a), c[1]+1.15*math.sin(a), c[2]), (c[0], c[1], H)], .003, 'black'); tube([(c[0]+.72*math.cos(a), c[1]+.72*math.sin(a), c[2]-.42+.12*math.cos(a)), (c[0], c[1], H)], .002, 'black')
    sphere((c[0], c[1], c[2]-.4), .16, 'glowsoft')
    # cucina sotto il soppalco
    slats(0, 11, 13.65, 0, 2.75); box(1.5, 13.0, 0, 9.5, 13.6, .9, 'walnut'); box(1.45, 12.95, .9, 9.55, 13.62, .94, 'marble'); box(1.5, 13.58, .94, 9.5, 13.62, 1.6, 'marble'); box(1.5, 13.2, 1.62, 9.5, 13.6, 2.7, 'walnut', .004); box(1.5, 13.3, 1.60, 9.5, 13.33, 1.62, 'glow')
    for i in range(1, 10): box(1.5+i*.8-.003, 12.99, .05, 1.5+i*.8+.003, 13.0, .88, 'black'); box(1.5+i*.8-.002, 13.195, 1.64, 1.5+i*.8+.002, 13.2, 2.7, 'black')
    box(3.4, 10.3, .0, 7.6, 11.4, .88, 'marble', .004); box(3.3, 10.2, .88, 7.7, 11.5, .94, 'marble', .006); box(6.2, 10.6, .94, 7.2, 11.1, .945, 'black', .002)
    lathe(4.3, 10.8, [(.08, .94), (.17, .99), (.2, 1.05), (.19, 1.05), (.15, 1.0)], 'ceramic')
    for i, a in enumerate((0, 1.3, 2.6, 4, 5.2)): sphere((4.3+.08*math.cos(a), 10.8+.08*math.sin(a), 1.06), .045, 'ochre', 20)
    tube([(5.4, 11.2, .94), (5.4, 11.2, 1.28)]+[(5.4, 11.2-.1+.1*math.cos(t), 1.28+.1*math.sin(t)) for t in np.linspace(0, 3.14, 14)]+[(5.4, 11.0, 1.2)], .012, 'brass')
    for i in range(4):
        x = 4+i*1.0; cyl(x, 9.85, .02, .62, .018, 'brass'); cyl(x, 9.85, 0, .02, .2, 'brass'); cushion(x-.21, 9.65, .6, x+.21, 10.05, .7, 'boucle', .3, seed=i); box(x-.2, 9.6, .68, x+.2, 9.66, .92, 'boucle', .028, 4)
    for x in (4.5, 5.5, 6.5): tube([(x, 10.85, 2.75), (x, 10.85, 1.95)], .003, 'black'); sphere((x, 10.85, 1.87), .1, 'glowsoft')
    plant(9.9, 1.3, 0, 2.6, 1); plant(1.0, 7.4, 0, 2.3, 2); plant(10.2, 7.6, 0, 1.9, 5)
    cyl(9.6, 6.6, 0, .02, .16, 'brass'); cyl(9.6, 6.6, .02, 1.55, .011, 'brass'); lathe(9.6, 6.6, [(.2, 1.45), (.15, 1.78)], 'glowsoft')
    # luci
    area((5.5, 3.8, H-.05), (5.5, 3.8, 0), 6, 4, 120); area((5.5, 11, 2.7), (5.5, 11, 0), 7, 2.4, 110); area((5.5, 11, H-.05), (5.5, 11, 3), 8, 3, 90)
    for x in (1.5, 4, 7, 9.5):
        spot((x, 7.4, H-.02), (x, 7.6, 0), 80, 60)
    for x in (1, 3, 5, 7, 9): cyl(x+.5, 8.8, 2.735, 2.752, .035, 'glow')

def terrace():
    for x in np.arange(-3, 32.5, 1.6): cyl(x, -7.0, -.03, -.02, .05, 'glow')
    # copertura: ghiaia, lucernario e impianti, visibili nella picchiata
    box(.1, .1, H+.4, 10.9, 13.9, H+.43, 'stone'); box(3.4, 9.4, H+.43, 7.6, 12.6, H+.62, 'black', .02); box(3.55, 9.55, H+.6, 7.45, 12.45, H+.63, 'glowsoft')
    for i in range(3): box(1+i*.05, 1.2+i*1.6, H+.43, 2.6+i*.05, 2.4+i*1.6, H+1.1, 'steel', .03)
    box(-4, -7.2, -.45, 33, 0, -.03, 'deck'); box(1.2, -6.9, -.03, 9.8, -3.4, -.012, 'water'); box(1.1, -7.0, -.05, 9.9, -6.9, -.008, 'dark'); box(1.1, -3.4, -.05, 9.9, -3.32, -.008, 'dark')
    box(-4, -7.15, 0, 33, -7.135, 1.05, 'rail'); area((5.5, -5, -.0), (5.5, -5, 3), 8, 3, 25, (.25, .8, 1))
    for x in (.4, 10.6): plant(x, -1.0, -.03, 1.7, int(x*3), .28)
    for x in (2.2, 3.4): box(x-.35, -2.7, .12, x+.35, -.9, .26, 'linen', .05, 5); cushion(x-.3, -1.25, .26, x+.3, -.95, .4, 'linen')
    for i in range(6): x = 1.5+i*1.6; cyl(x, -.35, -.03, -.022, .04, 'glow')

def bedroom(ox=14):
    """Camera padronale x ox..ox+6.5, y 0..6, h 3."""
    h = 3.0; x1 = ox+6.5; box(ox, 0, -.45, x1, 6, 0, 'floor'); box(ox-.2, 0, 0, ox, 6, h, 'wall'); box(x1, 0, 0, x1+.2, 6, h, 'wall'); box(ox-.2, -.5, h, x1+.2, 6.2, h+.3, 'ceil'); box(ox, 6, 0, x1, 6.2, h, 'wall')
    for i in range(4): x = ox+i*6.5/3; box(x-.025, -.04, 0, x+.025, .04, h, 'black')
    box(ox, -.01, 0, x1, .01, h, 'glass'); slats(ox+.6, x1-.6, 6.0, 0, h); box(ox+.55, 5.93, 0, ox+.6, 6, h, 'brass')
    c = ox+3.25; box(c-1.7, 5.72, .15, c+1.7, 5.94, 1.25, 'boucle', .06, 5)
    for i in range(1, 6): box(c-1.7+i*.567-.004, 5.715, .2, c-1.7+i*.567+.004, 5.725, 1.2, 'wool')
    box(c-1.05, 3.55, .12, c+1.05, 5.75, .32, 'walnut', .02); cushion(c-1.0, 3.6, .3, c+1.0, 5.72, .6, 'linen', .15); 
    # piumone con pieghe
    n = 90; V = []; F = []; R = np.random.RandomState(2); q = [(R.uniform(2, 7), R.uniform(-3, 3), R.uniform(0, 6)) for _ in range(9)]
    for i in range(n+1):
        for j in range(n+1):
            u, v = i/n*2-1, j/n; x = u*1.28; y = 3.42+v*1.75; w_ = sum(math.sin(a*x+b_*y+p) for a, b_, p in q)/9; z = .64+.05*w_
            e = max(0, abs(x)-1.0); z -= min(.45, e*1.7); x = math.copysign(1.0+.05*min(1, e*8)+.02*w_, x) if e else x
            e2 = max(0, 3.62-y); z -= e2*1.9; V.append((c+x, 3.62-.05*min(1, e2*8)-.015*w_ if e2 else y, max(.16, z)))
    for i in range(n):
        for j in range(n): a = i*(n+1)+j; F.append((a, a+n+1, a+n+2, a+1))
    d = meshob('duvet', V, F, 'boucle', True); s = d.modifiers.new('s', 'SOLIDIFY'); s.thickness = .045
    cushion(c-1.02, 3.7, .665, c+1.02, 4.25, .74, 'ochre', .2, seed=4)
    for i, s_ in enumerate((-1, 1)):
        cushion(c+s_*.5-.42, 5.2, .56, c+s_*.5+.42, 5.42, 1.04, 'linen', .9, Matrix.Rotation(-.5, 3, 'X'), seed=i); cushion(c+s_*.46-.32, 4.98, .6, c+s_*.46+.32, 5.14, .96, 'ochre' if i else 'navy', .9, Matrix.Rotation(-.6, 3, 'X'), seed=5+i)
        box(c+s_*1.55-.28, 5.35, .22, c+s_*1.55+.28, 5.8, .5, 'walnut', .01); tube([(c+s_*1.55, 5.55, h), (c+s_*1.55, 5.55, 1.3)], .003, 'black'); sphere((c+s_*1.55, 5.55, 1.2), .1, 'glowsoft')
    box(c-1.9, 1.6, 0, c+1.9, 5.2, .018, 'rug', .008); box(c-.75, 2.85, .12, c+.75, 3.3, .45, 'wool', .05, 5)
    plant(x1-.5, .7, 0, 2.0, 11); area((c, 2.6, h-.03), (c, 2.6, 0), 4, 3, 55); area((c, 5.9, h-.1), (c, 5.6, 0), 5, .1, 35)
    box(ox+.02, 1.6, 1.0, ox+.06, 4.2, 2.3, 'black', .005); box(ox+.06, 1.66, 1.06, ox+.075, 4.14, 2.24, 'art')
    box(x1-.55, 2.0, .3, x1, 4.6, .75, 'walnut', .008); lathe(x1-.28, 2.6, [(.07, .75), (.12, .87), (.09, 1.02), (.035, 1.1), (.05, 1.14)], 'ceramic'); box(x1-.03, 2.2, 1.0, x1-.01, 4.4, 2.3, 'steel')

def bathroom(ox=23):
    h = 3.0; x1 = ox+5; box(ox, 0, -.45, x1, 5, 0, 'stone'); box(ox-.2, 0, 0, ox, 5, h, 'marble'); box(x1, 0, 0, x1+.2, 5, h, 'stone'); box(ox-.2, -.5, h, x1+.2, 5.2, h+.3, 'ceil'); box(ox, 5, 0, x1, 5.2, h, 'marble')
    for i in range(3): x = ox+i*2.5; box(x-.025, -.04, 0, x+.025, .04, h, 'black')
    box(ox, -.01, 0, x1, .01, h, 'glass'); cx, cy = ox+2.5, 1.35; n = 96; V = []; F = []
    prof = [(.62, 0), (.72, .03), (.86, .3), (.95, .56), (.97, .585), (.95, .6), (.9, .59), (.84, .45), (.72, .2), (.5, .12), (.02, .11)]
    for r, z in prof:
        for i in range(n): a = 2*math.pi*i/n; V.append((cx+r*.98*math.cos(a), cy+r*.47*math.sin(a), z*(1+.12*math.cos(a)**4)))
    for j in range(len(prof)-1):
        for i in range(n): F.append((j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i))
    meshob('tub', V, F, 'ceramic', True); cyl(cx+1.2, cy, 0, .95, .02, 'brass'); tube([(cx+1.2, cy, .93), (cx+.85, cy, .93), (cx+.85, cy, .86)], .016, 'brass')
    box(ox+1.0, 4.45, .45, ox+4.0, 4.98, .78, 'walnut', .008); box(ox+.95, 4.42, .78, ox+4.05, 5, .82, 'dark', .004)
    for x in (ox+1.8, ox+3.2):
        lathe(x, 4.68, [(.12, .82), (.2, .9), (.215, .95), (.2, .95), (.14, .87)], 'ceramic'); cyl(x, 4.92, .82, 1.1, .012, 'brass'); tube([(x, 4.92, 1.09), (x, 4.78, 1.09)], .011, 'brass')
        cyl_ = lathe(0, 0, [(.42, 0), (.42, .02)], 'steel', 96); cyl_.data.materials[0] = MATS['mirror']; cyl_.matrix_world = Matrix.Translation((x, 4.93, 1.75)) @ Matrix.Rotation(math.pi/2, 4, 'X')
        tube([(x+.435*math.cos(a), 4.96, 1.75+.435*math.sin(a)) for a in np.linspace(0, 6.283, 80)[:-1]], .008, 'glow', True)
    plant(ox+.55, .6, 0, 1.7, 21); box(ox+.4, 2.6, 0, ox+.9, 3.1, .45, 'walnut', .01); box(ox+.45, 2.65, .45, ox+.85, 3.05, .53, 'linen', .02, 4); box(ox+.46, 2.66, .53, ox+.84, 3.04, .6, 'linen', .02, 4)
    area((ox+2.5, 2.6, h-.03), (ox+2.5, 2.6, 0), 3, 3, 45); area((ox+2.5, 4.9, .43), (ox+2.5, 4.6, 0), 2.8, .1, 8)

def build(rooms=('living', 'terrace'), sky=.55, cityon=True, rot=0, props=True):
    reset(); materials(); pbr('mirror', '#f4f6f7', .01, 1); world(rot, sky)
    if cityon: city()
    for r in rooms: globals()[r](*([props] if r == 'living' else []))
