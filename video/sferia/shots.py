"""Regia dello spot. python3 shots.py <shot> <W> <H> <spp> <outdir> [da a passo]"""
from timeline import *
TOUR = [(7.75, 'living'), (9.45, 'kitchen'), (10.85, 'bed'), (12.05, 'bath')]
R = lambda a, b: int(round((b-a)*FPS))
NF = dict(s1=R(0, CUT['s2']), s2=R(CUT['s2'], CUT['tour']), s3a=R(CUT['s3a'], CUT['s3b']), s3b=R(CUT['s3b'], CUT['s3c']), s3c=R(CUT['s3c'], CUT['s4']), s4=R(CUT['s4'], CUT['s5']), logo=R(HIT_LOGO-.6, END))

def cr(P, t):
    """Catmull-Rom su chiavi (tempo, valori...)."""
    import bisect, numpy as np
    T = [p[0] for p in P]; V = [np.array(p[1:], float) for p in P]; t = max(T[0], min(T[-1], t)); i = min(max(bisect.bisect_right(T, t)-1, 0), len(P)-2); u = (t-T[i])/(T[i+1]-T[i]); d = T[i+1]-T[i]
    m = lambda k: (V[k+1]-V[k-1])/(T[k+1]-T[k-1]) if 0 < k < len(P)-1 else (V[min(k+1, len(P)-1)]-V[max(k-1, 0)])/(T[min(k+1, len(P)-1)]-T[max(k-1, 0)])
    a, b, c, e = 2*u**3-3*u*u+1, u**3-2*u*u+u, -2*u**3+3*u*u, u**3-u*u; return a*V[i]+b*d*m(i)+c*V[i+1]+e*d*m(i+1)

