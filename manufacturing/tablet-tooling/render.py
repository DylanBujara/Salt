"""Renders the 10mm half-dose tab from the real punch outline (TABLET-view DXF). Usage: python3 render.py hero|compare [spp]
needs: pip install mitsuba ezdxf shapely numpy scipy pillow"""
import os, sys, tempfile
import numpy as np, ezdxf, mitsuba as mi
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from PIL import Image, ImageDraw
OUT = os.path.dirname(os.path.abspath(__file__)); scene, spp = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 96
try: mi.set_variant("llvm_ad_rgb"); mi.Float(1) + 1
except Exception: mi.set_variant("scalar_rgb")
R, T, DEPTH, WALL = 5.0, 4.0, .30, .21
N, HALF = 2200, 5.2; px = 2*HALF/N
im = Image.new("L", (N, N)); d = ImageDraw.Draw(im)
for e in ezdxf.readfile(os.path.join(OUT, "seasurge-10mm-logo-TABLET-view.dxf")).modelspace().query('LWPOLYLINE[layer=="LOGO_RECESS"]'):
    d.polygon([((x+HALF)/px, (HALF-y)/px) for x, y, *_ in e.get_points()], fill=255)
m = np.array(im) > 127; sd = distance_transform_edt(m)*px
relief = gaussian_filter(np.clip(sd/WALL, 0, 1)*DEPTH, .035/px)       # 35 degree walls, slightly soft edges
rng = np.random.default_rng(4)
def noise(s): n = gaussian_filter(rng.standard_normal((N, N)), s/px); return n/n.std()
grain = .0014*noise(.022) + .0013*noise(.06)       # pressed-powder texture

def tab(sign, name, tmp):
    nt, nr = 2400, 620; e = .07; t = np.linspace(0, 2*np.pi, nt, endpoint=False)
    a = np.linspace(0, np.pi/2, 9)
    CW, CH, LD = .50, .30, .10; f = R-CW-LD; h = T/2      # chamfer from the punch rim, both ends
    edge = [(f, h), (R-LD, h-CH), (R, h-CH-.02)]; q = []    # softly rounded corners, as pressed powder has
    for (a0, a1) in zip(edge[:-1], edge[1:]): q += [(a0[0]+(a1[0]-a0[0])*k, a0[1]+(a1[1]-a0[1])*k) for k in np.linspace(0, 1, 40)[1:]]
    prof = [(r, h) for r in np.linspace(.002, f, nr)] + q + [(R, z) for z in np.linspace(h-CH-.02, -h+CH+.02, 160)[1:-1]] + [(r, -z) for r, z in reversed(q)] + [(r, -h) for r in np.linspace(f, .002, 60)]
    p = np.array(prof); k = len(p); r, z = p[:, :1], np.repeat(p[:, 1:], nt, 1)
    x, y = r*np.cos(t), r*np.sin(t); s = lambda f, x, y: map_coordinates(f, [(HALF-y)/px, (x+HALF)/px], order=1, mode="nearest")
    top = np.arange(k) < nr; z[top] += sign*s(relief, x[top], y[top]) + s(grain, x[top], y[top])
    side = ~top; g = s(grain, (t*R/6.2-2.5)[None]*np.ones((side.sum(), 1)), z[side]); x[side] += g*np.cos(t); y[side] += g*np.sin(t)
    V = np.stack([x, y, z], -1).reshape(-1, 3).astype(np.float32); i = np.arange(k-1)[:, None]*nt; j = np.arange(nt); j2 = (j+1) % nt
    A, B, C, D = i+j, i+j2, i+nt+j, i+nt+j2
    F = np.concatenate([np.stack([A, C, B], -1).reshape(-1, 3), np.stack([B, C, D], -1).reshape(-1, 3)]).astype(np.uint32)
    f = os.path.join(tmp, name + ".ply")
    with open(f, "wb") as h:
        h.write(f"ply\nformat binary_little_endian 1.0\nelement vertex {len(V)}\nproperty float x\nproperty float y\nproperty float z\nelement face {len(F)}\nproperty list uchar uint vertex_indices\nend_header\n".encode()); h.write(V.tobytes())
        q = np.empty(len(F), dtype=[("n", "u1"), ("v", "<u4", 3)]); q["n"] = 3; q["v"] = F; h.write(q.tobytes())
    return f
