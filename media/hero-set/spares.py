"""Homepage carousel studio shots, lit by slatted sunlight: set (packs, bottle, tabs), lifter, business, trades and delivery (one lifestyle each), drop (tab sinking in a bottle), carry (phone, wallet, keys, pack).
Reuses the pack, bottle and tab from ../dose-film/scene.py. Usage: python3 scene.py set|lifter|business|trades|delivery|drop|carry OUT.png [samples] [size]   needs: pip install bpy"""
import bpy, math, os, sys
SHOT, OUT = sys.argv[1], os.path.abspath(sys.argv[2]); SPP, SIZE = sys.argv[3] if len(sys.argv) > 3 else "96", sys.argv[4] if len(sys.argv) > 4 else "1200"
FILM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dose-film"); sys.path.insert(0, FILM)
sys.argv = ["scene.py", os.path.dirname(OUT) or ".", "1", "1", "1", SPP, SIZE]
import scene as D
from mathutils import Vector
S = D.S
for o in list(S.objects):
    if o.type == "LIGHT" or o.name.startswith("floor") or o is D.haze: bpy.data.objects.remove(o, do_unlink=True)

COL = {"set": ((.50, .070, .018, 1), (.66, .20, .085, 1)), "drop": ((.018, .30, .26, 1), (.10, .46, .40, 1)), "lifter": ((.30, .34, .37, 1), (.43, .47, .49, 1)), "business": ((.50, .36, .25, 1), (.62, .48, .35, 1)), "trades": ((.022, .13, .30, 1), (.09, .27, .47, 1)), "delivery": ((.018, .30, .26, 1), (.10, .46, .40, 1)),
       "carry": ((.60, .50, .38, 1), (.62, .52, .40, 1))}[SHOT]
WALL = D.mat("wall", Base_Color=COL[0], Roughness=.85, Specular_IOR_Level=.15)
BLOCK = D.mat("block", Base_Color=COL[1], Roughness=.8, Specular_IOR_Level=.2)
D.obj("backdrop", [(-150, 34, -60), (150, 34, -60), (150, 34, 120), (-150, 34, 120)], [(0, 1, 2, 3)], WALL, False)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 4, -15)); b = bpy.context.object; b.scale = (46, 34, 30) if SHOT != "carry" else (120, 58, 30); bpy.ops.object.transform_apply(scale=True)
bv = b.modifiers.new("b", "BEVEL"); bv.width = .5; bv.segments = 5; b.data.materials.append(BLOCK); [setattr(f, "use_smooth", True) for f in b.data.polygons]

pk, lab = D.pk, D.lab
def pack_copy():
    p, l = pk.copy(), lab.copy(); S.collection.objects.link(p); S.collection.objects.link(l); l.parent = p; return p
def pose(o, scale, loc, rot): o.scale = (scale,)*3; o.location = loc; o.rotation_euler = [math.radians(v) for v in rot]
V, F = D.tab_mesh(0); D.tab.hide_render = True
def tabs(*at):
    for x, y, z, r in at: t = D.obj("t", V, F, D.TAB); t.location = (x, y, z); t.rotation_euler = r
def bottle(x, y):
    for n in ("bottle", "water"): bpy.data.objects[n].location = (x, y, 0)
def slab(name, w, d, h, m, loc, rz, r=.3, seg=8, vert=0):   # box with rounded corners (vert) and soft edges (r)
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = (w, d, h); bpy.ops.object.transform_apply(scale=True)
    if vert:
        import bmesh; bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z) > h/2], offset=vert, segments=12, profile=.5, affect="EDGES"); bm.to_mesh(o.data); bm.free()
    v = o.modifiers.new("b", "BEVEL"); v.width = r; v.segments = seg; v.limit_method = "ANGLE"; o.data.materials.append(m); [setattr(f, "use_smooth", True) for f in o.data.polygons]
    o.location = loc; o.rotation_euler = (0, 0, math.radians(rz)); o.name = name; return o

if SHOT == "set":
    bottle(6.6, 3.6); pose(pk, 1.18, (-3.2, .2, D.PH/2*1.18), (0, 0, 13))
    pose(pack_copy(), 1.18, (-9.2, 6.4, D.PH/2*1.18), (0, 0, 30)); pose(pack_copy(), 1, (6.4, -6.4, D.PD/2+.02), (-90, 0, -16))
    tabs((-3.6, -7.6, .17, (0, 0, .4)), (-1.7, -8.6, .17, (0, 0, 1.3)), (-2.4, -7.75, .50, (.26, -.18, .8)), (-6.3, -8.3, .17, (0, 0, 2.1)))
    CAM, AIM, LENS, FOCUS = (1.2, -56, 17), (-.9, 0, 8.0), 66, (-2, -1.5, 4)
elif SHOT == "drop":
    bottle(4.6, 0); pose(pk, 1.1, (-5.0, 1.6, D.PH/2*1.1), (0, 0, 16))
    tabs((4.3, -.4, 9.2, (.9, .35, .5)), (-3.4, -6.4, .17, (0, 0, .9)))
    CAM, AIM, LENS, FOCUS = (1.0, -52, 13), (-.4, 0, 8.4), 70, (3, -1.5, 8)
elif SHOT in ("lifter", "business", "trades", "delivery"):
    import spares_props; CAM, AIM, LENS, FOCUS = spares_props.build(SHOT, D, S, dict(pose=pose, pk=pk, tabs=tabs, bottle=bottle, slab=slab))
