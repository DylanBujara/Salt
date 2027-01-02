"""The other four carousel sets in the same look as runner.py: burnt orange wall, blind shadows, oak table, photo-real props.
Usage: python3 sets.py gym|office|site|parcels OUT.png [samples] [size]     Run finish.py afterwards."""
import os, sys
SET = sys.argv.pop(1); HERE_ = os.path.dirname(os.path.abspath(__file__)); RUN = open(os.path.join(HERE_, "runner.py")).read()
part = lambda a, b: RUN[RUN.index(a):RUN.index(b)]
exec(RUN[:RUN.index("# ---------- set ----------")])
exec(part('D.obj("wall"', "# desk calendar"))
def bottle(x, y): exec(part("# steel bottle", "# packs").replace("bx, by, bh, br = 7.4, 3.6", f"bx, by, bh, br = {x}, {y}"), globals())
def tray_pack(loc, rz, k=1.02):
    exec(part("# open pack with", "tab(-4.5"), globals()); rig.scale = (k,)*3; rig.location = (loc[0], loc[1], loc[2]+PD/2*k+.01); rig.rotation_euler = (0, 0, R(rz))
def loose(x, y, n=70):                                     # three tabs and a little salt dust
    tab(x-.85, y+.5, 0, (0, 0, 20), 1.0); tab(x+.75, y-.4, 0, (0, 0, 75), 1.0); tab(x-.1, y+.35, .26, (15, -16, 40), 1.0); dust(x, y-.4, n, D.TAB)
def dust(x, y, n, m, sx=1.0, sy=.5, lo=.015, hi=.055):
    for i in range(n): s = random.uniform(lo, hi); box(s, s, s*.8, m, (random.gauss(x, sx), random.gauss(y, sy), s*.35), (random.uniform(0, 30), 0, random.uniform(0, 90)), r=.004)
def glow(name, c, e):
    m = mat(name, Base_Color=(*c, 1), Roughness=.3); N_(m)["Emission Color"].default_value = (*c, 1); N_(m)["Emission Strength"].default_value = e; return m
arc = lambda cx, r, p, q, n=24: [(cx+r*math.cos(R(p+(q-p)*i/n)), r*math.sin(R(p+(q-p)*i/n))) for i in range(n+1)]
IRON = worn(bump(mat("iron", Base_Color=(.020, .020, .022, 1), Roughness=.6), 9, .5, .025, 8), .5, .72, .8); CREAM = bump(mat("cream", Base_Color=(.78, .74, .66, 1), Roughness=.7), 18, .3, .01)

if SET == "gym":
    g = group((-5.0, 5.4, 7.75), (-7, 0, 12))              # bumper plate leaning on the wall side
    lathe([(1.35, -1.0), (2.9, -1.0), (3.15, -.72), (5.7, -.72), (5.95, -1.0), (7.35, -1.0), (7.6, -.8), (7.7, -.5), (7.7, .5), (7.6, .8), (7.35, 1.0), (1.35, 1.0), (1.35, -1.0)], IRON, (0, 0, 0), (-90, 0, 0), g, .05)
    lathe([(1.28, -1.12), (2.15, -1.12), (2.25, -1.02), (2.25, 1.05), (1.28, 1.05), (1.28, -1.12)], STEEL, (0, 0, 0), (-90, 0, 0), g)
    lathe([(6.95, -1.02), (7.12, -1.02), (7.12, -.9), (6.95, -.9), (6.95, -1.02)], CAP, (0, 0, 0), (-90, 0, 0), g, 0)
    words("10", 2.2, CREAM, (0, -.74, 4.35), (90, 0, 0), g, .05); words("KG", 1.5, CREAM, (0, -.74, -4.5), (90, 0, 0), g, .05)
    bottle(7.9, 3.8)
    h = group((3.4, 1.2, 2.75), (0, 0, -12))               # hex dumbbell with a knurled steel handle
    for s_ in (-1, 1): cyl(3.15, 3.3, RUBBER, (s_*4.4, 0, 0), (0, 90, 0), h, 6, .35); cyl(1.75, .1, STEEL, (s_*6.07, 0, 0), (0, 90, 0), h, 64, .03); cyl(1.45, .05, IRON, (s_*6.14, 0, 0), (0, 90, 0), h, 64, .01)
    cyl(.82, 6, STEEL, (0, 0, 0), (0, 90, 0), h)
    for k in range(20):
        for w_ in (-1, 1): tube([(-2.6+5.2*i/40, .83*math.cos(2*math.pi*k/20+w_*i*.13), .83*math.sin(2*math.pi*k/20+w_*i*.13)) for i in range(41)], .022, STEEL, h)
    pack((3.3, 1.5, 5.5), -11, 1.25, tilt=-3); pack((-2.2, -2.7, 0), 8, 1.38, tilt=-3); tray_pack((2.8, -6.9, 0), -12)
    CH_ = bump(mat("chalk", Base_Color=(.86, .85, .83, 1), Roughness=.95, Specular_IOR_Level=.1), 2.2, .9, .14, 12)
    box(3.0, 2.8, 1.8, CH_, (-9.6, -4.4, .9), (0, 0, 24), r=.16); box(2.2, 1.9, 1.15, CH_, (-9.4, -4.3, 2.4), (3, 2, -14), r=.16); dust(-8.6, -6.6, 260, CH_, 1.3, .6, .01, .09); loose(-3.6, -8.0)
