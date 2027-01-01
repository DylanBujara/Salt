"""Carousel slide 1: the runner set (calendar, running glasses, bottle, packs) against burnt orange, in photo-real materials.
Usage: python3 runner.py OUT.png [samples] [size]     needs: pip install bpy. Run finish.py afterwards."""
import os, sys
H2 = os.path.dirname(os.path.abspath(__file__)); sys.argv.insert(1, "runner")
exec(open(os.path.join(H2, "photo.py")).read().split('if SHOT == "business":')[0].replace("os.path.abspath(__file__)", "H2+'/x'"))
import numpy as np
N_ = lambda m: m.node_tree.nodes["Principled BSDF"].inputs
def bump(m, scale, strength, dist=.02, detail=6):          # fine surface relief on top of whatever the material already has
    t = m.node_tree; c, n, u = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeTexNoise"), t.nodes.new("ShaderNodeBump"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
    u.inputs["Strength"].default_value = strength; u.inputs["Distance"].default_value = dist; t.links.new(c.outputs["Object"], n.inputs["Vector"]); t.links.new(n.outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], N_(m)["Normal"]); return m

# ---------- materials ----------
PLASTER = grain(mat("plaster", Base_Color=(.56, .072, .008, 1), Roughness=.88, Specular_IOR_Level=.15), .55, .30, .09); bump(PLASTER, 5, .28, .03, 10); OAK = photo("oak", 34, .85, .8, (.92, .84, .76), rot=90, fine=.10, gain=.72)
PAPER = bump(mat("paper", Base_Color=(.83, .80, .74, 1), Roughness=.82, Specular_IOR_Level=.25), 26, .25, .01); INK = mat("ink", Base_Color=(.018, .018, .020, 1), Roughness=.62)
PRINT = bump(mat("print", Base_Color=(.84, .085, .010, 1), Roughness=.6), 26, .2, .01); PAQ = mat("paq", Base_Color=(.05, .66, .50, 1), Roughness=.6)
POWDER = worn(bump(mat("powder", Base_Color=(.018, .019, .021, 1), Roughness=.5, Specular_IOR_Level=.45), 30, .35, .012, 3), .40, .54, .7)
t = POWDER.node_tree; c, n, u = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeTexNoise"), t.nodes.new("ShaderNodeBump"); n.inputs["Scale"].default_value = 24; u.inputs["Strength"].default_value = .35; u.inputs["Distance"].default_value = .012
t.links.new(c.outputs["Object"], n.inputs["Vector"]); t.links.new(n.outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], N_(POWDER)["Normal"])
CAP = worn(mat("cap", Base_Color=(.82, .085, .010, 1), Roughness=.4, Subsurface_Weight=.12, Subsurface_Radius=(.3, .08, .03)), .34, .5, .8)
WIRE = mat("wire", Base_Color=(.55, .55, .55, 1), Metallic=1, Roughness=.28); BOARD = mat("board", Base_Color=(.10, .085, .07, 1), Roughness=.85)
RUBBER = worn(bump(mat("rubber", Base_Color=(.014, .014, .016, 1), Roughness=.5), 40, .2, .006), .36, .52, .9)
N_(D.TAB)["Base Color"].default_value = (.84, .83, .80, 1); N_(D.TAB)["Roughness"].default_value = .88; N_(D.TAB)["Subsurface Weight"].default_value = .15; bump(D.TAB, 14, .45, .018, 9)

# ---------- set ----------
D.obj("wall", [(-150, 24, -60), (150, 24, -60), (150, 24, 120), (-150, 24, 120)], [(0, 1, 2, 3)], PLASTER, False)
box(120, 70, 3.2, OAK, (0, -7, -1.6), r=.16)

# desk calendar: a pad of loose pages on a board, wire bound at the top, front page curling a little
g = group((-5.5, 4.0, 0), (0, 0, 9)); lean = group((0, 0, .1), (-11, 0, 0)); lean.parent = g; CW, CH = 13.4, 13.6
box(CW+.3, .22, CH+.2, BOARD, (0, .34, CH/2), up=lean, r=.04); back = group((0, 6.4, .1), (13, 0, 0)); back.parent = g; box(CW, .2, CH+.6, BOARD, (0, 0, CH/2), up=back, r=.04)
def page(k, m, x0, x1, z0, z1, lift=0, off=0):             # a sheet that bows away from the pad towards its lower right corner
    nx, nz = 40, 40; V = []
    for i in range(nx+1):
        for j in range(nz+1):
            x, z = x0+(x1-x0)*i/nx, z0+(z1-z0)*j/nz; a, b = (x+CW/2)/CW, 1-z/CH; V.append((x, .20-k*.022-off-lift*(.10*b**2+1.15*max(0, a*.55+b*.75-.72)**2.2*1.6)-.012*math.sin(x*1.3+k)*b, z))
    o = D.obj("page", V, [(i*(nz+1)+j, (i+1)*(nz+1)+j, (i+1)*(nz+1)+j+1, i*(nz+1)+j+1) for i in range(nx) for j in range(nz)], m); o.parent = lean; return o
