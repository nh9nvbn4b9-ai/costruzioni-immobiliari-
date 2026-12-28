"""Fotografie sferiche equirettangolari dei quattro ambienti. pano.py <ambiente> <larghezza> <spp> <out>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import attico, math; from lib import *
k, W, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
C = dict(living=(('living', 'terrace', 'bedroom'), (5.4, 2.35, 1.6)), kitchen=(('living', 'terrace', 'bedroom'), (5.5, 12.15, 1.6)), bed=(('bedroom', 'terrace'), (16.1, 1.7, 1.55)), bath=(('bathroom', 'terrace'), (26.4, 3.3, 1.55)))[k]
attico.build(C[0], sky=1.0); cam = camera(20); cam.location = C[1]; cam.rotation_euler = (math.pi/2, 0, 0); cam.data.type = 'PANO'   # centro immagine = +Y (nord)
for o in (cam.data, getattr(cam.data, 'cycles', None)):
    try: o.panorama_type = 'EQUIRECTANGULAR'
    except Exception as e: pass
if k in ('bed', 'bath'):
    for l in bpy.data.lights: l.energy *= 1.5
setup(W, W//2, spp, 7, exposure=.25); bpy.context.scene.render.use_persistent_data = False; shoot(out); print('PANO', k)
