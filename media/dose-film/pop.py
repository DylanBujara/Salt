"""Homepage film: the tray slides out of the pack, one tab is pushed through the foil, drops into the bottle and dissolves. No bubbles.
Usage: python3 pop.py OUT_DIR first last [step] [samples] [size]     needs: pip install bpy
Bottle, water, tab, haze and lights come from scene.py (the earlier film). 24 frames a second, 192 frames, loops."""
import bpy, math, os, sys
from mathutils import Vector, Matrix
import scene as D
S, obj, mat, ease, FPS = D.S, D.obj, D.mat, D.ease, D.FPS
PW, PH, PD, LEVEL, TH, RIN = D.PW, D.PH, D.PD, D.LEVEL, D.TH, D.RIN
R = math.radians
SLIDE, PRESS, POP, HIT, LAND, GONE, LAST = (.3, 1.15), 1.35, 1.5, 2.2, 3.6, 6.2, 192   # seconds, and the last frame

# ---------- pack rig: local x = along the pack, y = up the label, z = out of the label ----------
TILT = 42                                                  # label leans this far from flat towards the camera
rig = bpy.data.objects.new("rig", None); S.collection.objects.link(rig)
tray = bpy.data.objects.new("tray", None); S.collection.objects.link(tray); tray.parent = rig
pk, lab = D.pk, D.lab
pk.parent = rig; pk.location = (0, 0, 0); pk.rotation_euler = (R(-90), 0, 0)
DARK = mat("slot", Base_Color=(.002, .006, .008, 1), Roughness=.8)
FOIL = mat("foil", Base_Color=(.62, .68, .70, 1), Metallic=.85, Roughness=.38)
FILM = bpy.data.materials.new("film"); FILM.use_nodes = True; t = FILM.node_tree; t.nodes.clear(); n = t.nodes.new   # thin clear plastic: see-through with a soft shine
g, tr, mx, fr, o_ = n("ShaderNodeBsdfGlossy"), n("ShaderNodeBsdfTransparent"), n("ShaderNodeMixShader"), n("ShaderNodeFresnel"), n("ShaderNodeOutputMaterial")
g.inputs["Roughness"].default_value = .12; tr.inputs["Color"].default_value = (.93, .97, .98, 1); fr.inputs["IOR"].default_value = 1.5
for a, b in ((fr.outputs[0], mx.inputs[0]), (tr.outputs[0], mx.inputs[1]), (g.outputs[0], mx.inputs[2]), (mx.outputs[0], o_.inputs[0])): t.links.new(a, b)

def curve(pts, holes, depth, m, z, up, bevel=.015):        # flat plate with round holes
    c = bpy.data.curves.new("p", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = depth/2; c.bevel_depth = bevel; c.bevel_resolution = 2
    for loop in [pts]+holes:
        s = c.splines.new("POLY"); s.points.add(len(loop)-1); s.use_cyclic_u = True
        for p, q in zip(s.points, loop): p.co = (*q, 0, 1)
    c.materials.append(m); o = bpy.data.objects.new("p", c); S.collection.objects.link(o); o.location = (0, 0, z); o.parent = up; return o
circle = lambda x, y, r, k=48: [(x+r*math.cos(2*math.pi*i/k), y+r*math.sin(2*math.pi*i/k)) for i in range(k)]
def rounded(w, h, r, k=8): return [(sx*(w/2-r)+r*math.cos(a0+math.pi/2*i/k), sy*(h/2-r)+r*math.sin(a0+math.pi/2*i/k)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, math.pi/2), (-1, -1, math.pi), (1, -1, 1.5*math.pi)) for i in range(k+1)]
slot = curve(rounded(.5, 4.72, .06), [], .5, DARK, 0, rig); slot.location.x = PW/2-.236