for k in range(9): page(k, PAPER, -CW/2+.03*(k % 3), CW/2-.03*(k*2 % 3), .03*(k % 4), CH-.5, .12+.05*k)
L9 = .12+.05*9+.25; page(9, PAPER, -CW/2, CW/2, 0, CH-.5, L9); page(9, PRINT, -CW/2, CW/2, CH-3.1, CH-.5, L9, .006); page(9, PAQ, -CW/2+.9, CW/2-5.4, 1.15, 1.45, L9, .006)
def print_on(txt, size, m, x, z, w=0):                     # text pressed onto the curled page
    o = words(txt, size, m, (x, 0, z), (90, 0, 0), None, 0); c = o.data; f = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    if FONT: c.font = FONT
    c.offset = w; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .5], cuts=3, use_grid_fill=True); bm.to_mesh(me); bm.free()
    for v in me.vertices:
        X, Z = v.co.x+x, v.co.y+z; a, b = (X+CW/2)/CW, 1-Z/CH; v.co = (X, .20-9*.022-.014-L9*(.10*b**2+1.15*max(0, a*.55+b*.75-.72)**2.2*1.6)-.012*math.sin(X*1.3+9)*b, Z)
    me.materials.clear(); me.materials.append(m); q = bpy.data.objects.new("txt", me); S.collection.objects.link(q); q.parent = lean
import glob
F = [f for f in glob.glob(os.path.join(H2, "tex", "*.ttf"))]; FONT = bpy.data.fonts.load(F[0]) if F else None
print_on("LONG RUN", 1.55, PAPER, 0, CH-1.85); print_on("27", 7.0, INK, -2.5, 6.2); print_on("SUNDAY", .95, INK, -3.6, 2.35)
for i in range(22):                                        # wire binding
    x = -CW/2+.55+i*(CW-1.1)/21
    for dx in (0, .14): tube([(x+dx, .02+.40*math.cos(a)+.12, CH-.28+.42*math.sin(a)) for a in [2*math.pi*k/10 for k in range(11)]], .032, WIRE, lean)

# steel bottle with a powder coat
bx, by, bh, br = 7.4, 3.6, 16, 2.9
prof = D.smooth_curve([(br-.22, .0), (br-.04, .10), (br, .4), (br, 2), (br, 6), (br, bh*.66), (br*.985, bh*.71), (br*.90, bh*.765), (br*.72, bh*.82), (br*.62, bh*.85), (br*.61, bh*.88)], 8)
lathe([(0, 0)]+prof+[(0, bh*.88)], POWDER, (bx, by, 0)); g = group((bx, by, bh*.875), (0, 0, 22)); r0 = br*.70
lathe([(0, 0), (r0, 0), (r0+.05, .06), (r0+.05, 1.35), (r0-.04, 1.5), (r0-.3, 1.58), (0, 1.58)], CAP, (0, 0, .03), up=g)
[cyl(.06, 1.1, CAP, ((r0+.05)*math.cos(a), (r0+.05)*math.sin(a), .72), up=g, n=12, w=.02) for a in [2*math.pi*k/44 for k in range(44)]]
tube([(-1.3, 0, 1.3), (-1.32, 0, 2.2), (-1.1, 0, 2.95), (-.5, 0, 3.3), (.5, 0, 3.3), (1.1, 0, 2.95), (1.32, 0, 2.2), (1.3, 0, 1.3)], .26, CAP, g); cyl(br*.625, .12, STEEL, (bx, by, bh*.875), w=.02)

# packs
pack((3.3, 1.4, 0), -7, 1.3, True); pack((3.5, 1.2, PD*1.3), -2, 1.3, True); pack((3.4, 1.7, PD*2.6), -10, 1.3, tilt=-2); pack((-.2, -2.5, 0), 8, 1.36, tilt=-3)

# running glasses: one-piece mirrored shield, thin grippy frame, lying open on the table
g = group((-8.8, -5.0, .0), (-4, 0, 26)); g.scale = (.60,)*3
LENS = mat("lens2", Base_Color=(.90, .22, .02, 1), Metallic=.55, Roughness=.035, Transmission_Weight=.35, IOR=1.5, Coat_Weight=1, Coat_Roughness=.01); t = LENS.node_tree; b = t.nodes["Principled BSDF"]
c, s, r = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeSeparateXYZ"), t.nodes.new("ShaderNodeValToRGB"); t.links.new(c.outputs["Generated"], s.inputs[0]); t.links.new(s.outputs[2], r.inputs[0]); t.links.new(r.outputs[0], b.inputs["Base Color"])
e = r.color_ramp.elements; e[0].color = (1, .50, .05, 1); e[1].color = (.62, .03, .02, 1); m_ = r.color_ramp.elements.new(.55); m_.color = (.95, .17, .015, 1)
n, rad = 96, 7.6; X = lambda u: rad*math.sin(u*1.0); Y = lambda u: -rad*math.cos(u*1.0)+rad*.54
top = lambda u: 4.25-.30*abs(u)**2-.35*abs(u)**6; bot = lambda u: .18+1.95*math.exp(-(abs(u)/.15)**2.2)+.30*abs(u)**2+2.1*abs(u)**7
V = []
for i in range(n+1):
    u_ = -1+2*i/n
    for j in range(17): q = j/16; z = bot(u_)+(top(u_)-bot(u_))*q; k = 1-.10*(q-.45)**2; V.append((X(u_)*k, Y(u_)*1-.30*math.sin(math.pi*q)+.55*q, z))
