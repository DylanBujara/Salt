"""Homepage "one tab, one bottle" film: a tab sinks into clear water and dissolves with no bubbles. Rendered with Blender (Cycles).
Usage: python3 scene.py OUT_DIR first last [step] [samples] [size]     needs: pip install bpy  (Blender as a Python module)
1 unit = 1 cm, 24 frames a second, 168 frames. label.png is the flat pack artwork."""
import bpy, bmesh, math, os, sys
from mathutils import Vector, noise
OUT, F0, F1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
STEP, SPP, SIZE = (int(sys.argv[i]) if len(sys.argv) > i else d for i, d in ((4, 1), (5, 48), (6, 720)))
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 24
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene

# ---------- materials ----------
def mat(name, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    for k, v in kw.items(): b.inputs[k.replace("_", " ")].default_value = v
    return m
def clear(name, ior, tint):                                # glass that lets light through to the table instead of a black shadow
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); n = t.nodes.new
    g, tr, mix, lp, out = n("ShaderNodeBsdfGlass"), n("ShaderNodeBsdfTransparent"), n("ShaderNodeMixShader"), n("ShaderNodeLightPath"), n("ShaderNodeOutputMaterial")
    g.inputs["IOR"].default_value = ior; g.inputs["Roughness"].default_value = 0; g.inputs["Color"].default_value = tint; tr.inputs["Color"].default_value = tint
    for a, b in ((lp.outputs["Is Shadow Ray"], mix.inputs[0]), (g.outputs[0], mix.inputs[1]), (tr.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs[0])): t.links.new(a, b)
    return m
FLOOR = mat("floor", Base_Color=(.011, .036, .048, 1), Roughness=.46, Specular_IOR_Level=.28)
GLASS, WATER = clear("glass", 1.45, (.985, .995, .995, 1)), clear("water", 1.333, (.965, .992, 1, 1))
TAB = mat("tab", Base_Color=(.86, .86, .84, 1), Roughness=.7)
SIDE = mat("side", Base_Color=(.011, .036, .048, 1), Roughness=.42)
LABEL = mat("label", Roughness=.42); tx = LABEL.node_tree.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(HERE, "label.png"))
LABEL.node_tree.links.new(tx.outputs[0], LABEL.node_tree.nodes["Principled BSDF"].inputs["Base Color"])

# ---------- geometry ----------
def obj(name, verts, faces, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.materials.append(m)
    if smooth: me.polygons.foreach_set("use_smooth", [True]*len(faces))
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o
N = 128
def revolve(name, prof, m):                                # prof: (r, z) from axis to axis
    V, F = [], []
    for r, z in prof: V += [(r*math.cos(2*math.pi*k/N), r*math.sin(2*math.pi*k/N), z) for k in range(N)]
    for i in range(len(prof)-1): F += [(i*N+k, i*N+(k+1) % N, (i+1)*N+(k+1) % N, (i+1)*N+k) for k in range(N)]
    o = obj(name, V, F, m); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def smooth_curve(p, n=10):                                 # Catmull-Rom through the points
    q = [p[0]]+p+[p[-1]]; out = []
    for i in range(1, len(q)-2):
        a, b, c, d = q[i-1:i+3]
        for k in range(n):
            t = k/n; out.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in (0, 1)))
    return out+[p[-1]]
W = .16; LEVEL = 12.9
outer = smooth_curve([(3.1, 0), (3.28, .12), (3.35, .4), (3.35, 2), (3.35, 7), (3.35, 12), (3.32, 13), (3.05, 14.2), (2.3, 15.5), (1.75, 16.5), (1.62, 17.4), (1.62, 18.6)])
inner = [(max(r-W, 0), z) for r, z in outer if z > .75]; inner = smooth_curve([(2.55, .55), (3.0, .62), (3.15, .85), (3.19, 1.2)])+[p for p in inner if p[1] > 1.4]
revolve("bottle", [(0, .1), (2.7, .1), (2.95, .02)]+outer+[(1.56, 18.72), (1.48, 18.66)]+list(reversed(inner))+[(0, .55)], GLASS)
wall = [(r+.012, z) for r, z in inner if z < LEVEL]; RIN = wall[-1][0]
water = revolve("water", [(0, .538)]+[(2.55, .538)]+wall+[(RIN*(1-k/60), LEVEL) for k in range(61)], WATER)
base_z = [v.co.z for v in water.data.vertices]
sweep = [(-60, 0), (16, 0)]+[(16+26*math.sin(math.pi/2*k/24), 26-26*math.cos(math.pi/2*k/24)) for k in range(1, 25)]+[(42, 90)]   # seamless studio backdrop
obj("floor", [(x, y, z) for y, z in sweep for x in (-110, 110)], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(sweep)-1)], FLOOR)