elif SET == "office":
    ALU = worn(mat("alu", Base_Color=(.42, .42, .44, 1), Metallic=1, Roughness=.36), .30, .42); KEY = mat("key", Base_Color=(.02, .02, .022, 1), Roughness=.55); GLS = mat("gls", Base_Color=(.003, .008, .011, 1), Roughness=.5, Specular_IOR_Level=.12)
    g = group((-3.4, 3.6, 0), (0, 0, 8)); box(19, 12.6, .6, ALU, (0, 0, .36), up=g, r=.14, corner=.9); [box(1.05, .95, .08, KEY, (-7.9+k*1.22, .1+i*1.12, .69), up=g, r=.03, corner=.12) for i in range(5) for k in range(14)]
    l = group((0, 6.2, .6), (-14, 0, 0)); l.parent = g; box(19, .38, 12.3, ALU, (0, 0, 6.2), up=l, r=.13); box(18.5, .05, 11.8, KEY, (0, -.2, 6.2), up=l, r=.02); box(17.9, .04, 11.1, GLS, (0, -.23, 6.25), up=l, r=.01)
    A, O, W_ = glow("ga", (.03, .62, .45), .75), glow("go", (1, .13, .02), .8), glow("gw", (.55, .60, .60), .35)
    for i, v in enumerate((1.7, 2.3, 2.1, 3.1, 3.9, 4.9, 6.2)): box(1.15, .03, v, O if i == 6 else A, (-6.9+i*1.75, -.262, 3.6+v/2), up=l, r=.008)
    for z in (3.55, 5.6, 7.65, 9.7): box(13.2, .02, .035, W_, (-1.3, -.255, z), up=l, r=.002)
    words("Training week", .8, W_, (-4.6, -.27, 10.75), (90, 0, 0), l, .004)
    PC = bump(mat("pc", Base_Color=(.018, .018, .020, 1), Roughness=.6), 22, .25, .012); LID = worn(mat("lid", Base_Color=(.015, .015, .016, 1), Roughness=.35), .28, .42); SL = bump(mat("sleeve", Base_Color=(.80, .085, .012, 1), Roughness=.8), 12, .4, .02)
    cx, cy = 8.6, .2; lathe([(0, 0), (2.05, 0), (2.12, .12), (2.9, 8.4), (0, 8.4)], PC, (cx, cy, 0)); lathe([(2.46, 2.7), (2.80, 6.5), (2.86, 6.5), (2.52, 2.7), (2.46, 2.7)], SL, (cx, cy, 0))
    lathe([(2.9, 8.3), (3.06, 8.35), (3.1, 8.5), (3.04, 8.75), (2.8, 8.85), (2.66, 9.45), (2.5, 9.55), (2.35, 9.45), (2.3, 9.2), (0, 9.15)], LID, (cx, cy, 0), w=.03)
    LEA = photo("leather", 9, .8, .9, (.20, .26, .30), fine=.2, gain=.8); n_ = group((3.9, -6.3, 0), (0, 0, -12)); box(9.4, 6.0, .10, LEA, (0, 0, .06), up=n_, r=.04, corner=.35); [box(9.15-.02*(i % 2), 5.75-.03*(i % 3), .05, PAPER, (.04, 0, .15+i*.056), up=n_, r=.01) for i in range(11)]; box(9.4, 6.0, .10, LEA, (0, 0, .82), up=n_, r=.04, corner=.35)
    pack((3.3, -1.2, 0), -10, 1.25, tilt=-3); pack((-3.6, -3.7, 0), 8, 1.34, tilt=-3); tray_pack((3.0, -6.3, .88), -13, .86)
    p = group((-6.6, -8.3, .27), (0, 0, 10)); cyl(.26, 5.4, LID, (0, 0, 0), (0, 90, 0), p, r2=.24); cyl(.27, .22, CAP, (.5, 0, 0), (0, 90, 0), p); cyl(.24, .9, STEEL, (3.1, 0, 0), (0, 90, 0), p, r2=.05); box(2.0, .14, .06, STEEL, (-1.6, 0, .3), up=p, r=.02); loose(-1.7, -8.3)
