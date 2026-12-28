from lib import *
PW, PH, PT = .0716, .1476, .0078
def rr(w, h, r, n=14):
    return [(sx*(w/2-r)+r*math.cos(a), sy*(h/2-r)+r*math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians(np.linspace(a0, a0+90, n))]
def phone(X, screen_mat, frame='titan'):
    """Smartphone premium: telaio in titanio, vetro bombato, display edge-to-edge. Schermo verso +Z locale, alto = +Y."""
    pbr('titan', '#8d8880', .28, 1); pbr('bez', '#030304', .08, coat=1)
    prof = [(-.0014, -PT/2), (-.0004, -PT/2+.0004), (0, -PT/2+.0014), (0, PT/2-.0014), (-.0004, PT/2-.0004), (-.0014, PT/2)]; V = []; F = []; n = None; obs = []
    for dx, z in prof: r = rr(PW+2*dx, PH+2*dx, .0118+dx); n = len(r); V += [(x, y, z) for x, y in r]
    for j in range(5): F += [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for i in range(n)]
    obs.append(meshob('telaio', V, F, frame, True)); r = rr(PW-.0028, PH-.0028, .0104)
    obs.append(meshob('retro', [(x, y, -PT/2) for x, y in r], [tuple(range(n))[::-1]], 'titan')); obs.append(meshob('cornice', [(x, y, PT/2) for x, y in r], [tuple(range(n))], 'bez'))
    sw, sh = PW-.0046, PH-.0046; r = rr(sw, sh, .0092); o = meshob('display', [(x, y, PT/2+.00005) for x, y in r], [tuple(range(n))]); uv = o.data.uv_layers.new(name='UVMap')
    for l in o.data.loops: x, y = r[l.vertex_index]; uv.data[l.index].uv = (x/sw+.5, y/sh+.5)
    o.data.materials.append(screen_mat); obs.append(o)
    for y0, y1, s in ((.02, .046, 1), (.03, .041, -1), (.014, .025, -1)): obs.append(box(min(s*PW/2, s*(PW/2+.0005)), y0, -.0014, max(s*PW/2, s*(PW/2+.0005)), y1, .0014, 'titan', .0004))
    for o in obs: o.matrix_world = X @ o.matrix_world
    return obs
def screen(name, path, strength=2.0, seq=0, rough=.06):
    m, nt, b = nt_new(name); t = node(nt, 'ShaderNodeTexImage'); t.image = bpy.data.images.load(path)
    if seq: t.image.source = 'SEQUENCE'; t.image_user.frame_duration = seq; t.image_user.frame_start = 1; t.image_user.use_auto_refresh = True
    t.extension = 'EXTEND'; link(nt, t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = strength; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = .5; m['tex'] = t.name; return m