# tray: 10 pockets (5 x 2), each with a tab under a clear dome, on foil
GX, GY, PR, OUT_X = 1.62, 1.08, .80, 4.95
TW, TD = 8.1, 4.5; pockets = [(-TW/2+.81+GX*i, j*GY) for i in range(5) for j in (-1, 1)]; PX, PY = pockets[8]   # the one that pops: outer end, near the camera
curve(rounded(TW, TD, .3), [circle(x, y, PR*.93) for x, y in pockets], .04, FOIL, 0, tray)
def dome(x, y):
    prof = [(PR+.07, .02), (PR+.02, .06)]+[(PR-.02-.12*(1-math.cos(a)), .06+.40*math.sin(a)) for a in [math.pi/2*k/8 for k in range(9)]]+[(.4, .475), (0, .48)]; N = 64
    V = [(r*math.cos(2*math.pi*k/N), r*math.sin(2*math.pi*k/N), z) for r, z in prof for k in range(N)]
    o = obj("dome", V, [(i*N+k, i*N+(k+1) % N, (i+1)*N+(k+1) % N, (i+1)*N+k) for i in range(len(prof)-1) for k in range(N)], FILM); o.location = (x, y, 0); o.parent = tray; return o
TV, TF = D.tab_mesh(0); petals = []; lid = None
for x, y in pockets:
    d = dome(x, y)
    if (x, y) == (PX, PY): popdome = d
    else:
        t = obj("t", TV, TF, D.TAB); t.location = (x, y, .22); t.scale = (.95,)*3; t.rotation_euler = (0, 0, x*2+y); t.parent = tray
    f = curve(circle(0, 0, PR*.94), [], .02, FOIL, 0, tray, 0); f.location = (x, y, -.005)
    if (x, y) == (PX, PY): lid = f
for k in range(7):                                         # torn foil, hinged at the edge of the hole
    a = 2*math.pi*k/7; h = bpy.data.objects.new("h", None); S.collection.objects.link(h); h.parent = tray; h.location = (PX+PR*.92*math.cos(a), PY+PR*.92*math.sin(a), -.01); h.rotation_euler = (0, 0, a)
    w = PR*.92*math.sin(math.pi/7); p = obj("petal", [(0, -w, 0), (0, w, 0), (-PR*.55, w*.34, 0), (-PR*.86, .03*(k % 3-1), 0), (-PR*.5, -w*.4, 0)], [(0, 1, 2, 3, 4)], FOIL, False); p.parent = h; petals.append(p)

# where the pack floats: the popping pocket ends up right above the bottle mouth
rot = Matrix.Rotation(R(-4), 4, "Y") @ Matrix.Rotation(R(TILT), 4, "X"); nrm = rot @ Vector((0, 0, 1)); HOME = Vector((0, -.35, 21.9))-(rot @ Vector((OUT_X+PX, PY, 0)))
rig.rotation_euler = rot.to_euler()

for L in [o for o in S.objects if o.type == "LIGHT"]:      # the earlier key light is close to the floating pack, so ease it off
    if L.data.energy > 10000: L.data.energy = 9500
rim = D.area((8, 10, 30), (-4, 0, 22), 3, 14, 1100, (.55, 1, .93)); rim.visible_glossy = rim.visible_transmission = False
fill = D.area((-7, -30, 30), (-4, 0, 22), 10, 6, 1700, (1, .98, .95)); fill.visible_glossy = fill.visible_transmission = False
CU = [(0, (-2.6, -32.5, 28.6), (-5.0, 0, 20.3)), (1, (1.2, -30, 7.6), (0, 0, 4.2))]