elif SET == "site":
    HAT = worn(mat("hat", Base_Color=(.80, .36, .006, 1), Roughness=.3, Coat_Weight=.25, Coat_Roughness=.2), .26, .44, .5, .05); g = group((-5.6, 7.0, .7), (0, 0, -24)); g.scale = (.95,)*3; a, nu, nv, V = 7.1, 160, 50, []
    for j in range(nv+1):
        t = math.pi/2*j/nv
        for i in range(nu):
            u = 2*math.pi*i/nu; x, y, z = a*1.12*math.cos(t)*math.cos(u), a*.95*math.cos(t)*math.sin(u), a*1.12*math.sin(t); V.append((x, y, z+sum(math.exp(-((y-c)/.5)**4) for c in (-2.3, 0, 2.3))*.34*min(1, max(0, z-1.2)/2.6)))
    o = D.obj("dome", V, [(j*nu+i, j*nu+(i+1) % nu, (j+1)*nu+(i+1) % nu, (j+1)*nu+i) for j in range(nv) for i in range(nu)], HAT); o.parent = g; V = []
    for k, z in ((-.1, 0), (.5, -.10), (1, -.38)):
        for i in range(nu): u = 2*math.pi*i/nu; e = .9+2.2*max(0, -math.cos(u))**2.2; q_ = max(k, 0); V.append(((a*1.12+e*q_-.08)*math.cos(u), (a*.95+min(e, 1.4)*q_-.08)*math.sin(u), z))
    o = D.obj("brim", V, [(r_*nu+i, r_*nu+(i+1) % nu, (r_+1)*nu+(i+1) % nu, (r_+1)*nu+i) for r_ in range(2) for i in range(nu)], HAT); o.parent = g; m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .3; bev(o, .1)
    bottle(7.9, 3.8); pack((3.5, 1.2, 0), -7, 1.28, True); pack((3.6, 1.0, PD*1.28), -2, 1.28, True); pack((3.5, 1.5, PD*2.56), -11, 1.28, tilt=-2); pack((-.9, -2.7, 0), 8, 1.36, tilt=-3); tray_pack((3.0, -6.9, 0), -12)
    t_ = group((-9.5, -4.6, 0), (0, 0, 20)); box(4.5, 2.4, 4.3, RUBBER, (0, 0, 2.2), up=t_, r=.42); box(3.7, 2.5, 3.5, HAT, (0, 0, 2.3), up=t_, r=.3); cyl(1.35, .14, RUBBER, (0, -1.27, 2.4), (90, 0, 0), t_); cyl(1.22, .1, STEEL, (0, -1.33, 2.4), (90, 0, 0), t_)
    shape(arc(0, 1.15, 28, 332)+[(5.6, -.45)]+arc(6.9, 1.35, 202, 318, 12)+[(7.0, -.6), (6.65, -.05), (6.65, .1), (7.0, .66)]+arc(6.9, 1.35, 44, 158, 12)+[(5.6, .45)], [arc(0, .68, 0, 300, 5)], .17, STEEL, (-7.4, -8.7, .2), (0, 0, 6)).scale = (.68, .68, .8)
else:
    KR2 = grain(mat("kr2", Base_Color=(.42, .235, .11, 1), Roughness=.84, Specular_IOR_Level=.2), 3.5, .24, .05); TP = mat("tp", Base_Color=(.46, .27, .12, 1), Roughness=.2, Coat_Weight=.4); LB = worn(mat("lb", Base_Color=(.82, .80, .76, 1), Roughness=.55), .45, .6)
    def parcel(w, d, h, loc, rz):
        g = group(loc, (0, 0, rz)); box(w, d, h-.1, KR2, (0, 0, h/2-.05), up=g, r=.12); [box(w-.02, d/2-.035, .13, KR2, (0, s*d/4, h-.03), up=g, r=.04) for s in (-1, 1)]; box(2.0, d+.03, .015, TP, (.4, 0, h+.045), up=g, r=.003); box(2.0, .015, 2.3, TP, (.4, -d/2-.01, h-1.1), up=g, r=.003)
        x = -w/2+.8; box(5.2, .02, 3.5, LB, (x+2.2, -d/2-.015, h*.52), (0, -1.2, 0), up=g, r=.003)
        while x < -w/2+4.9: t = random.choice((.05, .05, .1, .15)); box(t, .012, 1.2, INK, (x+t/2, -d/2-.03, h*.52-.75), up=g, r=.001); x += t+random.choice((.05, .06, .1, .14))
        for i, k in enumerate((3.2, 4.0, 2.4)): box(k, .012, .15, INK, (-w/2+.8+k/2, -d/2-.03, h*.52+1.25-i*.42), up=g, r=.001)
        return h+.06
    h = parcel(15.5, 10, 7.2, (-3.6, 4.6, 0), 7); parcel(9.6, 7.6, 4.9, (-6.0, 5.0, h), -6); pack((2.0, 2.4, h), -11, 1.05, tilt=-3); bottle(8.2, 3.4)
    pack((4.7, -.6, 0), -12, 1.22, tilt=-3); pack((-2.5, -3.2, 0), 9, 1.38, tilt=-3); tray_pack((3.0, -6.9, 0), -12)
    lathe([(1.75, 0), (2.85, 0), (2.9, .06), (2.9, 2.04), (2.85, 2.1), (1.75, 2.1), (1.75, 0)], CAP, (-9.9, -4.5, .02), w=.02); lathe([(1.5, 0), (1.75, 0), (1.75, 2.1), (1.5, 2.1), (1.5, 0)], KR2, (-9.9, -4.5, .02)); loose(-4.4, -8.2)
exec(RUN[RUN.index("# ---------- light and camera"):])