# pack, standing just behind the bottle
PW, PH, PD = 8.4, 5.41, 1.25
bpy.ops.mesh.primitive_cube_add(size=1); pk = bpy.context.object; pk.scale = (PW, PD, PH); bpy.ops.object.transform_apply(scale=True)
bv = pk.modifiers.new("b", "BEVEL"); bv.width = .16; bv.segments = 5; pk.data.materials.append(SIDE); [setattr(f, "use_smooth", True) for f in pk.data.polygons]
lab = obj("label", [(-PW/2+.17, 0, -PH/2+.17), (PW/2-.17, 0, -PH/2+.17), (PW/2-.17, 0, PH/2-.17), (-PW/2+.17, 0, PH/2-.17)], [(0, 1, 2, 3)], LABEL, False)
uv = lab.data.uv_layers.new()
for l, c in zip(uv.data, ((.02, .03), (.98, .03), (.98, .97), (.02, .97))): l.uv = c
lab.parent = pk; lab.location = (0, -PD/2-.004, 0); pk.location = (-8.3, 1.6, PH/2); pk.rotation_euler = (0, 0, math.radians(17))

# tab: 14 mm, with a score line; rebuilt every frame while it dissolves
TR, TH = .72, .34
def tab_mesh(shrink):                                      # shrink 0 = whole, 1 = gone
    V, F, n, nr = [], [], 96, 26; r0, h0 = TR*(1-shrink)**.75, TH*(1-shrink)**.9; e = .05+.10*min(1, shrink*3)
    e = min(e, h0*.48, r0*.4); prof = [(r0-e)*k/nr for k in range(nr+1)]
    ring = [(r, h0/2) for r in prof]+[(r0-e+e*math.sin(a), h0/2-e+e*math.cos(a)) for a in [math.pi/2*k/6 for k in range(1, 7)]]
    ring += [(r, -z) for r, z in reversed(ring)]
    for r, z in ring:
        for k in range(n):
            a = 2*math.pi*k/n; x, y = r*math.cos(a), r*math.sin(a); zz = z
            if z > 0 and r < r0-e*.3: zz -= .05*(1-shrink)*max(0, 1-abs(y)/.05)
            d = noise.noise(Vector((x*3.1, y*3.1, z*3+7)))*.10*shrink**.6+noise.noise(Vector((x*9, y*9, z*9)))*(.004+.03*shrink)
            q = 1+d*(r/r0 if r0 else 0); V.append((x*q, y*q, max(zz*(1+d*1.5), -h0/2)))
    for i in range(len(ring)-1): F += [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for k in range(n)]
    return V, F
tab = obj("tab", *tab_mesh(0), TAB)

# soft mineral haze that hangs low and fades away (nothing rises)
hz = bpy.data.materials.new("haze"); hz.use_nodes = True; t = hz.node_tree; t.nodes.clear(); n = t.nodes.new
vol, geo, sep, mth, noi, ramp, o_ = n("ShaderNodeVolumePrincipled"), n("ShaderNodeTexCoord"), n("ShaderNodeVectorMath"), n("ShaderNodeMath"), n("ShaderNodeTexNoise"), n("ShaderNodeMapRange"), n("ShaderNodeOutputMaterial")
sep.operation = "LENGTH"; ramp.inputs[1].default_value, ramp.inputs[2].default_value, ramp.inputs[3].default_value, ramp.inputs[4].default_value = .25, 1, 1, 0
noi.inputs["Scale"].default_value = 2.2; noi.noise_dimensions = "4D"; mth.operation = "MULTIPLY"; dens = n("ShaderNodeMath"); dens.operation = "MULTIPLY"; vol.inputs["Anisotropy"].default_value = .2
for a, b in ((geo.outputs["Object"], sep.inputs[0]), (sep.outputs["Value"], ramp.inputs[0]), (geo.outputs["Object"], noi.inputs["Vector"]), (ramp.outputs[0], mth.inputs[0]), (noi.outputs[0], mth.inputs[1]), (mth.outputs[0], dens.inputs[0]), (dens.outputs[0], vol.inputs["Density"]), (vol.outputs[0], o_.inputs["Volume"])): t.links.new(a, b)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1); haze = bpy.context.object; haze.data.materials.append(hz)

# ---------- light and camera ----------
def area(loc, target, w, h, power, col):
    L = bpy.data.lights.new("a", "AREA"); L.shape = "RECTANGLE"; L.size, L.size_y, L.energy, L.color = w, h, power, col
    o = bpy.data.objects.new("a", L); S.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