X = mi.ScalarTransform4f
rgb = lambda *c: {"type": "rgb", "value": list(c)}
white = {"type": "principled", "base_color": rgb(.86, .855, .83), "roughness": .62, "specular": .35}
def light(o, t, w, h, p): return {"type": "rectangle", "to_world": X().look_at(origin=o, target=t, up=[0, 1, .01]) @ X().scale([w, h, 1]), "emitter": {"type": "area", "radiance": rgb(*p)}}
with tempfile.TemporaryDirectory() as tmp:
    rec = tab(-1, "rec", tmp)
    put = lambda f, tr: {"type": "ply", "filename": f, "to_world": tr, "bsdf": white}
    S = {"type": "scene", "integrator": {"type": "path", "max_depth": 7},
         "floor": {"type": "rectangle", "to_world": X().scale([200, 200, 1]), "bsdf": {"type": "principled", "base_color": rgb(.016, .055, .075), "roughness": .42, "specular": .5}},
         "env": {"type": "constant", "radiance": rgb(.10, .13, .15)},
         "key": light([-24, 8, 17], [0, 0, 2], 5, 5, (17, 16.4, 15.4)), "rim": light([22, 24, 14], [0, 0, 2], 7, 4, (1.3, 3.2, 3.0))}
    if scene == "hero":
        W, H, fov, cam, look = 1600, 1200, 37, [-3, -26, 31], [.6, 2.6, 1.6]
        S["a"] = put(rec, X().translate([0, 0, T/2]))
        S["b"] = put(rec, X().translate([9.2, 7.2, T/2]) @ X().rotate([0, 0, 1], -28))
        S["c"] = put(rec, X().translate([-8.6, 9.0, T/2]) @ X().rotate([0, 0, 1], 35))
    else:
        W, H, fov, cam, look = 1800, 1000, 41, [0, -22, 33], [0, 1.3, 1.5]
        S["a"] = put(rec, X().translate([-6.6, 0, T/2])); S["b"] = put(tab(1, "raised", tmp), X().translate([6.6, 0, T/2]))
    S["sensor"] = {"type": "perspective", "fov": fov, "to_world": X().look_at(origin=cam, target=look, up=[0, 0, 1]), "film": {"type": "hdrfilm", "width": W, "height": H}, "sampler": {"type": "independent", "sample_count": spp}}
    img = np.array(mi.render(mi.load_dict(S), spp=spp))[..., :3]
c = np.clip(img*1.9, 0, None); c = c*(1+c/2.2)/(1+c)                     # soft highlight roll-off
c = np.where(c <= .0031308, 12.92*c, 1.055*np.clip(c, 1e-9, None)**(1/2.4)-.055)
o = Image.fromarray((np.clip(c, 0, 1)*255+.5).astype(np.uint8))
if scene == "compare":
    from fontTools.ttLib import TTFont; from PIL import ImageFont; import io
    f = TTFont(os.path.join(OUT, "../../public/fonts/archivo.woff2")); f.flavor = None; b = io.BytesIO(); f.save(b)
    def face(s, w): b.seek(0); q = ImageFont.truetype(io.BytesIO(b.getvalue()), s); q.set_variation_by_axes([w if b"eight" in a["name"] else 100 for a in q.get_variation_axes()]); return q
    d = ImageDraw.Draw(o)
    for x, h, s in [(W*.27, "Raised logo on the punch", "Recessed in the pill. This is what the files make."), (W*.73, "Recessed logo on the punch", "Raised on the pill. Chips and rubs off more easily.")]:
        d.text((x, 70), h, font=face(44, 700), fill="#f4f1ea", anchor="mm"); d.text((x, 122), s, font=face(27, 450), fill="#8aa3ab", anchor="mm")
o.save(os.path.join(OUT, f"seasurge-10mm-pill-{scene}.png")); print(scene, mi.variant(), o.size)
