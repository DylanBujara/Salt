"""Homepage carousel: dense product groups on a tan block against deep burnt orange, one per lifestyle.
Usage: python3 scene.py set|runner|lifter|business|trades|delivery OUT.png [samples] [size]   needs: pip install bpy
Pack, label and tab come from ../dose-film/scene.py. 1 unit = 1 cm."""
import bpy, math, os, sys
SHOT, OUT = sys.argv[1], os.path.abspath(sys.argv[2]); SPP, SIZE = (sys.argv[i] if len(sys.argv) > i else d for i, d in ((3, "64"), (4, "1080")))
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[0] = os.path.join(HERE, "..", "dose-film"); sys.argv = ["scene.py", ".", "1", "1", "1", SPP, SIZE]
sys.modules.pop("scene", None); import scene as D
from mathutils import Vector, Euler
S = D.S; R = math.radians; mat = D.mat
for o in list(S.objects):
    if o.type == "LIGHT" or o.name.split(".")[0] in ("floor", "bottle", "water") or o is D.haze: bpy.data.objects.remove(o, do_unlink=True)

# ---------- materials ----------
def grain(m, scale, bump, mix=.12):                        # paper or plaster texture: slight colour and surface variation
    t = m.node_tree; b = t.nodes["Principled BSDF"]; n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 8
    c = t.nodes.new("ShaderNodeTexCoord"); t.links.new(c.outputs["Object"], n.inputs["Vector"]); u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .05
    t.links.new(n.outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], b.inputs["Normal"]); col = b.inputs["Base Color"].default_value[:]
    r = t.nodes.new("ShaderNodeMix"); r.data_type = "RGBA"; r.inputs[6].default_value = [v*(1-mix) for v in col[:3]]+[1]; r.inputs[7].default_value = [min(1, v*(1+mix)) for v in col[:3]]+[1]
    t.links.new(n.outputs[0], r.inputs[0]); t.links.new(r.outputs[2], b.inputs["Base Color"]); return m
WALLS = {"set": (.46, .062, .010), "runner": (.45, .066, .010), "lifter": (.33, .032, .012), "business": (.40, .072, .022), "trades": (.44, .078, .010), "delivery": (.40, .050, .010)}
WALL = grain(mat("wall", Base_Color=(*WALLS[SHOT], 1), Roughness=.9, Specular_IOR_Level=.1), .35, .25, .10)
TAN = grain(mat("tan", Base_Color=(.47, .25, .135, 1), Roughness=.88, Specular_IOR_Level=.15), 6, .5, .10)
BLACK = mat("black", Base_Color=(.012, .013, .015, 1), Roughness=.42); RUB = grain(mat("rub", Base_Color=(.016, .017, .019, 1), Roughness=.6), 14, .25, .1)
STEEL = mat("steel", Base_Color=(.62, .61, .60, 1), Metallic=1, Roughness=.25); DARKS = mat("darks", Base_Color=(.10, .10, .11, 1), Metallic=1, Roughness=.32)
WHITE = mat("white", Base_Color=(.78, .74, .68, 1), Roughness=.65); ORG = mat("org", Base_Color=(.80, .12, .02, 1), Roughness=.38); AQUA = mat("aqua", Base_Color=(.03, .62, .48, 1), Roughness=.4)
KR = grain(mat("kraft", Base_Color=(.36, .175, .070, 1), Roughness=.85), 9, .3, .1); TAPE = mat("tape", Base_Color=(.30, .15, .06, 1), Roughness=.28); YEL = mat("yel", Base_Color=(.86, .36, .008, 1), Roughness=.3)
PLAS = mat("plas", Base_Color=(.80, .84, .86, 1), Roughness=.12, Transmission_Weight=.75, Alpha=1)
for m, r in ((D.SIDE, .38), (D.LABEL, .40)): m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = r

# ---------- builders ----------
def smooth(o): [setattr(f, "use_smooth", True) for f in o.data.polygons]; return o
def bev(o, w, n=4):
    b = o.modifiers.new("b", "BEVEL"); b.width = w; b.segments = n; b.limit_method = "ANGLE"; return o
def group(loc, rot=(0, 0, 0)):
    e = bpy.data.objects.new("g", None); S.collection.objects.link(e); e.location = loc; e.rotation_euler = [R(v) for v in rot]; return e