def frame(f):
    s = (f-1)/FPS
    # pack: slides its tray out, flinches as the tab is pushed through, then lifts away while out of shot
    away = ease(POP+.35, 2.9, s)-ease(6.3, 7.7, s); kick = math.exp(-7*(s-POP))*math.sin(22*(s-POP)) if s > POP else 0
    rig.location = HOME+Vector((0, 0, 9*away+.05*math.sin(2*math.pi*s/8)))+nrm*(-.16*(ease(PRESS, POP, s)-ease(POP, POP+.3, s))+.10*kick)
    out = ease(*SLIDE, s)-ease(3.4, 4.6, s); tray.location = (.02+OUT_X*out, 0, 0)
    dent = (ease(PRESS, POP, s)-.25*ease(POP, POP+.3, s))*(s < 4.6); popdome.scale = (1, 1, 1-.72*dent)
    torn = ease(POP-.06, POP+.08, s) if s < 4.6 else 0; lid.hide_render = torn > 0
    for i, p in enumerate(petals): p.hide_render = torn == 0; p.rotation_euler = (0, R(-(84+9*(i % 3))*torn), 0)
    # tab
    me = D.tab.data; k = max(0, min(1, (s-LAND-.15)/(GONE-LAND-.15))); sink = 0 if s < HIT else min(1, (s-HIT)/(LAND-HIT)); wob = math.sin(math.pi*sink)
    D.tab.hide_render = k >= 1 and s < 6.6; whole = s < LAND or s >= 6.6; kk = 0 if whole else k
    if kk < 1:
        V, F = D.tab_mesh(kk); me.clear_geometry(); me.from_pydata(V, [], F); me.polygons.foreach_set("use_smooth", [True]*len(F)); me.update()
    bpy.context.view_layer.update(); D.tab.scale = (.95,)*3; M = tray.matrix_world
    if s < POP or s >= 6.6:                                # still in its pocket
        D.tab.location = M @ Vector((PX, PY, .22-.17*dent)); D.tab.rotation_euler = (M.to_3x3() @ Matrix.Rotation(PX*2+PY, 3, "Z")).to_euler()
    elif s < HIT:                                          # pushed out through the back, then falls into the bottle
        u = s-POP; T = HIT-POP; z0 = 21.9-.1; v0 = 3.5; gr = 2*(z0-LEVEL-v0*T)/T/T; y = -.35+.35*ease(0, .25, u)+.10*math.sin(math.pi*u/T)
        D.tab.location = (.0, y, z0-v0*u-gr*u*u/2); D.tab.rotation_euler = (R(TILT)*(1-u/T)+1.05*u/T, .5*math.sin(math.pi*u/T), .5*u/T)
    else:
        z = LEVEL-(LEVEL-.55-TH/2)*(1-(1-sink)**1.25) if s < LAND else .55+TH*(1-kk)**.9/2+.004; r = s-HIT
        D.tab.location = (.42*wob*math.sin(r*5.2)+.2*sink, .2*wob*math.cos(r*4.1), z); D.tab.rotation_euler = (1.05*(1-sink)+.32*wob*math.sin(r*6.5), .28*wob*math.sin(r*5.7), .5+min(r, LAND-HIT)*.35)
    # mineral haze, ripple
    h = math.sin(math.pi*min(1, max(0, (s-LAND)/(GONE+.5-LAND))))**1.2; D.haze.hide_render = h < .02; D.dens.inputs[1].default_value = .55*h; g = max(0, s-LAND)
    D.haze.scale = (min(2.9, 1+.42*g), min(2.9, 1+.42*g), .32+.16*g); D.haze.location = (.2*max(0, 1-g*.3), 0, .56+D.haze.scale.z*1.02); D.noi.inputs["W"].default_value = s*.35
    rt = s-HIT
    for v, z0 in zip(D.water.data.vertices, D.base_z):
        if z0 > LEVEL-1e-3:
            r = math.hypot(v.co.x, v.co.y); amp = .13*math.exp(-1.9*rt)*math.exp(-((r-rt*7)/2.4)**2) if rt > 0 else 0
            v.co.z = z0+amp*math.cos((r-rt*7)*3.2)*(1-ease(RIN-.5, RIN, r))
    D.water.data.update()
    c = ease(POP+.05, 3.5, s)-ease(6.2, 7.95, s); a = Vector(CU[0][1]).lerp(Vector(CU[1][1]), c); b = Vector(CU[0][2]).lerp(Vector(CU[1][2]), c)
    D.cam.location = a; D.cam.rotation_euler = (b-a).to_track_quat("-Z", "Y").to_euler(); D.cd.dof.focus_distance = (Vector((0, -.6, b.z))-a).length

if __name__ == "__main__":
    for f in range(D.F0, D.F1+1, D.STEP):
        p = os.path.join(D.OUT, f"f{f:04d}.png")
        if os.path.exists(p): continue
        frame(f); S.frame_set(f); D.R.filepath = p; bpy.ops.render.render(write_still=True)
