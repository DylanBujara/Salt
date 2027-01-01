"""Photo-style carousel shots: real 360 photos for light and background, real surface photos for the set, shallow focus.
Usage: python3 photo.py business|trades|delivery|carry OUT.png [samples] [size]   Backgrounds ship with Blender (CC0), surfaces in tex/ are Poly Haven (CC0)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REAL = sys.argv[1]; sys.argv[1] = "business" if REAL == "carry" else REAL; exec(open(os.path.join(HERE, "scene.py")).read().split("# ---------- the six groups")[0].replace("os.path.abspath(__file__)", "HERE+'/x'"))
SHOT = REAL; import random; random.seed(4)
def photo(name, size, rough=1.0, bump=1.0, tint=(1, 1, 1), rot=0, fine=.0, coords="Object", gain=1):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; N, K = t.nodes.new, t.links.new; b = t.nodes["Principled BSDF"]
    c, mp = N("ShaderNodeTexCoord"), N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1/size,)*3; mp.inputs["Rotation"].default_value = (0, 0, R(rot)); K(c.outputs[coords], mp.inputs[0])
    def im(kind, data):
        f = f"{HERE}/tex/{name}-{kind}.jpg"
        if not os.path.exists(f): return None
        n = N("ShaderNodeTexImage"); n.image = bpy.data.images.load(f); n.projection = "BOX"; n.projection_blend = .1; n.interpolation = "Cubic"
        if data: n.image.colorspace_settings.name = "Non-Color"
        K(mp.outputs[0], n.inputs[0]); return n
    col, rg = im("col", False), im("rgh", True); mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; K(col.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = [v*gain for v in tint]+[1]; K(mx.outputs[2], b.inputs["Base Color"])
    if rg:
        s, mm = N("ShaderNodeSeparateColor"), N("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = rough; K(rg.outputs[0], s.inputs[0]); K(s.outputs[1], mm.inputs[0]); K(mm.outputs[0], b.inputs["Roughness"])
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 7; nz.inputs["Detail"].default_value = 10; K(c.outputs[coords], nz.inputs["Vector"])
    bw, add = N("ShaderNodeRGBToBW"), N("ShaderNodeMath"); K(col.outputs[0], bw.inputs[0]); add.operation = "MULTIPLY_ADD"; K(nz.outputs[0], add.inputs[0]); add.inputs[1].default_value = fine; K(bw.outputs[0], add.inputs[2])
    u = N("ShaderNodeBump"); u.inputs["Strength"].default_value = .6*bump; u.inputs["Distance"].default_value = .12; K(add.outputs[0], u.inputs["Height"]); K(u.outputs[0], b.inputs["Normal"]); return m
def worn(m, lo, hi, scale=1.2, scratch=.0):                 # uneven gloss: smudges and handling marks
    t = m.node_tree; b = t.nodes["Principled BSDF"]; c, n, r = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeTexNoise"), t.nodes.new("ShaderNodeMapRange"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 9; n.inputs["Roughness"].default_value = .65
    t.links.new(c.outputs["Object"], n.inputs["Vector"]); t.links.new(n.outputs[0], r.inputs[0]); r.inputs[1].default_value = .32; r.inputs[2].default_value = .68; r.inputs[3].default_value = lo; r.inputs[4].default_value = hi; t.links.new(r.outputs[0], b.inputs["Roughness"])
    if scratch:
        u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = scratch; u.inputs["Distance"].default_value = .03; n2 = t.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 9; n2.inputs["Detail"].default_value = 8; t.links.new(c.outputs["Object"], n2.inputs["Vector"]); t.links.new(n2.outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], b.inputs["Normal"])
    return m
worn(D.SIDE, .26, .44); worn(D.LABEL, .28, .42, .9); worn(STEEL, .24, .34, .8, .03); STEEL.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.50, .50, .50, 1); worn(BLACK, .3, .5); worn(YEL, .22, .46, .6, .12); YEL.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.80, .34, .002, 1)
def sky(name, u, power, tint=(1, 1, 1)):                    # u = which part of the 360 photo sits behind the set
    w = S.world.node_tree; w.nodes.clear(); N, K = w.nodes.new, w.links.new; c, m, e, x, b, o = N("ShaderNodeTexCoord"), N("ShaderNodeMapping"), N("ShaderNodeTexEnvironment"), N("ShaderNodeMix"), N("ShaderNodeBackground"), N("ShaderNodeOutputWorld")
    e.image = bpy.data.images.load(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles/studiolights/world", name+".exr")); e.interpolation = "Cubic"; m.inputs["Rotation"].default_value = (0, 0, R(360*(.5-u)-90)); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*tint, 1)
    K(c.outputs["Generated"], m.inputs[0]); K(m.outputs[0], e.inputs[0]); K(e.outputs[0], x.inputs[6]); K(x.outputs[2], b.inputs[0]); b.inputs[1].default_value = power; K(b.outputs[0], o.inputs[0])
def sun(frm, e, ang, col):
    L = bpy.data.lights.new("sun", "SUN"); L.energy, L.angle, L.color = e, R(ang), col; o = bpy.data.objects.new("sun", L); S.collection.objects.link(o); o.rotation_euler = (-Vector(frm)).to_track_quat("-Z", "Y").to_euler()
def view(loc, aim, lens, focus, blur):                      # blur = aperture diameter in cm
    c, d = D.cam, D.cd; c.location = loc; c.rotation_euler = (Vector(aim)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); d.lens = lens; d.clip_end = 5000
    fw = (Vector(aim)-Vector(loc)).normalized(); d.dof.use_dof = True; d.dof.focus_distance = (Vector(focus)-Vector(loc)).dot(fw); d.dof.aperture_fstop = lens*1e-3*1/(blur) ; d.dof.aperture_blades = 9

if SHOT == "business":
    sky("interior", .60, 1.5, (.95, .98, 1.04)); DESK = photo("walnut", 46, .75, .5, rot=90, fine=.05, gain=.62); LEA = photo("leather", 16, .8, 1.1, (.36, .30, .28), fine=.25, gain=.9)
    box(150, 70, 3, DESK, (0, 20, -1.5), r=.2); ALU = worn(mat("alu", Base_Color=(.55, .56, .58, 1), Metallic=1, Roughness=.35), .28, .42)
    g = group((-9.5, 15.5, 0), (0, 0, 16)); box(30, 20.5, .75, ALU, (0, 0, .5), up=g, r=.16, corner=1.1); box(27, 9, .04, BLACK, (0, 2.9, .88), up=g, r=.01, corner=.3); box(11, 6.6, .03, ALU, (0, -6, .885), up=g, r=.01, corner=.4)
    KEY = mat("key", Base_Color=(.025, .026, .028, 1), Roughness=.55); [box(1.6, 1.5, .12, KEY, (-12.1+k*1.86, -.6+i*1.75, .95), up=g, r=.04, corner=.15) for i in range(5) for k in range(14)]
    l = group((0, 10.1, .8), (-20, 0, 0)); l.parent = g; box(30, .5, 20, ALU, (0, 0, 10), up=l, r=.16); SC = mat("scr", Base_Color=(.004, .007, .01, 1), Roughness=.38, Specular_IOR_Level=.25); box(28.8, .05, 18.6, SC, (0, -.27, 10.1), up=l, r=.02)
    g = group((1.0, -1.6, 0), (0, 0, -9)); box(20.5, 14.5, 1.5, WHITE, (.15, 0, .95), up=g, r=.05); [box(21, 15, .22, LEA, (0, 0, z), up=g, r=.09, corner=.5) for z in (.12, 1.8)]; box(.9, 15.1, .06, BLACK, (8.3, 0, 1.94), up=g, r=.02)
    p = pack((-.4, -.6, 1.92), 11, 1.25, True); bpy.data.objects.remove(p); pack((-1.6, -.4, 1.92), 12, 1.32, tilt=-5); pack((3.6, 3.2, 1.92), -14, 1.25, True)
    q = group((8.9, -6.4, 2.28), (0, 0, 62)); cyl(.42, 9.5, BLACK, (0, 0, 0), (0, 90, 0), q, r2=.38); cyl(.43, .35, STEEL, (.6, 0, 0), (0, 90, 0), q); cyl(.36, 1.3, STEEL, (-5.3, 0, 0), (0, -90, 0), q, r2=.07); box(3.6, .22, .1, STEEL, (2.7, 0, .48), up=q, r=.03)
    CER = mat("cer", Base_Color=(.72, .70, .66, 1), Roughness=.18, Coat_Weight=.5); lathe([(0, 0), (2.6, 0), (3.9, 1.2), (4.3, 4), (4.3, 8.6), (4.15, 8.75), (4.0, 8.6), (3.95, 4), (3.6, 1.4), (0, 1)], CER, (16.5, 12, 0)); COF = mat("cof", Base_Color=(.025, .010, .004, 1), Roughness=.05); cyl(3.97, .1, COF, (16.5, 12, 7.4), w=0); tube([(20.6, 12, 7.3), (23.2, 12, 7.2), (23.4, 12, 4.4), (22.2, 12, 2.4), (20.5, 12, 2.2)], .5, CER)
    sun((.9, .75, .62), 2.6, 3, (1, .96, .90)); view((3.5, -42, 17.5), (1.2, 1, 7.0), 52, (-1.4, -1.6, 6.0), 1.5)
elif SHOT == "carry":
    sky("interior", .60, 1.5, (.95, .98, 1.04)); DESK = photo("oak", 60, .8, .6, (1, .84, .66), rot=90, fine=.1, gain=.8); LEA = photo("leather", 11, .8, 1.2, (.95, .70, .52), fine=.3, gain=.8); box(150, 80, 3, DESK, (0, 20, -1.5), r=.2)
    GL = mat("gl", Base_Color=(.004, .005, .007, 1), Roughness=.06, Coat_Weight=1); FR = worn(mat("fr", Base_Color=(.16, .17, .18, 1), Metallic=1, Roughness=.3), .25, .35); BRS = worn(mat("brs", Base_Color=(.55, .36, .12, 1), Metallic=1, Roughness=.3), .22, .4)
    g = group((-10.6, 4.2, 0), (0, 0, 20)); box(7.4, 15, .8, FR, (0, 0, .41), up=g, r=.12, corner=1.2); box(7.15, 14.75, .06, GL, (0, 0, .83), up=g, r=.02, corner=1.1)
    g = group((10.0, 5.2, 0), (0, 0, -16)); [box(11.4, 9.2, .5, LEA, (.1*i, .05*i, .28+i*.95), (0, .8*i, 0), g, .2, .7) for i in range(2)]; box(10.6, 8.4, .5, BLACK, (.1, .1, .76), up=g, r=.05); tube([(-5.3, -4.25, 1.5), (5.2, -4.25, 1.5)], .03, WHITE, g); pack((-.6, -1.6, 0), 10, 1.3, tilt=-6)
    ring = [(1.7*math.cos(R(a)), 1.7*math.sin(R(a)), .25+.12*math.sin(R(2*a))) for a in range(0, 375, 15)]; g = group((8.2, -5.2, 0), (0, 0, 20)); tube(ring, .12, STEEL, g)
    for a, m, l_ in ((205, STEEL, 3.6), (248, BRS, 3.3)):
        k = group((1.5*math.cos(R(a)), 1.5*math.sin(R(a)), .28), (0, 3, a)); k.parent = g; bow = [(1.35+1.35*math.cos(R(t)), 1.2*math.sin(R(t))) for t in range(25, 336, 10)]; teeth = [(2.6+l_, .1), (2.6+l_*.93, .42)]
        for i in range(5): teeth += [(2.6+l_*(.85-i*.13), .42), (2.6+l_*(.79-i*.13), .42-.14-.09*(i % 2))]
        shape(bow+[(2.6, -.5), (2.6+l_*.93, -.5)]+teeth+[(2.6, .5)], [[(.7+.33*math.cos(R(t)), .33*math.sin(R(t))) for t in range(0, 360, 20)]], .07, m, (0, 0, 0), (0, 0, 0), k, .03)
    sun((.9, .75, .62), 2.6, 3, (1, .96, .90)); view((3, -40, 21), (.6, 1.6, 3.6), 52, (-.4, -2.6, 4), 1.3)
elif SHOT == "trades":
    sky("city", .565, 1.15, (1, .97, .93)); PLY = photo("grey-oak", 40, 1, 1.0, (1.0, .66, .36), fine=.5, gain=.85); CON = photo("concrete", 42, 1, 1.4, fine=.8, gain=1.1)
    box(150, 34, 6, CON, (0, 6, -3), r=.5); [box(60, 9.2, 3.8, PLY, (-6, 1.5+i*9.6, 1.9), (0, 0, -3), r=.22) for i in range(2)]; z0 = 3.8
    g = group((-7.6, 10.8, z0+.9), (0, 0, 24)); a, nu, nv, V = 11.5, 128, 40, []
    for j in range(nv+1):
        t = math.pi/2*j/nv
        for i in range(nu):
            u = 2*math.pi*i/nu; x, y, z = a*1.12*math.cos(t)*math.cos(u), a*.93*math.cos(t)*math.sin(u), a*1.02*math.sin(t)
            V.append((x, y, z+sum(math.exp(-((y-c)/.8)**2) for c in (-3.6, 0, 3.6))*.5*min(1, z/3.5)))
    o = D.obj("dome", V, [(j*nu+i, j*nu+(i+1) % nu, (j+1)*nu+(i+1) % nu, (j+1)*nu+i) for j in range(nv) for i in range(nu)], YEL); o.parent = g; V = []
    for k, z in ((0, 0), (1, -.5)):
        for i in range(nu): u = 2*math.pi*i/nu; e = 1.1+4.6*max(0, -math.cos(u))**2.2; V.append(((a*1.12+(e if k else -.1))*math.cos(u), (a*.93+(min(e, 2) if k else -.1))*math.sin(u), z))
    o = D.obj("brim", V, [(i, (i+1) % nu, nu+(i+1) % nu, nu+i) for i in range(nu)], YEL); o.parent = g; m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .35; bev(o, .12)
    lathe([(0, 0), (3.5, 0), (3.7, .25), (3.7, 16), (3.5, 17.4), (2.5, 19), (2.4, 20), (0, 20)], STEEL, (11.2, 10.5, z0)); g = group((11.2, 10.5, z0+20), (0, 0, 15)); lathe([(0, 0), (2.7, 0), (2.75, .1), (2.75, 2.3), (2.55, 2.5), (0, 2.5)], BLACK, (0, 0, 0), up=g); tube([(-1.9, 0, 2.2), (-1.9, 0, 3.8), (-1.2, 0, 4.7), (1.2, 0, 4.7), (1.9, 0, 3.8), (1.9, 0, 2.2)], .42, BLACK, g)
    p = pack((.6, -.6, z0), 10, 1.3, tilt=-9)
    arc = lambda cx, r, p_, q_, n=24: [(cx+r*math.cos(R(p_+(q_-p_)*i/n)), r*math.sin(R(p_+(q_-p_)*i/n))) for i in range(n+1)]
    shape(arc(0, 1.5, 28, 332)+[(12.8, -.62)]+arc(14.6, 1.9, 202, 318, 12)+[(14.8, -.8), (14.3, -.05), (14.3, .1), (14.8, .9)]+arc(14.6, 1.9, 44, 158, 12)+[(12.8, .62)], [arc(0, .9, 0, 360, 12)[:-1]], .2, STEEL, (-12.5, -1.5, z0+.27), (0, 0, -14), bevel=.07)
    for x, y, r_ in ((9.2, -1.6, 30), (10.8, -.3, 100)): g = group((x, y, z0+.45), (0, 90, r_)); cyl(.85, .7, STEEL, (0, 0, 0), (0, 0, 0), g, 6, .06); cyl(.42, 4.2, STEEL, (0, 0, 2.3), up=g, w=.03); [cyl(.47, .05, STEEL, (0, 0, 2+i*.16), up=g, n=32, w=.01) for i in range(15)]
    sun((-.75, -.35, .72), 3.0, 1.2, (1, .96, .90)); view((4, -46, 15.5), (.6, 2, 10.6), 50, (.6, -1.6, 8), 1.7)
else:
    sky("courtyard", .43, 1.5, (.96, .98, 1.02)); KR2 = grain(mat("kr2", Base_Color=(.40, .235, .115, 1), Roughness=.82, Specular_IOR_Level=.25), 3.5, .22, .09); CON = photo("concrete", 60, 1, 1.2, (1, .95, .88), fine=.8); BR = photo("brick-red", 62, 1, 1.6, (1, .82, .72), fine=.5, gain=.7)
    box(240, 90, 6, CON, (0, 30, -3), r=.5); box(46, 20, 90, BR, (-37, 40, 45), (0, 0, 8), r=.3); TP = mat("tp", Base_Color=(.42, .25, .11, 1), Roughness=.18, Coat_Weight=.4); PAP = worn(mat("pap", Base_Color=(.80, .79, .76, 1), Roughness=.6), .45, .65)
    def parcel(w, d, h, loc, rz, side=1, up_=.5):
        g = group(loc, (0, 0, rz)); b_ = box(w, d, h-.15, KR2, (0, 0, h/2), up=g, r=.25); [box(w/1, d/2-.06, .28, KR2, (0, s*(d/4), h-.06), up=g, r=.08) for s in (-1, 1)]; box(w+.06, 4.6, .03, TP, (0, 0, h+.10), up=g, r=.005); [box(.03, 4.6, 5.5, TP, (s*(w/2+.02), 0, h-2.7), up=g, r=.005) for s in (-1, 1)]
        lx = side*(w/2-7.2); box(11, .03, 7.6, PAP, (lx, -d/2-.01, h*up_), (0, -1.5, 0), up=g, r=.005); x = lx-4.7
        while x < lx+4.5: t = random.choice((.10, .10, .2, .3)); box(t, .02, 2.5, BLACK, (x+t/2, -d/2-.035, h*up_-1.8), up=g, r=.002); x += t+random.choice((.1, .1, .2, .3))
        for i, k in enumerate((6.5, 8.5, 5)): box(k, .02, .32, BLACK, (lx-4.7+k/2, -d/2-.035, h*up_+2.7-i*.85), up=g, r=.002)
        return h+.12
    h = parcel(36, 27, 17, (-1, 12, 0), 9, -1, .68); parcel(21, 16, 11, (-6.5, 15.5, h), -7, -1); pack((4.6, 3.6, h), 12, 1.3, tilt=-9); lathe([(3.8, 0), (5.3, 0), (5.3, 4.6), (3.8, 4.6), (3.8, 0)], TP, (14.5, 13.5, h), w=.06); lathe([(3.55, 0), (3.8, 0), (3.8, 4.6), (3.55, 4.6), (3.55, 0)], KR, (14.5, 13.5, h))
    sun((.55, -.55, .70), 3.6, 1, (1, .96, .90)); view((11, -40, 29.5), (1.9, 6, 21.6), 52, (4.6, 2.4, h+4), 1.7)
V = S.view_settings; V.view_transform = "AgX"; V.look = "AgX - Punchy"; V.exposure = {"business": .0, "trades": -.1, "delivery": -.35, "carry": -.05}[SHOT]; S.cycles.adaptive_threshold = .02; S.cycles.max_bounces = 8; D.R.filepath = OUT; bpy.ops.render.render(write_still=True)