def box(w, d, h, m, loc, rot=(0, 0, 0), up=None, r=.1, corner=0):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = (w, d, h); bpy.ops.object.transform_apply(scale=True)
    if corner:
        import bmesh; bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z) > h/2], offset=corner, segments=12, profile=.5, affect="EDGES"); bm.to_mesh(o.data); bm.free()
    o.data.materials.append(m); bev(smooth(o), r); o.location = loc; o.rotation_euler = [R(v) for v in rot]; o.parent = up; return o
def cyl(r, d, m, loc, rot=(0, 0, 0), up=None, n=96, w=.06, r2=None):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r if r2 is None else r2, depth=d, vertices=n); o = bpy.context.object
    o.data.materials.append(m); o.location = loc; o.rotation_euler = [R(v) for v in rot]; o.parent = up; return bev(smooth(o), w)
def lathe(prof, m, loc, rot=(0, 0, 0), up=None, w=0):
    o = D.revolve("l", prof, m); o.location = loc; o.rotation_euler = [R(v) for v in rot]; o.parent = up; return bev(o, w) if w else o
def shape(pts, holes, depth, m, loc, rot, up=None, bevel=.05):
    c = bpy.data.curves.new("c", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = depth; c.bevel_depth = bevel; c.bevel_resolution = 3
    for p in [pts]+holes:
        s = c.splines.new("POLY"); s.points.add(len(p)-1); s.use_cyclic_u = True
        for q, (x, y) in zip(s.points, p): q.co = (x, y, 0, 1)
    o = bpy.data.objects.new("c", c); S.collection.objects.link(o); c.materials.append(m); o.location = loc; o.rotation_euler = [R(v) for v in rot]; o.parent = up; return o
def tube(pts, r, m, up=None):
    c = bpy.data.curves.new("t", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 6; c.use_fill_caps = True
    s = c.splines.new("NURBS"); s.points.add(len(pts)-1); s.use_endpoint_u = True; s.order_u = 3
    for q, p in zip(s.points, pts): q.co = (*p, 1)
    o = bpy.data.objects.new("t", c); S.collection.objects.link(o); c.materials.append(m); o.parent = up; return o
def words(txt, size, m, loc, rot, up=None, depth=.01):
    c = bpy.data.curves.new("w", "FONT"); c.body = txt; c.size = size; c.extrude = depth; c.align_x = "CENTER"; c.align_y = "CENTER"; c.offset = size*.02
    o = bpy.data.objects.new("w", c); S.collection.objects.link(o); c.materials.append(m); o.location = loc; o.rotation_euler = [R(v) for v in rot]; o.parent = up; return o
pk, lab, PW, PH, PD = D.pk, D.lab, D.PW, D.PH, D.PD
pk.hide_render = lab.hide_render = D.tab.hide_render = True
def pack(loc, rz=0, k=1.25, flat=False, tilt=0):           # loc is where its underside rests
    p, l = pk.copy(), lab.copy(); S.collection.objects.link(p); S.collection.objects.link(l); l.parent = p; p.hide_render = l.hide_render = False
    p.scale = (k,)*3; p.location = (loc[0], loc[1], loc[2]+(PD if flat else PH)*k/2+.01); p.rotation_euler = (R(-90 if flat else tilt), 0, R(rz)); return p
TV, TF = D.tab_mesh(0)
def tab(x, y, z=0, rot=(0, 0, 0), k=1.15, up=None):
    t = D.obj("t", TV, TF, D.TAB); t.location = (x, y, z+.17*k); t.rotation_euler = [R(v) for v in rot]; t.scale = (k,)*3; t.parent = up; return t
def open_pack(loc, rz, k=1.2):                             # lying flat with the blister tray slid out
    p = pack(loc, rz, k, True); g = group((loc[0], loc[1], loc[2]), (0, 0, rz)); w, x0 = PW*k, PW*k/2
    box(5.6*k, 4.5*k, .14, PLAS, (x0+2.3*k, 0, .52*k), up=g, r=.04, corner=.4)
    for i in range(3):
        for j in (-1, 1):
            if (i, j) == (2, -1): continue
            x, y = x0+(1.0+i*1.65)*k, j*1.05*k; tab(x, y, .56*k, (0, 0, 40*i+20*j), k*.95, g)
            cyl(.84*k, .10, PLAS, (x, y, .60*k), up=g, w=.03)
    return p
def flask(x, y, h=14.5, r=2.7, cap=ORG):                   # matte black steel bottle with a loop cap
    lathe([(0, 0), (r-.15, 0), (r, .18), (r, h*.70), (r*.96, h*.755), (r*.66, h*.83), (r*.62, h*.85), (r*.62, h*.87), (0, h*.87)], RUB, (x, y, 0)); g = group((x, y, h*.87), (0, 0, 20))
    lathe([(0, 0), (r*.72, 0), (r*.74, .1), (r*.74, 1.3), (r*.68, 1.45), (0, 1.45)], cap, (0, 0, .03), up=g)
    tube([(-1.35, 0, 1.2), (-1.35, 0, 2.3), (-.9, 0, 2.95), (.9, 0, 2.95), (1.35, 0, 2.3), (1.35, 0, 1.2)], .27, cap, g)
    cyl(r+.012, .28, AQUA, (x, y, h*.16), w=0)
def shades(loc, rz, k=1):                                  # sports sunglasses, mirrored orange
    g = group(loc, (0, 0, rz)); g.scale = (k,)*3
    LENS = mat("lens", Base_Color=(.85, .17, .01, 1), Metallic=.9, Roughness=.10); t = LENS.node_tree; b = t.nodes["Principled BSDF"]
    c, s, r = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeSeparateXYZ"), t.nodes.new("ShaderNodeValToRGB"); t.links.new(c.outputs["Generated"], s.inputs[0]); t.links.new(s.outputs[2], r.inputs[0]); t.links.new(r.outputs[0], b.inputs["Base Color"])
    r.color_ramp.elements[0].color = (.95, .42, .02, 1); r.color_ramp.elements[1].color = (.60, .03, .01, 1)
    n, rad = 60, 7.2; X = lambda u: rad*math.sin(u*1.02); Y = lambda u: -rad*math.cos(u*1.02)+rad*.55
    top = lambda u: 4.15-.55*abs(u)**2.5; bot = lambda u: .55+1.75*math.exp(-(u/.17)**2)+1.25*abs(u)**4
    V, F = [], []
    for i in range(n+1):
        u = -1+2*i/n
        for j in range(9): q = j/8; z = bot(u)+(top(u)-bot(u))*q; V.append((X(u)*(1-.02*(q-.5)), Y(u)-.35*math.sin(math.pi*q), z))
    F = [(i*9+j, (i+1)*9+j, (i+1)*9+j+1, i*9+j+1) for i in range(n) for j in range(8)]; o = D.obj("lens", V, F, LENS); o.parent = g; m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .14
    tube([(X(-1+i/15), Y(-1+i/15)+.02, top(-1+i/15)+.1) for i in range(31)], .30, BLACK, g)
    for s_ in (-1, 1): tube([(s_*X(1), Y(1), 3.5), (s_*(X(1)+.25), Y(1)+1.2, 3.5), (s_*(X(1)+.1), 7.5, 3.2), (s_*(X(1)-.5), 10.2, 2.2), (s_*(X(1)-.9), 11.8, .6)], .26, BLACK, g)

# ---------- the six groups ----------
def stack(x, y, n, rz=0, k=1.25): [pack((x+.15*(i % 2), y, i*PD*k), rz+(4 if i % 2 else -3), k, True) for i in range(n)]; return n*PD*k
if SHOT == "set":
    h = stack(-5.6, 2.2, 3, 8); pack((-5.6, 2.6, h), 15); flask(7.3, 3.4, 15.5, 2.9); pack((3.0, 3.2, 0), -9, 1.5); pack((3.0, 3.6, PH*1.5), -4, 1.25)
    pack((.1, -2.4, 0), 8, 1.42); open_pack((3.0, -6.6, 0), -12, .92); shades((-8.3, -4.4, 0), 26, .58); tab(-1.9, -7.6); tab(-.4, -8.0, 0, (0, 0, 60)); tab(-1.1, -7.8, .36, (14, -10, 20))
elif SHOT == "runner":
    g = group((-5.4, 4.6, 2.6), (-7, 0, 9)); box(13.5, .12, 11.5, WHITE, (0, 0, 5.8), up=g, r=.03); box(13.5, .05, 2.1, ORG, (0, -.07, 10.45), up=g, r=.01); words("27", 6.4, BLACK, (-2.3, -.1, 5.7), (90, 0, 0), g); words("LONG RUN", 1.25, WHITE, (0, -.12, 10.4), (90, 0, 0), g); box(13.5, .05, .7, AQUA, (0, -.07, .95), up=g, r=.01)
    for x in (-6.1, 6.1): cyl(.28, .1, STEEL, (x, -.1, 8.9), (90, 0, 0), g); cyl(.28, .1, STEEL, (x, -.1, 1.9), (90, 0, 0), g)
    box(9, 3, 2.6, TAN, (-5.4, 5.4, 1.3)); flask(7.2, 3.6, 15.5, 2.9); h = stack(3.4, 1.2, 2, -6, 1.3); pack((3.4, 1.4, h), -10, 1.3); pack((-.2, -2.6, 0), 8, 1.34); shades((-8.4, -4.4, 0), 26, .62); open_pack((3.0, -6.6, 0), -12, .92); tab(-.6, -7.8); tab(.7, -8.3, 0, (0, 0, 60))
elif SHOT == "lifter":
    g = group((-4.4, 5.6, 7.6), (-6, 0, 14)); lathe([(1.3, -1.1), (7.5, -1.1), (7.6, -.9), (7.6, .9), (7.4, 1.1), (6.3, 1.1), (6.0, .65), (3.2, .65), (2.9, 1.15), (1.3, 1.15), (1.3, -1.1)], RUB, (0, 0, 0), (90, 0, 0), g, .1)
    lathe([(1.28, -1.2), (1.9, -1.2), (1.9, 1.25), (1.28, 1.25), (1.28, -1.2)], STEEL, (0, 0, 0), (90, 0, 0), g); words("10", 2.3, WHITE, (0, -.72, 4.55), (90, 0, 0), g, .06); words("KG", 1.6, WHITE, (0, -.72, -4.6), (90, 0, 0), g, .06)
    flask(8.0, 3.4, 15, 2.8); g = group((3.2, 1.0, 3.05), (0, 0, -12))
    for s in (-1, 1): cyl(3.5, 3.5, RUB, (s*4.5, 0, 0), (0, 90, 0), g, 6, .4); cyl(1.7, .1, STEEL, (s*6.27, 0, 0), (0, 90, 0), g)
    cyl(.95, 6, STEEL, (0, 0, 0), (0, 90, 0), g); [cyl(1.0, .07, STEEL, (i*.2, 0, 0), (0, 90, 0), g, 48, .02) for i in range(-11, 12)]
    pack((3.2, 1.6, 6.0), -12, 1.2); pack((-2.6, -3.2, 0), 9, 1.42); open_pack((3.0, -6.8, 0), -12, .92); box(3.3, 2.9, 1.9, WHITE, (-10.0, -4.6, .96), (0, 0, 24), r=.2); box(2.3, 2.0, 1.2, WHITE, (-9.9, -4.5, 2.5), (0, 0, -12), r=.2); tab(-2.9, -8.0); tab(-1.5, -8.4, 0, (0, 0, 60))
elif SHOT == "business":
    g = group((-2.6, 4.4, 0), (0, 0, 8)); ALU = mat("alu", Base_Color=(.16, .16, .17, 1), Metallic=.9, Roughness=.34); SCR = mat("scr", Base_Color=(.003, .009, .012, 1), Roughness=.2)
    box(19, 12.5, .7, ALU, (0, 0, .36), up=g, r=.14, corner=.9); box(17, 5.6, .05, BLACK, (0, 1.6, .73), up=g, r=.02, corner=.3); l = group((0, 6.1, .6), (-13, 0, 0)); l.parent = g; box(19, .45, 12.4, ALU, (0, 0, 6.3), up=l, r=.14); box(18.2, .05, 11.5, SCR, (0, -.24, 6.3), up=l, r=.02)
    def glow(c):
        m = mat("glow", Base_Color=(*c, 1)); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = .7; return m
    A, O = glow((.03, .70, .52)), glow((1, .14, .02)); [box(1.25, .04, v, O if i == 6 else A, (-7.4+i*1.75, -.29, 5.0+v/2), up=l, r=.01) for i, v in enumerate((1.6, 2.3, 2.0, 3.2, 3.9, 5.0, 6.4))]
    lathe([(0, 0), (2.1, 0), (2.15, .1), (2.85, 8.2), (0, 8.2)], BLACK, (8.6, -.4, 0)); lathe([(2.47, 2.8), (2.72, 6.4), (2.78, 6.4), (2.53, 2.8), (2.47, 2.8)], ORG, (8.6, -.4, 0)); lathe([(0, 8.2), (3.0, 8.2), (3.05, 8.35), (3.0, 8.7), (2.7, 8.8), (2.6, 9.3), (0, 9.3)], BLACK, (8.6, -.4, 0), w=.05)
    h = stack(3.0, -.8, 1, -8, 1.05); pack((3.0, -.6, h), -11, 1.05); pack((-4.4, -3.8, 0), 8, 1.2); NB = mat("nb", Base_Color=(.018, .045, .058, 1), Roughness=.65); box(8.6, 5.8, .6, WHITE, (4.6, -6.6, .31), (0, 0, -12), r=.04); box(8.9, 6.1, .12, NB, (4.6, -6.6, .68), (0, 0, -12), r=.05, corner=.3)
    open_pack((2.8, -6.3, .76), -14, .72); p = group((-3.4, -8.3, .3), (0, 0, 9)); cyl(.28, 6.6, BLACK, (0, 0, 0), (0, 90, 0), p); cyl(.28, .9, STEEL, (3.7, 0, 0), (0, 90, 0), p, r2=.05); cyl(.3, .25, ORG, (.5, 0, 0), (0, 90, 0), p); tab(-8.4, -7.4); tab(-7.3, -8.2, 0, (0, 0, 60))
elif SHOT == "trades":
    g = group((-5.6, 3.4, .85), (0, 0, -16)); a, nu, nv, V = 7.2, 96, 28, []
    for j in range(nv+1):
        t = math.pi/2*j/nv
        for i in range(nu):
            u = 2*math.pi*i/nu; x, y, z = a*1.1*math.cos(t)*math.cos(u), a*.95*math.cos(t)*math.sin(u), a*1.12*math.sin(t)
            V.append((x, y, z+sum(math.exp(-((y-c)/.5)**2) for c in (-2.3, 0, 2.3))*.32*min(1, z/2.2)))
    o = D.obj("dome", V, [(j*nu+i, j*nu+(i+1) % nu, (j+1)*nu+(i+1) % nu, (j+1)*nu+i) for j in range(nv) for i in range(nu)], YEL); o.parent = g; V = []
    for k, z in ((0, 0), (1, -.3)):
        for i in range(nu): u = 2*math.pi*i/nu; e = .9+2.6*max(0, -math.cos(u))**2.2; V.append(((a*1.1+(e if k else -.1))*math.cos(u), (a*.95+(min(e, 1.4) if k else -.1))*math.sin(u), z))
    o = D.obj("brim", V, [(i, (i+1) % nu, nu+(i+1) % nu, nu+i) for i in range(nu)], YEL); o.parent = g; m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .38; bev(o, .1)
    flask(8.0, 3.2, 15.5, 2.9); h = stack(3.6, 1.0, 2, -7, 1.3); pack((3.6, 1.2, h), -11, 1.3); pack((-1.2, -3.2, 0), 8, 1.34)
    g = group((-10.0, -4.2, 0), (0, 0, 22)); box(4.6, 2.5, 4.4, BLACK, (0, 0, 2.2), up=g, r=.35); cyl(1.75, .12, YEL, (0, -1.28, 2.35), (90, 0, 0), g); cyl(1.1, .14, BLACK, (0, -1.33, 2.35), (90, 0, 0), g);
    arc = lambda cx, r, p, q, n=24: [(cx+r*math.cos(R(p+(q-p)*i/n)), r*math.sin(R(p+(q-p)*i/n))) for i in range(n+1)]
    shape(arc(0, 1.25, 28, 332)+[(6.8, -.52)]+arc(8.2, 1.5, 202, 318, 12)+[(8.3, -.65), (7.95, -.05), (7.95, .1), (8.3, .72)]+arc(8.2, 1.5, 44, 158, 12)+[(6.8, .52)], [arc(0, .72, 0, 300, 5)], .2, STEEL, (-4.6, -8.3, .27), (0, 0, 7)); open_pack((3.6, -6.6, 0), -12, .92); tab(9.0, -3.2)
else:
    def parcel(w, d, h, loc, rz):
        g = group(loc, (0, 0, rz)); box(w, d, h, KR, (0, 0, h/2), up=g, r=.14); box(1.8, d+.03, .03, TAPE, (0, 0, h+.004), up=g, r=.005); box(1.8, .03, 2.2, TAPE, (0, -d/2-.004, h-1.1), up=g, r=.005); x = -w/2+.9
        box(4.8, .04, 3.2, WHITE, (x+2.0, -d/2-.012, h*.56), up=g, r=.005)
        for i, t in enumerate((.10, .22, .08, .16, .08, .26, .10, .10, .20, .08, .14, .24, .08, .12)): box(t, .02, 1.25, BLACK, (x+t/2, -d/2-.04, h*.56-.7), up=g, r=.002); x += t+.11+(i % 3)*.05
        for k, l in ((1.05, 3.3), (.6, 2.3)): box(l, .02, .16, BLACK, (-w/2+.9+l/2, -d/2-.04, h*.56+k), up=g, r=.002)
    parcel(15, 10, 7.4, (-3.0, 4.4, 0), 7); parcel(10, 8, 4.8, (-4.4, 4.4, 7.42), -6); pack((3.0, 2.8, 7.42), -12, .95); flask(8.0, 3.0, 15.5, 2.9); pack((4.4, -.2, 0), -12, 1.25); pack((-2.6, -3.2, 0), 9, 1.42)
    lathe([(1.7, 0), (2.9, 0), (2.9, 2.1), (1.7, 2.1), (1.7, 0)], ORG, (-10.2, -4.4, .02), w=.08); lathe([(1.45, 0), (1.7, 0), (1.7, 2.1), (1.45, 2.1), (1.45, 0)], KR, (-10.2, -4.4, .02)); open_pack((3.0, -6.6, 0), -12, .92); tab(-3.4, -8.1); tab(-2.0, -8.5, 0, (0, 0, 60))

# ---------- stage, light, camera ----------
D.obj("wall", [(-150, 22, -60), (150, 22, -60), (150, 22, 120), (-150, 22, 120)], [(0, 1, 2, 3)], WALL, False)
box(90, 26, 30, TAN, (0, 2.6, -15.0), r=.22)
d = Vector((.66, .62, -.56)).normalized(); q = d.to_track_quat("-Z", "Y"); L = bpy.data.lights.new("sun", "SUN"); L.energy, L.angle, L.color = 6.6, R(1.3), (1, .89, .74); o = bpy.data.objects.new("sun", L); S.collection.objects.link(o); o.rotation_euler = q.to_euler()
for i in range(7):                                         # window slats: wide soft bars that fan out to the right
    a = R(30+i*3.4); ax, up = q @ Vector((math.cos(a), math.sin(a), 0)), q @ Vector((-math.sin(a), math.cos(a), 0)); c = Vector((-14, 22, 10.5+i*3.9))-d*60
    p = D.obj("slat", [tuple(c+ax*e*90+up*s*(.95+.07*e*s*0)) for s, e in ((-1, -1), (-1, 1), (1, 1), (1, -1))], [(0, 1, 2, 3)], BLACK, False); p.visible_camera = p.visible_glossy = p.visible_diffuse = p.visible_transmission = False
D.area((-16, -34, 20), (0, 0, 4), 18, 18, 3000, (1, .95, .90)); D.area((26, -2, 16), (2, 0, 5), 5, 22, 2800, (1, .78, .60)); D.area((-22, 8, 14), (0, 0, 6), 4, 18, 1400, (1, .75, .55))
b = S.world.node_tree.nodes["Background"].inputs; b[0].default_value = (.50, .30, .20, 1); b[1].default_value = .16
cam, cd = D.cam, D.cd; cam.location = (.6, -66, 15.5); aim = Vector((.3, 0, 8.3)); cam.rotation_euler = (aim-cam.location).to_track_quat("-Z", "Y").to_euler(); cd.lens = 79; cd.dof.focus_distance = (Vector((-1, -3, 4))-cam.location).length; cd.dof.aperture_fstop = 1.6
V = S.view_settings; V.look = "None"
try: V.view_transform = "Khronos PBR Neutral"
except TypeError: V.view_transform = "AgX"; V.look = "AgX - High Contrast"
V.exposure = -.15; S.cycles.adaptive_threshold = .02; D.R.filepath = OUT; bpy.ops.render.render(write_still=True)
