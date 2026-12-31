"""Gear for the lifestyle slides: weights, desk, tools and parcels. 1 unit = 1 cm."""
import bpy, math
from mathutils import Vector
R = math.radians
def build(shot, D, S, h):
    pose, pk, tabs, bottle, slab, mat = h["pose"], h["pk"], h["tabs"], h["bottle"], h["slab"], D.mat
    BLACK = mat("black", Base_Color=(.016, .017, .02, 1), Roughness=.5); STEEL = mat("steel", Base_Color=(.66, .67, .68, 1), Metallic=1, Roughness=.27)
    WHITE = mat("white", Base_Color=(.80, .79, .75, 1), Roughness=.6)
    def smooth(o): [setattr(f, "use_smooth", True) for f in o.data.polygons]; return o
    def bev(o, w, n=4): b = o.modifiers.new("b", "BEVEL"); b.width = w; b.segments = n; b.limit_method = "ANGLE"; return o
    def empty(loc, rz=0):
        e = bpy.data.objects.new("e", None); S.collection.objects.link(e); e.location = loc; e.rotation_euler = (0, 0, R(rz)); return e
    def cyl(r, d, m, loc, rot=(0, 0, 0), parent=None, n=96, w=.08, r2=None):
        bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r if r2 is None else r2, depth=d, vertices=n, location=loc, rotation=[R(v) for v in rot])
        o = bpy.context.object; o.data.materials.append(m); o.parent = parent; return bev(smooth(o), w)
    def box(w, d, hh, m, loc, rz=0, parent=None, r=.12, vert=0):
        o = slab("p", w, d, hh, m, loc, rz, r, 4, vert); o.parent = parent; return o
    def outline(pts, holes, depth, m, loc, rot, parent=None):
        c = bpy.data.curves.new("c", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = depth; c.bevel_depth = .05; c.bevel_resolution = 3
        for p in [pts]+holes:
            sp = c.splines.new("POLY"); sp.points.add(len(p)-1); sp.use_cyclic_u = True
            for q, (x, y) in zip(sp.points, p): q.co = (x, y, 0, 1)
        o = bpy.data.objects.new("c", c); S.collection.objects.link(o); c.materials.append(m); o.location = loc; o.rotation_euler = [R(v) for v in rot]; o.parent = parent; return o

    if shot == "lifter":
        RUB = mat("rubber", Base_Color=(.018, .02, .023, 1), Roughness=.62)
        e = empty((-4.2, 6.6, 4.33), 9)                    # hex dumbbell
        for s in (-1, 1):
            cyl(5, 5.4, RUB, (s*7.6, 0, 0), (0, 90, 0), e, 6, .5); cyl(2.6, .5, STEEL, (s*4.75, 0, 0), (0, 90, 0), e); cyl(2.5, .12, STEEL, (s*10.33, 0, 0), (0, 90, 0), e)
        cyl(1.35, 10, STEEL, (0, 0, 0), (0, 90, 0), e)
        for k in range(-16, 17): cyl(1.41, .10, STEEL, (k*.25, 0, 0), (0, 90, 0), e, 48, .03)
        bottle(9.4, 3.4); pose(pk, 1.18, (-2.4, -3.4, D.PH/2*1.18), (0, 0, 12))
        tabs((-6.5, -8.0, .17, (0, 0, .4)), (6.1, -7.6, .17, (0, 0, 1.3)), (4.7, -8.4, .17, (0, 0, .2)))
        return (1.2, -56, 17), (0, 0, 7.6), 64, (-2, -4, 4)
    if shot == "business":
        ALU = mat("alu", Base_Color=(.50, .51, .53, 1), Metallic=.85, Roughness=.38); SCR = mat("scr", Base_Color=(.004, .012, .016, 1), Roughness=.25)
        e = empty((-3.6, 5.0, 0), 10); box(22, 15, .8, ALU, (0, 0, .42), 0, e, .15, .9); box(19.4, 6.4, .06, BLACK, (0, 1.9, .83), 0, e, .02, .3); box(7.4, 4.4, .05, STEEL, (0, -4.6, .82), 0, e, .02, .3)
        for i in range(4):
            for k in range(13): box(1.26, 1.26, .10, mat("key", Base_Color=(.03, .032, .036, 1), Roughness=.6) if i+k == 0 else bpy.data.materials["key"], (-8.7+k*1.45, -.5+i*1.5, .89), 0, e, .03)
        lid = empty((0, 7.3, .7)); lid.parent = e; lid.rotation_euler = (R(-14), 0, 0); box(22, .5, 14.4, ALU, (0, 0, 7.3), 0, lid, .15); box(21, .06, 13.3, SCR, (0, -.27, 7.3), 0, lid, .02)
        AQ = bpy.data.materials.new("glow"); AQ.use_nodes = True; b = AQ.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.05, .8, .62, 1); b.inputs["Emission Color"].default_value = (.05, .85, .64, 1); b.inputs["Emission Strength"].default_value = .75
        OR = AQ.copy(); b = OR.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = b.inputs["Emission Color"].default_value = (1, .14, .04, 1)
        for i, v in enumerate((2.2, 3.1, 2.8, 4.2, 5.0, 6.4, 8.0)): box(1.5, .05, v, OR if i == 6 else AQ, (-7.2+i*2.4, -.33, 2.2+v/2), 0, lid, .01)
        bottle(11.2, 1.6); pose(pk, 1.12, (-4.4, -7.2, D.PH/2*1.12), (0, 0, 12))
        NB = mat("nb", Base_Color=(.02, .045, .06, 1), Roughness=.7); box(8.2, 5.6, .7, WHITE, (5.0, -8.2, .36), -14, None, .05); box(8.5, 5.9, .12, NB, (5.0, -8.2, .76), -14, None, .05)
        p = empty((5.0, -8.4, 1.13), 8); cyl(.3, 6.6, BLACK, (0, 0, 0), (0, 90, 0), p); cyl(.3, .9, STEEL, (3.7, 0, 0), (0, 90, 0), p, r2=.06); cyl(.31, .25, STEEL, (.4, 0, 0), (0, 90, 0), p)
        return (1.2, -56, 19), (.4, 0, 7.4), 64, (-3, -7, 4)
    if shot == "trades":
        YEL = mat("yel", Base_Color=(.86, .43, .012, 1), Roughness=.33); e = empty((-4.6, 5.2, 1.0), -18)
        a, V, F, nu, nv = 7.6, [], [], 96, 28              # hard hat: ribbed dome, then a brim longer at the front
        for j in range(nv+1):
            t = math.pi/2*j/nv
            for i in range(nu):
                u = 2*math.pi*i/nu; x, y, z = a*1.12*math.cos(t)*math.cos(u), a*.95*math.cos(t)*math.sin(u), a*.98*math.sin(t)
                rib = sum(math.exp(-((y-c)/.55)**2) for c in (-2.3, 0, 2.3))*.32*min(1, z/2.2); V.append((x*(1+rib*.03), y, z+rib))
        for j in range(nv): F += [(j*nu+i, j*nu+(i+1) % nu, (j+1)*nu+(i+1) % nu, (j+1)*nu+i) for i in range(nu)]
        o = D.obj("dome", V, F, YEL); o.parent = e
        V, F = [], []
        for k, z in ((0, 0), (1, -.35)):
            for i in range(nu):
                u = 2*math.pi*i/nu; ext = 1.0+3.6*max(0, -math.cos(u-.0))**2.2; V.append(((a*1.12+(ext if k else -.1))*math.cos(u), (a*.95+(min(ext, 1.6) if k else -.1))*math.sin(u), z))
        F = [(i, (i+1) % nu, nu+(i+1) % nu, nu+i) for i in range(nu)]; o = D.obj("brim", V, F, YEL); o.parent = e; sd = o.modifiers.new("s", "SOLIDIFY"); sd.thickness = .4; bev(o, .12)
        bottle(9.0, 3.0); pose(pk, 1.18, (1.2, -4.0, D.PH/2*1.18), (0, 0, 10))
        arc = lambda cx, cy, r, a0, a1, n=24: [(cx+r*math.cos(R(a0+(a1-a0)*i/n)), cy+r*math.sin(R(a0+(a1-a0)*i/n))) for i in range(n+1)]
        sp = arc(0, 0, 1.45, 28, 332)+[(8.2, -.62)]+arc(9.8, 0, 1.75, 202, 318, 12)+[(9.9, -.75), (9.5, -.05), (9.5, .1), (9.9, .85)]+arc(9.8, 0, 1.75, 44, 158, 12)+[(8.2, .62)]
        outline(sp, [arc(0, 0, .85, 0, 300, 5)], .22, STEEL, (-10.4, -7.8, .3), (0, 0, 10))
        tabs((7.6, -7.4, .17, (0, 0, .4)), (6.3, -8.4, .17, (0, 0, 1.3)))
        return (1.2, -56, 18), (-.2, 0, 7.4), 64, (1, -5, 4)
    KR = mat("kraft", Base_Color=(.46, .245, .105, 1), Roughness=.85); TP = mat("tape", Base_Color=(.62, .40, .20, 1), Roughness=.3); INK = BLACK
    def parcel(w, d, hh, loc, rz):
        e = empty(loc, rz); box(w, d, hh, KR, (0, 0, hh/2), 0, e, .16); box(1.9, d+.03, .03, TP, (0, 0, hh+.004), 0, e, .005); box(1.9, .03, 2.6, TP, (0, -d/2-.004, hh-1.3), 0, e, .005)
        box(5.0, .04, 3.3, WHITE, (w/2-3.5, -d/2-.012, hh*.42), 0, e, .005)
        x = w/2-5.5
        for i, t in enumerate((.10, .22, .08, .16, .08, .26, .10, .10, .20, .08, .14, .24, .08, .12)): box(t, .02, 1.3, INK, (x+t/2, -d/2-.04, hh*.42-.7), 0, e, .002); x += t+.12+(i % 3)*.05
        for k, l in ((1.1, 3.4), (.65, 2.4)): box(l, .02, .16, INK, (w/2-5.5+l/2, -d/2-.04, hh*.42+k), 0, e, .002)
    parcel(18, 13, 8.6, (-3.4, 4.6, 0), 8); parcel(12.5, 9.5, 5.6, (-4.4, 5.0, 8.62), -7)
    bottle(9.8, 2.2); pose(pk, 1.18, (-2.8, -5.6, D.PH/2*1.18), (0, 0, 12))
    ORG = mat("org", Base_Color=(.85, .12, .03, 1), Roughness=.35); r = D.revolve("roll", [(2.0, 0), (3.1, 0), (3.1, 2.2), (2.0, 2.2), (2.0, 0)], ORG); r.location = (6.2, -6.8, .02); bev(r, .08)
    c = D.revolve("core", [(1.75, 0), (2.0, 0), (2.0, 2.2), (1.75, 2.2), (1.75, 0)], KR); c.location = (6.2, -6.8, .02)
    tabs((1.9, -8.8, .17, (0, 0, .4)), (-7.8, -8.6, .17, (0, 0, 1.3)))
    return (1.2, -56, 18), (.2, 0, 7.8), 64, (-2, -6, 4)
