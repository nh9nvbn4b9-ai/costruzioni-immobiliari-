"""Persona realistica: mesh e scheletro MakeHuman (CC0), posa per rotazioni/puntamento, capelli a ciocche Cycles, maglia."""
from lib import *
import json, re
from mathutils import Quaternion as Q
D = os.environ.get('MH_DATA', '/home/user/makehumancommunity/makehuman/makehuman/data')
def _load():
    V = []; G = {}; g = None
    for l in open(D+'/3dobjs/base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g = l.split()[1]
        elif l.startswith('f '): G.setdefault(g, []).append(tuple(int(t.split('/')[0])-1 for t in l.split()[1:]))
    return np.array(V), G
class Human:
    def __init__(s, sex='female', extra=()):
        V, s.G = _load(); m = D+'/targets/macrodetails/'
        for f, w in [(f'{m}caucasian-{sex}-young.target', 1), (f'{m}universal-{sex}-young-averagemuscle-averageweight.target', 1), (f'{m}proportions/{sex}-young-averagemuscle-averageweight-idealproportions.target', .6)]+[(D+'/targets/'+a, w) for a, w in extra]:
            for l in open(f):
                if l[0] != '#' and l.strip(): i, x, y, z = l.split(); V[int(i)] += w*np.array([float(x), float(y), float(z)])
        k = json.load(open(D+'/rigs/default.mhskel')); s.B = k['bones']; J = {a: V[b].mean(0) for a, b in k['joints'].items()}
        foot = V[s.uniq('body')][:, 1].min(); c = lambda p: np.array([p[0], -p[2], p[1]-foot])*.1   # metri, Z in alto, guarda verso -Y
        s.rest = np.stack([V[:, 0], -V[:, 2], V[:, 1]-foot], 1)*.1
        s.h0 = {b: Vector(c(J[d['head']])) for b, d in s.B.items()}; s.t0 = {b: Vector(c(J[d['tail']])) for b, d in s.B.items()}
        s.M = {b: Matrix.Identity(4) for b in s.B}; s.ch = {b: [] for b in s.B}
        for b, d in s.B.items():
            if d['parent']: s.ch[d['parent']].append(b)
        s.W = json.load(open(D+'/rigs/default_weights.mhw'))['weights']
    def uniq(s, g): return np.unique([i for f in s.G[g] for i in f])
    def desc(s, b):
        o = [b]
        for c in o: o += s.ch[c]
        return o
    def H(s, b): return s.M[b] @ s.h0[b]
    def T(s, b): return s.M[b] @ s.t0[b]
    def apply(s, b, R, piv=None):
        p = s.H(b) if piv is None else piv; X = Matrix.Translation(p) @ R.to_matrix().to_4x4() @ Matrix.Translation(-p)
        for c in s.desc(b): s.M[c] = X @ s.M[c]
    def rot(s, b, axis, deg): s.apply(b, Q(Vector(axis), math.radians(deg)))
    def point(s, b, to, d):
        s.apply(b, (s.H(to)-s.H(b)).rotation_difference(Vector(d)))
    def reach(s, side, target, pole):
        """IK a due ossa: polso nel punto target, gomito verso pole."""
        a, e, w = 'upperarm01.'+side, 'lowerarm01.'+side, 'wrist.'+side; A = s.H(a); l1 = (s.H(e)-A).length; l2 = (s.H(w)-s.H(e)).length
        t = Vector(target)-A; d = min(t.length, (l1+l2)*.999); n = t.normalized(); x = (l1*l1-l2*l2+d*d)/(2*d); h = math.sqrt(max(0, l1*l1-x*x)); p = Vector(pole); p = (p-n*p.dot(n)).normalized()
        E_ = A+n*x+p*h; s.point(a, e, E_-A); s.point(e, w, A+n*d-E_)
    def hframe(s, side):
        f = (s.H('finger3-1.'+side)-s.H('wrist.'+side)).normalized(); a = s.H('finger2-1.'+side)-s.H('finger5-1.'+side); n = (f.cross(a) if side == 'L' else a.cross(f)).normalized(); return f, n
    def hand(s, side, f, n):
        """Orienta la mano: f direzione dita, n normale del palmo."""
        f0, n0 = s.hframe(side); f, n = Vector(f).normalized(), Vector(n); n = (n-f*n.dot(f)).normalized()
        A = Matrix((f0, n0, f0.cross(n0))).transposed(); B = Matrix((f, n, f.cross(n))).transposed(); s.apply('wrist.'+side, (B @ A.transposed()).to_quaternion())
    def curl(s, side, k, degs):
        f, n = s.hframe(side); ax = f.cross(n) 
        for j, d in enumerate(degs): s.apply(f'finger{k}-{j+1}.{side}', Q(ax, math.radians(d)))
    def verts(s):
        n = len(s.rest); O = np.zeros((n, 3)); S = np.zeros(n); h = np.c_[s.rest, np.ones(n)]
        for b, l in s.W.items():
            if b not in s.M: continue
            i = np.array([int(a) for a, _ in l]); w = np.array([x for _, x in l]); O[i] += w[:, None]*(h[i] @ np.array(s.M[b])[:3].T); S[i] += w
        z = S < 1e-4; O[z] = (h[z] @ np.array(s.M['head'])[:3].T); S[z] = 1; return O/S[:, None]
    def mesh(s, g, mat, keep=None, name=None, X=None, sub=1):
        P = s.verts(); F = [f for f in s.G[g] if keep is None or all(keep(s.rest[i]) for i in f)]; ids = sorted({i for f in F for i in f}); mp = {a: b for b, a in enumerate(ids)}
        o = meshob(name or g, [X @ Vector(P[i]) if X else P[i] for i in ids], [tuple(mp[i] for i in f) for f in F], mat, True)
        if sub: m = o.modifiers.new('sub', 'SUBSURF'); m.levels = m.render_levels = sub
        return o
def skin(name='skin', tone=('#a07660', '#bd937a')):
    m, nt, b = nt_new(name); v = coords(nt); n = noise(nt, v, 38, 6); link(nt, ramp(nt, n, [(.3, tone[0]), (.7, tone[1])]), b.inputs['Base Color'])
    I = b.inputs; I['Subsurface Weight'].default_value = .35; I['Subsurface Radius'].default_value = (1, .5, .33); I['Subsurface Scale'].default_value = .0035; I['Coat Weight'].default_value = .06
    vo = node(nt, 'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 900; link(nt, v, vo.inputs['Vector']); rrough(nt, b, noise(nt, v, 120, 4), .38, .6); bump(nt, b, vo.outputs[0], .12, .0006); return m
def body(h, X=None, sweater='wool', sub=1, solo_braccio=False, pants=None):
    arm = lambda p: not solo_braccio or p[0] > h.h0['lowerarm01.L'].x-.05
    if 'skin' not in MATS: skin()
    o = h.mesh('body', 'skin', arm if solo_braccio else None, 'corpo', X, sub)
    # maglia: la calzamaglia di supporto, gonfiata e con pieghe
    wr = h.h0['wrist.L']; zn = h.h0['neck01'].z
    def keep(p): return arm(p) and p[2] > .75 and p[2] < zn+.035 and not (abs(p[0]) > .3 and (Vector((abs(p[0]), p[1], p[2]))-h.h0['lowerarm01.L']).dot((wr-h.h0['lowerarm01.L']).normalized()) > (wr-h.h0['lowerarm01.L']).length*.93)
    s = h.mesh('helper-tights', sweater, keep, 'maglia', X, 2); d = s.modifiers.new('d', 'DISPLACE'); d.strength = .014; d.mid_level = 0
    t = bpy.data.textures.new('pieghe', 'CLOUDS'); t.noise_scale = .11; t.noise_depth = 2; e = s.modifiers.new('e', 'DISPLACE'); e.texture = t; e.strength = .028; e.mid_level = .5; e.texture_coords = 'GLOBAL'; so = s.modifiers.new('so', 'SOLIDIFY'); so.thickness = .005; so.offset = 1
    if pants:
        q = h.mesh('helper-tights', pants, lambda p: .09 < p[2] < .98 and abs(p[0]) < .3, 'pantaloni', X, 1); d = q.modifiers.new('d', 'DISPLACE'); d.strength = .009; d.mid_level = 0
    return o, s
def eyes(h, X=None):
    if 'eye' not in MATS: pbr('eye', '#5b4a3e', .08, coat=1)
    for g in ('helper-l-eye', 'helper-r-eye'): h.mesh(g, 'eye', X=X, name=g)
    if 'lash' not in MATS: pbr('lash', '#120c08', .6)
    for g in h.G:
        if 'lashes' in g: h.mesh(g, 'lash', X=X, name=g, sub=0)
def hair(h, X=None, n=9000, length=.34, col='#2a1910', seed=1, tie=False):
    """Capelli lisci: ciocche che seguono il cranio e cadono sulle spalle."""
    R = np.random.RandomState(seed); P = h.verts(); hd = h.H('head'); tp = np.array(h.T('head')); body_ = h.uniq('body'); V = P[body_]; top = V[:, 2].max()
    H_ = V[V[:, 2] > hd.z-.02]; c = np.array([H_[:, 0].mean(), (H_[:, 1].min()+H_[:, 1].max())/2+.008, top-.105]); 
    from mathutils.bvhtree import BVHTree
    bv = BVHTree.FromPolygons([tuple(p) for p in P], [f for f in h.G['body']]); pts = []; m = 22
    part = .012
    while len(pts) < n:
        d = R.normal(size=3); d /= np.linalg.norm(d)
        el = d[2]; front = -d[1]
        if el < (.66 if front > .4 else (.35 if front > .12 else (.05 if front > -.1 else -.4))): continue
        loc, nr, _, _ = bv.ray_cast(Vector(c)+Vector(d)*.4, -Vector(d)); 
        if loc is None: continue
        p = np.array(loc); nn = np.array(nr); L = length*R.uniform(.82, 1.05)+max(0, el)*.12; side = 1 if p[0] > part else -1; lay = R.uniform(.004, .022); st = [p]; q = p.copy(); step = L/m; fr = max(0, min(1, (front+.35)/.9)); dirv = nn*.45+np.array([side*(.12+.75*fr), .25+.75*fr, .12])
        wv = R.uniform(0, 6.28, 2); cl = R.randint(0, 60)
        for k in range(m):
            t = k/m; down = np.array([0, .03, -1.0]); dirv = dirv*(.66)+down*.34; dv = dirv/np.linalg.norm(dirv); q = q+dv*step; q[0] += .0011*math.sin(9*t+cl); q[1] += .0011*math.cos(8*t+cl*2)
            lo, no, _, dist = bv.find_nearest(Vector(q))
            if lo is not None:
                dd = Vector(q)-lo; ins = dd.dot(no) < 0; off = lay*(1+.7*t)+(.016 if q[2] < hd.z-.06 else 0)
                if ins or dd.length < off: q = np.array(lo+no*off)
            st.append(q.copy())
        Z = np.array(st); fr_ = (Z[:, 2] < top-.075) & (Z[:, 2] > hd.z-.03) & (Z[:, 1] < c[1]-.035)   # niente ciocche davanti al viso
        if fr_.any(): continue
        pts.append(st)
    A = np.array(pts); 
    if X: A = (np.c_[A.reshape(-1, 3), np.ones(A.shape[0]*A.shape[1])] @ np.array(X).T)[:, :3]
    A = A.reshape(-1, 3); cv = bpy.data.hair_curves.new('capelli'); cv.add_curves([m+1]*n); cv.attributes['position'].data.foreach_set('vector', A.astype(np.float32).ravel())
    ra = cv.attributes.get('radius') or cv.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', np.tile(np.linspace(.00011, .00004, m+1), n).astype(np.float32)*2.2)
    ma = bpy.data.materials.new('hair'); ma.use_nodes = True; nt = ma.node_tree; hb = node(nt, 'ShaderNodeBsdfHairPrincipled'); hb.parametrization = 'COLOR'; hb.inputs['Color'].default_value = srgb(col); hb.inputs['Roughness'].default_value = .28; hb.inputs['Radial Roughness'].default_value = .4
    if 'Random Roughness' in hb.inputs: hb.inputs['Random Roughness'].default_value = .2
    link(nt, hb.outputs[0], next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0]); o = bpy.data.objects.new('capelli', cv); o.data.materials.append(ma); add(o); return o
GRIP = [-0.0176, -0.0707, -0.0353, 0.6203, -0.1356, 0.0443, -0.4585, -0.0042, 0.6782, -0.0363, 0.1402, 1.0525, 0.0123, 0.5117, 0.9345, 0.1078, 1.2719, 0.2519, -1.0226, 1.1673, 0.4427, 0.9803, 1.4702]   # presa ottimizzata: nessuna compenetrazione, polpastrelli sui bordi
def grip(h, X, side='L', pole=(.5, .3, -1)):
    """La mano sinistra regge il telefono (matrice X, schermo verso +Z locale): pollice lungo il lato, dita sull'altro."""
    p = GRIP; R = X.to_3x3(); r, u, n = R.col[0], R.col[1], R.col[2]; f = r*math.sin(p[3])+u*math.cos(p[3])+n*p[4]
    h.reach('L', X @ Vector(p[:3]), Vector(pole)); h.hand('L', f, n+r*p[5]); fr, nr = h.hframe('L'); ax = fr.cross(nr); D_ = lambda b: (h.T(b)-h.H(b)).normalized()
    for k in range(2, 6):
        s, a, b = p[3*k:3*k+3]; h.apply(f'finger{k}-1.L', Q(nr, s)); e = D_(f'finger{k}-1.L').cross(nr).normalized()
        for j, d in enumerate((a, b, b*.6)): h.apply(f'finger{k}-{j+1}.L', Q(e, d))
    h.apply('finger1-1.L', Q(fr, p[18]) @ Q(nr, p[19]) @ Q(ax, p[20])); e = D_('finger1-1.L').cross(r).normalized()
    for j in (2, 3): h.apply(f'finger1-{j}.L', Q(e, p[19+j]))