else:
    bottle(200, 0); BODY = D.mat("body", Base_Color=(.018, .02, .024, 1), Roughness=.32); LENSM = D.mat("lens", Base_Color=(.004, .005, .008, 1), Roughness=.06)
    HIDE = D.mat("hide", Base_Color=(.16, .055, .022, 1), Roughness=.6); THREAD = D.mat("thread", Base_Color=(.55, .36, .18, 1), Roughness=.8); STEEL = D.mat("steel", Base_Color=(.70, .68, .64, 1), Metallic=1, Roughness=.24)
    pose(pk, 1.12, (3.7, -5.6, D.PD/2*1.12+.02), (-90, 0, -9))
    p = slab("phone", 7.2, 14.8, .8, BODY, (-7.4, 1.2, .42), 11, .16, 6, 1.1); c = slab("cam", 3.3, 3.3, .22, BODY, (0, 0, 0), 0, .08, 4, .9); c.parent = p; c.location = (-1.6, 5.4, .45)
    for x, y in ((-.75, .75), (.75, 0), (-.75, -.75)):
        bpy.ops.mesh.primitive_cylinder_add(radius=.58, depth=.16, vertices=64, location=(-1.6+x, 5.4+y, .6)); o = bpy.context.object; o.data.materials.append(LENSM); o.parent = p
    for k, z in ((0, .36), (1, 1.0)): slab("wallet", 10.6, 8.4, .58, HIDE, (6.2, 6.4, z), -13, .2, 6, .7)
    a = math.radians(-13)
    for u in range(-22, 23):                               # stitching round the wallet edge
        for e in (-1, 1):
            for px, py, rz in ([(u*.215, e*3.75, -13)] if abs(u) < 23 else [])+([(e*4.85, u*.165, 77)] if abs(u) < 21 else []):
                o = slab("st", .13, .045, .03, THREAD, (6.2+px*math.cos(a)-py*math.sin(a), 6.4+px*math.sin(a)+py*math.cos(a), 1.30), rz, .01, 1)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.25, minor_radius=.09, major_segments=96, location=(-2.6, -9.2, .12)); bpy.context.object.data.materials.append(STEEL); [setattr(f, "use_smooth", True) for f in bpy.context.object.data.polygons]
    for ang, z in ((168, .2), (196, .34)):                 # two keys on the ring
        g = math.radians(ang); O = Vector((-2.6+1.2*math.cos(g), -9.2+1.2*math.sin(g), z)); at = lambda u, v=0: (O.x+u*math.cos(g)-v*math.sin(g), O.y+u*math.sin(g)+v*math.cos(g), z)
        cu = bpy.data.curves.new("k", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = .09; cu.bevel_depth = .03
        half = [(.95+1.05*math.cos(t), 1.05*math.sin(t)) for t in [math.radians(v) for v in range(180, 19, -10)]]
        out = half+[(2.1, .36), (5.2, .36), (5.6, 0), (5.2, -.34), (4.9, -.34), (4.7, -.12), (4.4, -.12), (4.2, -.36), (3.9, -.36), (3.7, -.16), (3.4, -.16), (3.2, -.36), (2.1, -.36)]+[(x, -y) for x, y in reversed(half[1:])]
        for pts in (out, [(.42+.26*math.cos(t*math.pi/12), .26*math.sin(t*math.pi/12)) for t in range(24)]):
            sp = cu.splines.new("POLY"); sp.points.add(len(pts)-1); sp.use_cyclic_u = True
            for q0, (x, y) in zip(sp.points, pts): q0.co = (x, y, 0, 1)
        o = bpy.data.objects.new("key", cu); S.collection.objects.link(o); cu.materials.append(STEEL); o.location = (O.x-.42*math.cos(g), O.y-.42*math.sin(g), z); o.rotation_euler = (0, 0, g)
    CAM, AIM, LENS, FOCUS = (0, -32, 48), (-.2, 1.6, 0), 66, (2, -3, 1)

# hard sun through slats, plus soft fill
sun = bpy.data.lights.new("sun", "SUN"); sun.energy, sun.angle, sun.color = 7.2, math.radians(.9), (1, .86, .70)
so = bpy.data.objects.new("sun", sun); S.collection.objects.link(so); d = Vector((.62, .66, -.60)).normalized(); so.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
q = d.to_track_quat("-Z", "Y"); dark = D.mat("slat", Base_Color=(0, 0, 0, 1))
def slat(off, w):                                          # sits on the light's path, so only its shadow is seen
    c = Vector((0, 34, 13))-d*95; ax, up = (q @ Vector((.80, .60, 0))).normalized(), (q @ Vector((-.60, .80, 0))).normalized()
    p = [c+up*(off+s*w/2)+ax*e*170 for s, e in ((-1, -1), (-1, 1), (1, 1), (1, -1))]; o = D.obj("slat", [tuple(v) for v in p], [(0, 1, 2, 3)], dark, False)
    o.visible_camera = o.visible_glossy = o.visible_diffuse = o.visible_transmission = False
for i in range(9): slat(1.5+i*4.6, 2.3)
D.area((-20, -34, 30), (0, 0, 5), 26, 26, 5200, (1, .93, .86)); D.area((30, -8, 18), (2, 0, 6), 8, 26, 4200, (1, .80, .66))
bg = S.world.node_tree.nodes["Background"].inputs; bg[0].default_value = (.55, .30, .20, 1); bg[1].default_value = .32
cam, cd = D.cam, D.cd; cam.location = CAM; aim = Vector(AIM); cam.rotation_euler = (aim-cam.location).to_track_quat("-Z", "Y").to_euler()
cd.lens = LENS; cd.dof.focus_distance = (Vector(FOCUS)-cam.location).length; cd.dof.aperture_fstop = 1.1
S.view_settings.exposure = -.05; D.R.filepath = OUT; S.cycles.adaptive_threshold = .02
bpy.ops.render.render(write_still=True)