o = D.obj("lens", V, [(i*17+j, (i+1)*17+j, (i+1)*17+j+1, i*17+j+1) for i in range(n) for j in range(16)], LENS); o.parent = g; m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .16; m = o.modifiers.new("b", "BEVEL"); m.width = .03; m.segments = 2
tube([(X(-1+i/24), Y(-1+i/24)+.55, top(-1+i/24)+.10) for i in range(49)], .21, RUBBER, g)
for s_ in (-1, 1):
    a_ = [(s_*X(1)*.995, Y(1)+.5, 3.55), (s_*(X(1)+.22), Y(1)+1.4, 3.6), (s_*(X(1)+.20), 4.5, 3.6), (s_*(X(1)+.02), 8.2, 3.35), (s_*(X(1)-.35), 10.2, 2.7), (s_*(X(1)-.8), 12.0, 1.2), (s_*(X(1)-.95), 12.6, .5)]
    for dz in (-.16, 0, .16): tube([(x, y, z+dz) for x, y, z in a_], .15, RUBBER, g)
    tube([(s_*.55, Y(.1)+.5, 2.3), (s_*.75, Y(.1)+.9, 1.7), (s_*1.0, Y(.1)+1.0, 1.0)], .16, RUBBER, g)

# open pack with its foil tray, from the film
src = open(os.path.join(H2, "..", "dose-film", "pop.py")).read(); TH, ease, obj, circle_ = D.TH, D.ease, D.obj, None
exec(src[src.index("rig = bpy"):src.index("# where the pack floats")])
pk.hide_render = lab.hide_render = False; pk.scale = (1,)*3; rig.scale = (1.02,)*3; rig.location = (2.6, -6.9, PD/2*1.02+.01); rig.rotation_euler = (0, 0, R(-12)); tray.location = (OUT_X, 0, 0); tray.rotation_euler = (0, R(2.2), 0)
[setattr(p, "hide_render", True) for p in petals]; popdome.scale = (1, 1, .55)
tab(-4.5, -7.6, 0, (0, 0, 20), 1.0); tab(-2.9, -8.5, 0, (0, 0, 75), 1.0); tab(-3.75, -7.75, .26, (15, -16, 40), 1.0)
for i in range(70):                                        # a few crumbs of salt
    s = random.uniform(.015, .055); o = box(s, s, s*.8, D.TAB, (random.gauss(-3.6, 1.0), random.gauss(-8.5, .5), s*.35), (random.uniform(0, 30), 0, random.uniform(0, 90)), r=.004)

# ---------- light and camera ----------
sky("interior", .60, .55, (1.05, .95, .86))
d = Vector((.66, .62, -.50)).normalized(); q = d.to_track_quat("-Z", "Y"); L = bpy.data.lights.new("sun", "SUN"); L.energy, L.angle, L.color = 7.5, R(.9), (1, .86, .70); o = bpy.data.objects.new("sun", L); S.collection.objects.link(o); o.rotation_euler = q.to_euler()
for i in range(7):                                         # window blinds, out of shot
    a = R(28+i*3.2); c = Vector((-14, 24, 12.5+i*4.0))-d*60; ax, up = q @ Vector((math.cos(a), math.sin(a), 0)), q @ Vector((-math.sin(a), math.cos(a), 0))
    p = D.obj("slat", [tuple(c+ax*e*90+up*s*.95) for s, e in ((-1, -1), (-1, 1), (1, 1), (1, -1))], [(0, 1, 2, 3)], BLACK, False); p.visible_camera = p.visible_glossy = p.visible_diffuse = p.visible_transmission = False
k = D.area((-18, -36, 24), (0, 0, 4), 16, 16, 2600, (1, .95, .90)); k.visible_glossy = True; D.area((26, 0, 18), (2, 0, 6), 4, 22, 2200, (1, .80, .64))
view((.8, -62, 15.5), (0, 0, 8.3), 79, (-1, -3.5, 4), .55)
S.view_settings.look = "None"; S.view_settings.view_transform = "Khronos PBR Neutral"; S.view_settings.exposure = -.45; S.cycles.adaptive_threshold = .015; S.cycles.sample_clamp_indirect = 6
D.R.filepath = os.path.abspath(OUT); bpy.ops.render.render(write_still=True)