area((-17, -26, 26), (-3, 0, 4), 16, 16, 15000, (1, .96, .9)); area((17, 9, 13), (0, 0, 8), 4, 22, 5200, (.55, 1, .93)); area((-13, 13, 12), (0, 0, 8), 3, 22, 3000, (.75, .92, 1))
glow = area((-1, 20, 3), (-1, 40, 15), 22, 5, 5200, (.20, .80, .82))   # soft pool of light on the backdrop, itself unseen
glow.visible_camera = glow.visible_transmission = glow.visible_glossy = False
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.010, .038, .052, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .9
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); S.collection.objects.link(cam); S.camera = cam; cd.lens = 70; cd.dof.use_dof = True; cd.dof.aperture_fstop = .35

R = S.render; R.engine = "CYCLES"; C = S.cycles; C.device = "CPU"; C.samples = SPP; C.use_denoising = True; C.denoiser = "OPENIMAGEDENOISE"; C.max_bounces = 14; C.transmission_bounces = 14; C.transparent_max_bounces = 14
C.caustics_reflective = C.caustics_refractive = False; C.sample_clamp_indirect = 4; C.use_adaptive_sampling = True; C.adaptive_threshold = .03
R.resolution_x = R.resolution_y = SIZE; R.fps = FPS; R.use_persistent_data = True; R.image_settings.file_format = "PNG"; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = .35

# ---------- motion ----------
ease = lambda a, b, t: (lambda u: u*u*u*(u*(u*6-15)+10))(max(0, min(1, (t-a)/(b-a))))
HIT, LAND, GONE = .62, 2.15, 5.3
def frame(f):
    s = (f-1)/FPS
    if s < HIT: z = LEVEL+490*(HIT*HIT-s*s)*.055; z = LEVEL+(HIT-s)*14+(HIT-s)**2*8
    else: u = min(1, (s-HIT)/(LAND-HIT)); z = LEVEL-(LEVEL-.55-TH/2)*(1-(1-u)**1.25)
    sink = 0 if s < HIT else min(1, (s-HIT)/(LAND-HIT)); wob = math.sin(math.pi*sink)
    k = max(0, min(1, (s-LAND-.15)/(GONE-LAND-.15))); me = tab.data
    if k < 1:
        V, F = tab_mesh(k); me.clear_geometry(); me.from_pydata(V, [], F); me.polygons.foreach_set("use_smooth", [True]*len(F)); me.update(); tab.hide_render = False
        zz = z if s < LAND else .55+TH*(1-k)**.9/2+.004
        tab.location = (.42*wob*math.sin(s*5.2)+.25*sink, .2*wob*math.cos(s*4.1), zz); tab.rotation_euler = (1.05*(1-sink)+.32*wob*math.sin(s*6.5), .28*wob*math.cos(s*5.7), .5+s*.35 if s < LAND else .5+LAND*.35)
    else: tab.hide_render = True
    h = math.sin(math.pi*min(1, max(0, (s-LAND)/(GONE+.7-LAND))))**1.2; haze.hide_render = h < .02
    dens.inputs[1].default_value = .55*h; g = max(0, s-LAND); haze.scale = (1.0+.42*g, 1.0+.42*g, .32+.16*g); haze.location = (.25*max(0, 1-g*.3), 0, .56+haze.scale.z*1.02); noi.inputs["W"].default_value = s*.35
    haze.scale.x = haze.scale.y = min(2.9, haze.scale.x)
    rt = s-HIT
    for v, z0 in zip(water.data.vertices, base_z):         # ripple where the tab goes in
        if z0 > LEVEL-1e-3:
            r = math.hypot(v.co.x, v.co.y); amp = .11*math.exp(-1.9*rt)*math.exp(-((r-rt*7)/2.4)**2) if rt > 0 else 0
            v.co.z = z0+amp*math.cos((r-rt*7)*3.2)*(1-ease(RIN-.5, RIN, r))
    water.data.update()
    c = ease(.7, 2.5, s)-ease(5.2, 6.9, s)                 # move in to watch it dissolve, then back out
    a = Vector((1.5, -53, 14)).lerp(Vector((1.8, -28, 7.4)), c); b = Vector((-4.1, 0, 9.0)).lerp(Vector((-1.3, 0, 3.6)), c)
    cam.location = a; cam.rotation_euler = (b-a).to_track_quat("-Z", "Y").to_euler(); cd.dof.focus_distance = (Vector((0, -.6, b.z))-a).length
os.makedirs(OUT, exist_ok=True)
if __name__ == "__main__":
    for f in range(F0, F1+1, STEP):
        p = os.path.join(OUT, f"f{f:04d}.png")
        if os.path.exists(p): continue
        frame(f); S.frame_set(f); R.filepath = p; bpy.ops.render.render(write_still=True)