def run(k, W, H_, spp, out, a, b, st, SC):
    import lib, attico, human, phone, math, time, numpy as np, os
    from lib import (reset, camera, aim, area, spot, box, cyl, lathe, tube, sphere, cushion, pbr, meshob, setup, shoot, ease, lerp, Vector, Matrix, MATS, srgb, bpy, nt_new)
    n = NF[k]; rng_ = list(range(a, min(b, n), st)); blur = 0; view = {}
    def keys(cam, f):
        """f(t in secondi) -> loc, look, lens, roll, fuoco"""
        for i in range(-1, n+2):
            l, lk, le, ro, fo = f(i/FPS); aim(cam, Vector(l), Vector(lk), ro); cam.rotation_mode = 'QUATERNION'; q = (Vector(lk)-Vector(l)).to_track_quat('-Z', 'Y') @ lib.Matrix.Rotation(ro, 3, 'Z').to_quaternion()
            if i > -1 and keys.p.dot(q) < 0: q = -q
            keys.p = q; cam.rotation_quaternion = q; cam.data.lens = le
            for d in ('location', 'rotation_quaternion'): cam.keyframe_insert(d, frame=i+1)
            cam.data.keyframe_insert('lens', frame=i+1)
            if fo: cam.data.dof.focus_distance = fo; cam.data.dof.keyframe_insert('focus_distance', frame=i+1)
    if k == 's1':
        attico.build(('living', 'terrace', 'bedroom'), sky=1.0); cam = camera(20); blur = .45
        L = [(0, 9, -26, 92), (.55, 8.2, -31, 66), (1.05, 6.4, -29, 27), (1.45, 5.5, -14.5, 5.2), (1.9, 5.45, -.2, 2.25), (2.35, 5.6, 1.9, 1.95), (3.1, 6.6, 4.1, 1.75), (4.3, 8.3, 6.6, 1.65), (5.8, 9.2, 7.7, 1.62)]
        K = [(0, 5.5, -3.2, 0), (.55, 5.5, -2.2, .2), (1.05, 5.5, 0, 1.2), (1.45, 5.5, 5, 2.3), (1.9, 5.45, 10, 2.55), (2.35, 4.6, 10, 2.6), (3.1, .8, 8.2, 2.3), (4.3, 1.6, 1.4, 2.0), (5.8, 3.2, -1.0, 1.95)]
        keys(cam, lambda t: (cr(L, t), cr(K, t), lerp(26, 17, ease((t-.6)/1.4)), .75*(1-ease(t/1.35)), None))
    elif k in ('s2', 's4'):
        reset(); attico.materials(); attico.world(strength=.8); attico.city(); box(-4, -6, -.3, 4, 4, 0, 'floor'); box(-4, -6, 2.9, 4, 4, 3.1, 'ceil'); box(-4.2, -6, 0, -4, 4, 2.9, 'wall'); box(4, -6, 0, 4.2, 4, 2.9, 'wall')
        # vetrata sud alle spalle del monitor
        for x in (-4, -1.4, 1.4, 4): box(x-.025, -3.05, 0, x+.025, -2.98, 2.9, 'black')
        box(-4, -3.02, 0, 4, -3.0, 2.9, 'glass'); box(-1.05, -1.85, .715, 1.05, -1.0, .75, 'walnut', .008)
        for x in (-.95, .95): box(x-.03, -1.8, 0, x+.03, -1.05, .72, 'black', .004)
        mw, mh, mz, my = .80, .45, 1.19, -1.62; scr = phone.screen('mon', f'{SC}/seq_{k}/0001.jpg', 1.0 if k == 's2' else .95, n+4, .35)
        box(-mw/2-.006, my-.022, mz-mh/2-.006, mw/2+.006, my, mz+mh/2+.006, 'black', .006); o = meshob('schermo', [(mw/2, my+.0006, mz-mh/2), (-mw/2, my+.0006, mz-mh/2), (-mw/2, my+.0006, mz+mh/2), (mw/2, my+.0006, mz+mh/2)], [(0, 1, 2, 3)], scr)
        uv = o.data.uv_layers.new(name='UVMap')
        for l, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = c
        pbr('alu', '#c4c6ca', .3, 1); box(-.03, my-.05, .76, .03, my-.024, mz, 'alu', .004); box(-.13, my-.12, .75, .13, my+.06, .758, 'alu', .003)
        box(-.22, -1.28, .75, .22, -1.15, .762, 'alu', .004); 
        for r in range(5):
            for c in range(14): box(-.213+c*.0305, -1.274+r*.0235, .762, -.213+c*.0305+.0275, -1.274+r*.0235+.0205, .7655, 'ceramic', .0015, 2)
        lathe(.62, -1.35, [(.035, .75), (.042, .76), (.043, .84), (.039, .84), (.036, .765)], 'ceramic'); box(-.85, -1.5, .75, -.55, -1.28, .775, 'navy', .003); box(-.83, -1.49, .775, -.56, -1.29, .795, 'linen', .003)
        cyl(-.78, -1.68, .75, .765, .075, 'brass'); tube([(-.78, -1.68, .76), (-.78, -1.68, 1.16)], .006, 'brass'); lathe(-.78, -1.68, [(.11, 1.12), (.075, 1.28)], 'glowsoft'); attico.plant(1.9, -2.3, 0, 2.0, 8); attico.plant(-2.2, -2.4, 0, 1.7, 3)
        area((0, 0, 2.85), (0, -.6, 0), 2.4, 1.4, 16); area((2.6, .6, 2.2), (0, -.2, 1.2), 1, 1, 45, (1, .78, .55)); area((-2.6, -1.6, 2.2), (0, -.2, 1.2), 1, 1, 30, (.6, .74, 1))
        if k == 's2':
            h = human.Human(); X = Matrix.Translation((0, -.56, -.30)); h.rot('spine03', (1, 0, 0), 5); h.rot('neck01', (1, 0, 0), -3)
            for s, q in (('L', 1), ('R', -1)): h.reach(s, (q*.10, -.47, 1.115), (q*1, .25, -.75)); h.hand(s, (-q*.10, -1, -.12), (0, 0, -1)); [h.curl(s, j, (12, 18, 10)) for j in (2, 3, 4, 5)]
            for q in (('upperleg01.L', 'lowerleg01.L'), ('upperleg01.R', 'lowerleg01.R')): h.point(q[0], q[1], (.08 if q[0][-1] == 'L' else -.08, -1, -.05)); h.point(q[1], 'foot.'+q[0][-1], (0, .1, -1))
            pbr('calzoni', '#1a1c22', .85); human.body(h, X, 'maglione', pants='calzoni'); human.hair(h, X, 16000, .30); M = pbr('sedia', '#8a5a34', .45, coat=.2); cushion(-.27, -.76, .42, .27, -.36, .52, 'sedia', .2); box(-.25, -.42, .5, .25, -.38, .86, 'sedia', .02, 4); cyl(0, -.55, .05, .43, .03, 'black')
            cam = camera(40, 1.6, 1.6); foc = 18/(36/2)  # riempimento: altezza schermo = fotogramma
            fd = lambda le: mh*.985*le/36
            keys(cam, lambda t: ((lerp(.50, 0, ease((t-.75)/1.2)), lerp(1.25, my+fd(44), ease((t+.15)/2.2)), lerp(1.47, mz, ease((t+.1)/1.6))), (lerp(-.02, 0, ease(t/1.5)), my, lerp(1.10, mz, ease(t/1.5))), 44, 0, lerp(2.4, fd(44), ease((t+.15)/2.2))))
        else:
            cam = camera(50, 2.8, 1); q = lambda t: ease((t-.0)/4.5); xx = lambda t: lerp(-.255, 0, ease((t-2.0)/2.6))
            keys(cam, lambda t: ((xx(t)+lerp(-.20, .10, q(t)), my+lerp(.56, 1.38, ease((t-1.1)/3.4)), mz+lerp(.03, .05, q(t))), (xx(t), my, lerp(mz-.035, mz-.01, q(t))), lerp(50, 32, ease((t-1.1)/3.4)), lerp(-.045, 0, ease(t/3)), lerp(.585, 1.38, ease((t-1.1)/3.4))))
    elif k == 's3a':
        attico.build(('living', 'terrace'), sky=1.1); [l.id_data.__setattr__('energy', l.energy*.16) for l in bpy.data.lights]
        for m, e in (('glow', 5), ('glowsoft', 1.6)): next(x for x in MATS[m].node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = e
        h = human.Human(); pc = Vector((.10, -.36, 1.38)); nn = Vector((-.1, .86, .5)).normalized(); uu = Vector((0, -.5, .86)); uu = (uu-nn*uu.dot(nn)).normalized(); X = Matrix.Translation(pc) @ Matrix((uu.cross(nn), uu, nn)).transposed().to_4x4()
        h.rot('neck02', (1, 0, 0), 10); human.grip(h, X); h.point('upperarm01.R', 'lowerarm01.R', (-.22, .05, -1)); h.point('lowerarm01.R', 'wrist.R', (-.05, -.18, -1)); W_ = Matrix.Translation((7.0, 1.15, 0)) @ Matrix.Rotation(-.9, 4, 'Z')
        human.body(h, W_, 'maglione'); human.eyes(h, W_); human.hair(h, W_, 14000, .32); phone.phone(W_ @ X, phone.screen('ps', f'{SC}/seq_s3b/0001.jpg', 3.2, n+4)); hd = W_ @ h.H('head'); cam = camera(70, 3.2, 2); area(hd+Vector((0, 0, 1.3))-W_.to_3x3() @ Vector((.5, -.9, 0)), hd, .8, .8, 14, (1, .72, .45)); area(hd+W_.to_3x3() @ Vector((-1.6, .9, .5)), hd, 1, 1, 5, (.6, .72, 1))
        area(W_ @ (pc+nn*.02), hd+Vector((0, 0, .06)), .07, .14, .3, (1, .86, .66)); area(hd+Vector((-2.2, 1.6, 1)), hd, 1, 1.4, 2.5, (1, .78, .55)); c0 = hd+(W_.to_3x3() @ Vector((0, -.20, -.03)))
        side = (W_.to_3x3() @ Vector((-1, -.12, 0))).normalized(); f0 = W_.to_3x3() @ Vector((0, -1, 0))
        keys(cam, lambda t: (c0+side*lerp(1.24, 1.12, ease((t+.6)/3.4))-f0*lerp(1.20, 1.06, ease((t+.6)/3.4))+Vector((0, 0, lerp(.20, .14, t/3))), c0+f0*lerp(.02, .05, t/3)-Vector((0, 0, .03)), 58, 0, lerp(1.95, 1.70, ease((t+.6)/3.4))))
    elif k == 's3b':
        attico.build(('living', 'terrace'), sky=1.0); [l.id_data.__setattr__('energy', l.energy*.5) for l in bpy.data.lights]
        h = human.Human(); c1 = Vector((.12, -.14, 1.60)); X = Matrix.Translation(c1) @ Matrix((Vector((-1, 0, 0)), Vector((0, -.26, .966)), Vector((0, .966, .26)))).transposed().to_4x4(); h.rot('neck01', (1, 0, 0), 6)
        human.grip(h, X, pole=(0, -.6, -.8)); W_ = Matrix.Translation(Vector((5.62, 7.26, 1.36))-c1); lib.fabric('maglia_fine', '#131b2e', '#1d2840', 900, .25, .7); human.body(h, W_, 'maglia_fine', 2, solo_braccio=True); phone.phone(W_ @ X, phone.screen('ps', f'{SC}/seq_s3b/0001.jpg', 1.5, n+4)); c = (W_ @ X).translation; nn = (W_ @ X).to_3x3().col[2]; r = (W_ @ X).to_3x3().col[0]
        cam = camera(50, 2.2, .3); cam.data.clip_start = .12; area(c+nn*.5+r*-.5+Vector((0, 0, .25)), c, .5, .5, 3.2, (1, .85, .68)); area(c-nn*.3+r*.45, c, .3, .5, 5, (1, .6, .3)); area(c-nn*.25-r*.4, c, .3, .5, 3.5, (.55, .7, 1))
        keys(cam, lambda t: (c+nn*lerp(.345, .265, ease((t+.3)/4.3))+r*lerp(.085, -.03, ease((t+.3)/4.3))+Vector((0, 0, lerp(.02, .005, t/4))), c+r*.004-Vector((0, 0, lerp(.006, 0, t/4))), 50, lerp(-.05, .015, ease(t/4)), lerp(.345, .265, ease((t+.3)/4.3))))
    elif k == 's3c':
        attico.build(('living', 'terrace'), sky=.8, props=False); env = np.load(f'{SC}/vo/env.npy'); kg = np.exp(-.5*(np.arange(-12, 13)/4.)**2); env = np.convolve(env, kg/kg.sum(), 'same'); base = [(l, l.energy) for l in bpy.data.lights]; T = Matrix.Translation((5.25, 4.35, .36+.074*math.cos(.24)+.001)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(-.0, 4, 'Z') @ Matrix.Rotation(math.pi/2-.24, 4, 'X')
        T = Matrix.Translation((5.2, 4.1, .438)) @ Matrix((Vector((1, 0, 0)), Vector((0, .24, .971)), Vector((0, -.971, .24)))).transposed().to_4x4(); phone.phone(T, phone.screen('ps', f'{SC}/seq_s3c/0001.jpg', 5, n+4)); box(5.16, 4.12, .361, 5.24, 4.17, .42, 'brass', .006)
        # anelli di luce che si propagano sul marmo a ogni parola
        m, nt, b = nt_new('onda'); g = lib.node(nt, 'ShaderNodeNewGeometry'); vm = lib.node(nt, 'ShaderNodeVectorMath', operation='DISTANCE'); lib.link(nt, g.outputs['Position'], vm.inputs[0]); vm.inputs[1].default_value = (5.2, 4.1, .361)
        out_ = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'); nt.nodes.remove(b); acc = None
        def Mth(op, a, b_=None):
            q = lib.node(nt, 'ShaderNodeMath', operation=op)
            for i, x in enumerate((a, b_)):
                if x is not None: (q.inputs[i].__setattr__('default_value', x) if isinstance(x, (int, float)) else lib.link(nt, x, q.inputs[i]))
            return q.outputs[0]
        ph_ = lib.node(nt, 'ShaderNodeValue'); amp = lib.node(nt, 'ShaderNodeValue'); d = vm.outputs['Value']; w = Mth('SINE', Mth('SUBTRACT', Mth('MULTIPLY', d, 58), ph_.outputs[0])); w = Mth('POWER', Mth('MAXIMUM', w, 0), 14)
        fall = Mth('EXPONENT', Mth('MULTIPLY', d, -2.1)); st_ = Mth('MULTIPLY', Mth('MULTIPLY', w, fall), amp.outputs[0]); em = lib.node(nt, 'ShaderNodeEmission'); em.inputs[0].default_value = srgb('#ffc15c'); lib.link(nt, st_, em.inputs[1]); tr = lib.node(nt, 'ShaderNodeBsdfTransparent'); ad = lib.node(nt, 'ShaderNodeAddShader'); lib.link(nt, em.outputs[0], ad.inputs[0]); lib.link(nt, tr.outputs[0], ad.inputs[1]); lib.link(nt, ad.outputs[0], out_.inputs[0])
        cyl(5.2, 4.1, .3603, .3607, .61, 'onda', 128); box(2.2, 2.2, .0195, 8.4, 6.9, .0198, 'onda'); pl = area(T.translation+Vector((0, -.05, .03)), T.translation+Vector((0, -1, -.1)), .07, .14, 1, (1, .72, .34)); pl.visible_glossy = False
        glow = [next(x for x in MATS[q].node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'] for q in ('glow', 'glowsoft')]; f0_ = int(CUT['s3c']*FPS)
        def upd(i):
            e = min(1, env[min(len(env)-1, f0_+i)]/.16); v = .10+.55*e+.25*ease(i/n); [setattr(l, 'energy', en*v*.55) for l, en in base]; glow[0].default_value = 14*(.12+v); glow[1].default_value = 5*(.10+v); ph_.outputs[0].default_value = i*.42; amp.outputs[0].default_value = .8+5.5*e; pl.data.energy = .25+.9*e
        view['upd'] = upd; cam = camera(40, 2.0, .6); c = T.translation
        keys(cam, lambda t: ((lerp(5.0, 5.36, ease((t+.3)/4.2)), c.y-lerp(.36, 1.55, ease((t+.1)/3.9)), lerp(.47, .86, ease((t+.1)/3.9))), (5.2, c.y, lerp(.447, .74, ease((t+.1)/3.9))), lerp(48, 25, ease((t+.1)/3.9)), 0, lerp(.42, 1.6, ease((t+.1)/3.9))))
    elif k == 'logo':
        reset(); pbr('oro', '#dfae52', .2, 1); pbr('perla', '#ffffff', .15, coat=1, emit='#ffffff', es=.9); u = 1/300; P = bpy.data.objects.new('perno', None); bpy.context.scene.collection.objects.link(P)
        def band(rx, ry, w, dep, name):
            N = 256; V = []; F = []; bv = .035
            prof = [(-w/2+bv, dep), (w/2-bv, dep), (w/2, dep-bv), (w/2, -dep+bv), (w/2-bv, -dep), (-w/2+bv, -dep), (-w/2, -dep+bv), (-w/2, dep-bv)]; q = len(prof)
            for i in range(N):
                t = 2*math.pi*i/N; nx, nz = math.cos(t)*ry, math.sin(t)*rx; L = math.hypot(nx, nz); nx, nz = nx/L, nz/L
                V += [(rx*math.cos(t)+nx*o, -d, ry*math.sin(t)+nz*o) for o, d in prof]
            for i in range(N): F += [(i*q+j, i*q+(j+1) % q, ((i+1) % N)*q+(j+1) % q, ((i+1) % N)*q+j) for j in range(q)]
            o = meshob(name, V, F, 'oro', True); e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = .5; o.parent = P
        band(272*u, 272*u, 56*u, .10, 'anello'); band(272*u, 104*u, 48*u, .07, 'occhio'); sphere((0, 0, 0), 56*u, 'perla').parent = P
        w_ = bpy.data.worlds.new('w'); bpy.context.scene.world = w_; w_.use_nodes = True; next(x for x in w_.node_tree.nodes if x.type == 'BACKGROUND').inputs[0].default_value = (.035, .03, .024, 1)
        LL = [area((0, -4, 3), (0, 0, 0), .5, 5, 260, (1, .93, .82)), area((3, -2.5, -1), (0, 0, 0), .4, 4, 120, (1, .8, .55)), area((-3.4, -1.4, .5), (0, 0, 0), .5, 4, 130, (.75, .85, 1)), area((0, -5, 0), (0, 0, 0), 4, 4, 70, (1, .92, .8))]
        def upd(i):
            t = i/FPS; P.rotation_euler = (0, 0, lerp(-2.4, 0, 1-(1-min(1, t/1.9))**3)+.10*math.sin((t-1.9)*.55)*(t > 1.9)); P.scale = (lerp(.55, 1, 1-(1-min(1, t/1.1))**3),)*3; x = lerp(-4.5, 4.5, ((t*.36) % 1)); LL[0].location = (x, -3.4, 2.2); LL[0].rotation_euler = (-Vector(LL[0].location)).to_track_quat('-Z', 'Y').to_euler()
        view['upd'] = upd; cam = camera(85); keys(cam, lambda t: ((0, -6.6, 0), (0, 0, 0), 85, 0, None)); s0 = bpy.context.scene; s0.render.film_transparent = True
    setup(W, H_, spp, 6, exposure=dict(s1=.2, s3a=.1, s3c=.4, s2=.35, s4=.2).get(k, 0)); s = bpy.context.scene; s.render.threads_mode = 'AUTO'
    ext = 'jpg'
    if k == 'logo': s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; ext = 'png'
    if blur: s.render.use_motion_blur = True; s.render.motion_blur_shutter = blur
    os.makedirs(out, exist_ok=True)
    for i in rng_:
        p = f'{out}/{i:04d}.{ext}'
        if os.path.exists(p): continue
        t0 = time.time(); view.get('upd', lambda i: 0)(i); 
        if blur: s.render.use_motion_blur = i < 62
        shoot(p, i+1); print('FOTO', k, i, round(time.time()-t0, 1), flush=True)
if __name__ == '__main__':
    import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); k, W, H_, spp, out = sys.argv[1:6]; r = [int(x) for x in sys.argv[6:9]] or [0, 9999, 1]
    run(k, int(W), int(H_), int(spp), out, *r, os.environ['SPOT_TMP'])
