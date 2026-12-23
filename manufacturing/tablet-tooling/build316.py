"""SS316 version of the 10mm die set: 11x17 in drawing package (PDF), STEP parts and logo DXF, all in ./ss316/.
Usage: python3 build316.py     needs: pip install cadquery ezdxf shapely reportlab
The logo outline comes from the artwork section of build.py, so both versions always carry the same logo."""
import math, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); OUTDIR = os.path.join(HERE, "ss316"); os.makedirs(OUTDIR, exist_ok=True)
src = open(os.path.join(HERE, "build.py")).read()
def swap(a, b):
    global src
    assert src.count(a) == 1, a; src = src.replace(a, b)
swap("OUT = os.path.dirname(os.path.abspath(__file__))", "OUT = OUTDIR")
swap("P_DIA, P_LEN, HEAD_D, HEAD_H = 9.965, 45, 20, 10", "P_DIA, P_LEN, HEAD_D, HEAD_H = 9.950, 45, 19.05, 10")
swap("DIE_OD, DIE_H, DIE_ID = 38, 35, 10.0075", "DIE_OD, DIE_H, DIE_ID = 38.1, 35, 10.0075")
swap("CH_W, CH_H, LAND = 0.50, 0.30, 0.10", "CH_W, CH_H, LAND = 0.50, 0.30, 0.20")
src = src.replace('"seasurge-10mm-logo-', '"SS316-logo-')
exec(src[:src.index("parts = {")])                       # artwork, DXF export, rim() and punch()
from OCP.BRepGProp import BRepGProp; from OCP.GProp import GProp_GProps
from reportlab.pdfbase import pdfmetrics; from reportlab.pdfbase.ttfonts import TTFont

R = P_DIA/2; FLAT = R-LAND-CH_W
def vol(w): g = GProp_GProps(); BRepGProp.VolumeProperties_s(w.val().wrapped, g, 1e-6); return g.Mass()
def rev(pts): return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
def shoulder(z, r, rad):                                 # root fillet between a shank and its shoulder
    a = cq.Workplane("XZ").moveTo(r-.2, z-.2).lineTo(r+rad, z-.2).lineTo(r+rad, z).threePointArc((r+rad*(1-math.sqrt(.5)), z+rad*(1-math.sqrt(.5))), (r, z+rad)).lineTo(r-.2, z+rad).close()
    return a.revolve(360, (0, 0, 0), (0, 1, 0))
b, D = DIE_ID/2, DIE_OD/2
parts = {
 "A-die": rev([(b+.4, 0), (D-1, 0), (D, 1), (D, DIE_H-1), (D-1, DIE_H), (b+.5, DIE_H), (b, DIE_H-1.5), (b, .4)]),
 "B-base-plug": cq.Workplane("XY").circle(D).extrude(BASE_H).faces("<Z").chamfer(.5).faces(">Z").workplane().circle(R).extrude(PLUG_LEN).union(rim(BASE_H+PLUG_LEN)).union(shoulder(BASE_H, R, .25)),
 "C-plain-punch": punch(False).union(shoulder(HEAD_H, R, 1)),
 "D-logo-punch": punch(True).union(shoulder(HEAD_H, R, 1)),
 "E-ejection-ring": rev([(RING_ID/2, 0), (D-.5, 0), (D, .5), (D, RING_H-.5), (D-.5, RING_H), (RING_ID/2, RING_H)]),
}
mass = {}
for n, w in parts.items():
    v = w.val(); assert v.isValid() and w.solids().size() == 1, n
    cq.exporters.export(w, at(f"SS316-{n}.step")); back = cq.importers.importStep(at(f"SS316-{n}.step")); mass[n[0]] = vol(back)*.00799
    bb = v.BoundingBox(); print(n, "%.3f x %.3f x %.3f" % (bb.xlen, bb.ylen, bb.zlen), "%.0f g" % mass[n[0]])
rel = vol(parts["D-logo-punch"])-vol(parts["C-plain-punch"]); want = DEPTH/3*(tab.area+top_t.area+math.sqrt(tab.area*top_t.area))
print("logo relief volume %.3f, expected %.3f" % (rel, want)); assert abs(rel/want-1) < .02

# ---------- stress check at the full rating of the press ----------
F = 2000*4.44822; p = F/(math.pi*25); punch_s = F/(math.pi*R*R); K = DIE_OD/10; hoop = p*(K*K+1)/(K*K-1); die_s = hoop+p
print("load %.0f N, face %.0f MPa, punch %.0f MPa, die bore worst case (Tresca) %.0f MPa" % (F, p, punch_s, die_s))

# ---------- drawing helpers: page in mm, origin bottom left ----------
fd = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("T", fd+"DejaVuSans.ttf")); pdfmetrics.registerFont(TTFont("B", fd+"DejaVuSans-Bold.ttf"))
W, H = 431.8, 279.4; TOTAL = 8
c = canvas.Canvas(at("SeaSurge-10mm-die-set-SS316-drawings.pdf"), pagesize=(W*mm, H*mm)); c.setTitle("SeaSurge 10 mm die set, SS316, drawing package SS-TOOL-011")
K0, G = black, HexColor("#44545b"); sheet = [0]
def line(x1, y1, x2, y2, w=.25, col=K0, dash=None):
    c.setStrokeColor(col); c.setLineWidth(w*mm); c.setDash(*(dash or ([], 0))); c.line(x1*mm, y1*mm, x2*mm, y2*mm); c.setDash()
def text(x, y, t, s=3, al="l", f="T", col=K0, rot=0):
    c.saveState(); c.translate(x*mm, y*mm); c.rotate(rot); c.setFont(f, s*mm); c.setFillColor(col)
    {"l": c.drawString, "c": c.drawCentredString, "r": c.drawRightString}[al](0, 0, t); c.restoreState()
def poly(pts, w=.5, fill=None, hatch=False, stroke=True, close=True):
    q = c.beginPath(); q.moveTo(pts[0][0]*mm, pts[0][1]*mm); [q.lineTo(x*mm, y*mm) for x, y in pts[1:]]
    if close: q.close()
    if hatch:
        c.saveState(); c.clipPath(q, stroke=0); xs, ys = [a for a, _ in pts], [a for _, a in pts]; h = max(ys)-min(ys); x = min(xs)-h
        while x < max(xs): line(x, min(ys), x+h, max(ys), .13, G); x += 2.6
        c.restoreState(); q = c.beginPath(); q.moveTo(pts[0][0]*mm, pts[0][1]*mm); [q.lineTo(x*mm, y*mm) for x, y in pts[1:]]; q.close()
    if fill: c.setFillColor(fill)
    c.setStrokeColor(K0); c.setLineWidth(w*mm); c.drawPath(q, fill=1 if fill else 0, stroke=1 if stroke else 0)
def circ(x, y, r, w=.5, dash=None): c.setStrokeColor(K0); c.setLineWidth(w*mm); c.setDash(*(dash or ([], 0))); c.circle(x*mm, y*mm, r*mm, fill=0); c.setDash()
CL = ([12, 3, 3, 3], 0)
def arrow(x, y, a):
    q = c.beginPath(); q.moveTo(x*mm, y*mm)
    for e in (.17, -.17): q.lineTo((x+2.6*math.cos(a+e))*mm, (y+2.6*math.sin(a+e))*mm)
    q.close(); c.setFillColor(K0); c.drawPath(q, fill=1, stroke=0)
inch = lambda v, n=3: f"[{v/25.4:.{n}f}]"
def label(x, y, lines, al="c", rot=0):
    if isinstance(lines, str): lines = [lines]
    for i, t in enumerate(lines): text(x + (0 if not rot else i*3.9), y - (i*3.9 if not rot else 0), t, 3 if i == 0 else 2.5, al, rot=rot, col=K0 if i == 0 else G)
def dimh(x1, x2, y, y1, y2, lines, out=False, tx=None):  # horizontal dimension at y, extension lines from y1 / y2
    for x, yy in ((x1, y1), (x2, y2)):
        if yy is not None: s = 1 if y > yy else -1; line(x, yy+s*1, x, y+s*1.5, .13)
    if out: line(x1-9, y, x1, y, .18); line(x2, y, x2+9, y, .18); arrow(x1, y, math.pi); arrow(x2, y, 0); label(tx if tx else x2+10, y-1, lines, "l")
    else: line(x1, y, x2, y, .18); arrow(x1, y, 0); arrow(x2, y, math.pi); up(((x1+x2)/2 if tx is None else tx), y, lines)
def back(x, y, t, s):                                    # white patch so centrelines do not run through text
    w = pdfmetrics.stringWidth(t, "T", s); c.setFillColor(white); c.rect((x-w/2-.4)*mm, (y-.5)*mm, (w+.8)*mm, (s+.1)*mm, fill=1, stroke=0)
def up(x, y, lines):
    if isinstance(lines, str): lines = [lines]
    back(x, y+1.2, lines[0], 3); text(x, y+1.2, lines[0], 3, "c")
    for i, t in enumerate(lines[1:]): back(x, y-3.4-i*3.6, t, 2.5); text(x, y-3.4-i*3.6, t, 2.5, "c", col=G)
def dimv(y1, y2, x, x1, x2, lines, out=False):
    for y, xx in ((y1, x1), (y2, x2)):
        if xx is not None: s = 1 if x > xx else -1; line(xx+s*1, y, x+s*1.5, y, .13)
    if isinstance(lines, str): lines = [lines]
    if out: line(x, y1-8, x, y1, .18); line(x, y2, x, y2+8, .18); arrow(x, y1, -math.pi/2); arrow(x, y2, math.pi/2)
    else: line(x, y1, x, y2, .18); arrow(x, y1, math.pi/2); arrow(x, y2, -math.pi/2)
    if out: label(x+3, y2+4, lines, "l")
    else:
        text(x-1.2, (y1+y2)/2, lines[0], 3, "c", rot=90)
        for i, t in enumerate(lines[1:]): text(x+3.4+i*3.6, (y1+y2)/2, t, 2.5, "c", rot=90, col=G)
def leader(x, y, x2, y2, lines, side=1):
    line(x, y, x2, y2, .18); arrow(x, y, math.atan2(y2-y, x2-x)); line(x2, y2, x2+side*5, y2, .18); label(x2+side*6, y2-1, lines, "l" if side > 0 else "r")
def gd(k, x, y):                                         # tolerance symbols, drawn because the font lacks them
    if k == "straight": line(x-2, y, x+2, y, .35)
    elif k == "perp": line(x-2, y-1.7, x+2, y-1.7, .35); line(x, y-1.7, x, y+1.8, .35)
    else: circ(x, y, 1.25, .3); line(x-2.5, y-1.6, x-.7, y+1.8, .3); line(x+.7, y-1.8, x+2.5, y+1.6, .3)
def fcf(x, y, sym, tol, datum=None):                     # feature control frame
    cells = [(sym, 7), (tol, 15)] + ([(datum, 7)] if datum else [])
    for t, w in cells: c.setLineWidth(.2*mm); c.setStrokeColor(K0); c.rect(x*mm, y*mm, w*mm, 6*mm); gd(t, x+w/2, y+3) if t in ("cyl", "perp", "straight") else text(x+w/2, y+1.7, t, 3.2, "c"); x += w
def datum(x, y, t, d=1):
    q = c.beginPath(); q.moveTo((x-1.5)*mm, y*mm); q.lineTo((x+1.5)*mm, y*mm); q.lineTo(x*mm, (y-d*2.6)*mm); q.close(); c.setFillColor(K0); c.drawPath(q, fill=1, stroke=0)
    line(x, y-d*2.6, x, y-d*7, .18); yy = y-7-6 if d > 0 else y+7; c.setLineWidth(.2*mm); c.rect((x-3)*mm, yy*mm, 6*mm, 6*mm); text(x, yy+1.7, t, 3.2, "c", "B")
def ra(x, y, t): line(x, y, x-1.6, y+2.8, .22); line(x, y, x+3.4, y+6, .22); line(x+3.4, y+6, x+17, y+6, .22); line(x-1.6, y+2.8, x+1.6, y+2.8, .22); text(x+4.4, y+2.4, t, 2.7)
def notes(x, y, title, items, w=150, s=3.0):
    text(x, y, title, 3.6, f="B"); y -= 2.5
    for i, t in enumerate(items):
        P = Paragraph(f"{i+1}.&nbsp; {t}", ParagraphStyle("n", fontName="T", fontSize=s*mm, leading=s*1.38*mm, leftIndent=5.5*mm, firstLineIndent=-5.5*mm)); _, h = P.wrap(w*mm, 900*mm); P.drawOn(c, x*mm, y*mm-h); y -= h/mm+1.1
    return y
def grid(x, y, rows, ws, s=2.9):
    st = lambda i: ParagraphStyle("g", fontName="B" if i == 0 else "T", fontSize=s*mm, leading=s*1.3*mm, textColor=white if i == 0 else black)
    t = Table([[Paragraph(str(v), st(i)) for v in r] for i, r in enumerate(rows)], colWidths=[w*mm for w in ws])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), NAVY), ("GRID", (0, 0), (-1, -1), .4, G), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5)]))
    _, h = t.wrap(0, 0); t.drawOn(c, x*mm, y*mm-h); return y-h/mm
NAVY = HexColor("#06202b")
def new(title, no, qty, scale, mat):
    if sheet[0]: c.showPage()
    sheet[0] += 1; c.setLineWidth(.7*mm); c.setStrokeColor(K0); c.rect(8*mm, 8*mm, (W-16)*mm, (H-16)*mm)
    x, y, w = W-8-172, 8, 172; c.setLineWidth(.5*mm); c.rect(x*mm, y*mm, w*mm, 40*mm)
    for yy in (10, 20, 30): line(x, y+yy, x+w, y+yy, .25)
    line(x+86, y, x+86, y+30, .25); line(x+130, y, x+130, y+20, .25)
    cell = lambda a, b_, h, v, s=3.2, f="T": (text(x+a+1.5, y+b_+6.8, h, 1.9, col=G), text(x+a+1.5, y+b_+2, v, s, f=f))
    cell(0, 30, "TITLE", title, 4.4, "B"); text(x+w-2, y+32.2, "SeaSurge", 4.2, "r", "B")
    cell(0, 20, "MATERIAL", mat, 2.8); cell(86, 20, "FINISH", "See notes. Passivate ASTM A967", 2.8)
    cell(0, 10, "TOLERANCE UNLESS NOTED", "\u00b10.10 mm, angles \u00b11\u00b0", 2.9); cell(86, 10, "DRAWING NO.", no, 3.2, "B"); cell(130, 10, "REV / DATE", "A / 2026-12-23", 2.9)
    cell(0, 0, "UNITS / VIEWS", "mm [inch for reference], as labelled", 2.9); cell(86, 0, "SCALE ON 11 x 17", scale, 2.9); cell(130, 0, "QTY / SHEET", f"{qty}  /  {sheet[0]} of {TOTAL}", 2.9)
    text(11, 10.5, "Do not scale. Confidential: for quotation and manufacture of these parts only.", 2.3, col=G)
def iso(w, x, y, size, d=(1, -1.2, .8)):
    svg = cq.exporters.getSVG(w.val(), {"projectionDir": d, "showAxes": False, "showHidden": False, "width": 400, "height": 400}); P = []
    for m_ in re.finditer(r'<path d="([^"]+)"', svg):
        n = [float(v) for v in re.findall(r"-?\d+\.?\d*(?:e-?\d+)?", m_.group(1))]; P.append(list(zip(n[::2], n[1::2])))
    X = [a for q in P for a, _ in q]; Y = [a for q in P for _, a in q]; k = size/max(max(X)-min(X), max(Y)-min(Y)); mx, my = (max(X)+min(X))/2, (max(Y)+min(Y))/2
    for q in P:                                          # SVG y points down, the page's y points up
        poly([(x+(a-mx)*k, y-(b_-my)*k) for a, b_ in q], .22, close=False)
def profile(pts, x, y, s, hatch=False):                  # half profile (r, z) mirrored about the axis
    for g in (1, -1): poly([(x+g*r*s, y+z*s) for r, z in pts], .5, hatch=True)
def outline(pts, x, y, s, fill=None): poly([(x+r*s, y+z*s) for r, z in pts]+[(x-r*s, y+z*s) for r, z in reversed(pts)], .5, fill)
def art_at(g, x, y, s, fill=None, w=.35): [poly([(x+a*s, y+b_*s) for a, b_ in ring(q)], w, fill) for q in polys(g)]
AQ = HexColor("#a9dfd3")
die_pts = [(b+.4, 0), (D-1, 0), (D, 1), (D, DIE_H-1), (D-1, DIE_H), (b+.5, DIE_H), (b, DIE_H-1.5), (b, .4)]
base_pts = [(D-.5, 0), (D, .5), (D, BASE_H), (R+.25, BASE_H), (R+.07, BASE_H+.07), (R, BASE_H+.25), (R, BASE_H+PLUG_LEN+CH_H)]
HR = HEAD_D/2; punch_pts = [(HR-.5, 0), (HR, .5), (HR, HEAD_H), (R+1, HEAD_H), (R+.3, HEAD_H+.3), (R, HEAD_H+1), (R, HEAD_H+P_LEN+CH_H)]
MAT_B = "316 / 316L bar, strain hardened, yield 345 MPa min"; MAT_P = "316 / 316L bar, strain hardened, yield 550 MPa min"

# ---------- 1 assembly ----------
new("10 mm tablet die set: assembly and parts list", "SS-TOOL-011-00", "1 set", "1.5:1", "Stainless steel 316 / 316L")
s = 1.5
def stack(x, y, face, punch_tab, base=True):
    if base: outline(base_pts, x, y, s, HexColor("#e3e8ea")); zd = BASE_H
    else: profile([(RING_ID/2, 0), (D, 0), (D, RING_H), (RING_ID/2, RING_H)], x, y, s); zd = RING_H
    profile(die_pts, x, y+zd*s, s); z = zd+face
    poly([(x-R*s, y+(z-4)*s), (x+R*s, y+(z-4)*s), (x+R*s, y+z*s), (x-R*s, y+z*s)], .3, AQ)
    poly([(x-r*s, y+(z+55-q)*s) for r, q in punch_pts]+[(x+r*s, y+(z+55-q)*s) for r, q in reversed(punch_pts)], .5, white)
    line(x, y-5, x, y+(z+55)*s+6, .15, G, CL)
    return z
x0, y0 = 62, 68; z = stack(x0, y0, 14, 1); text(x0, 57, "PRESSING", 3.8, "c", "B"); text(x0, 52, "Half dose, 4 mm tablet shown", 2.7, "c", col=G)
for tag, tx, ty in (("C / D", HR*s, (z+50)), ("A", D*s, 30), ("B", D*s, 5)): leader(x0+tx, y0+ty*s, x0+tx+9, y0+ty*s+5, tag)
leader(x0+3, y0+(z-2)*s, x0-D*s-6, y0+(z+14)*s, "Tablet", -1)
x1 = 158; z = stack(x1, y0, 4, 1, False); text(x1, 57, "EJECTING", 3.8, "c", "B"); text(x1, 52, "Die moved onto ring. Push the tablet down and out", 2.7, "c", col=G)
leader(x1+D*s, y0+12*s, x1+D*s+9, y0+12*s+5, "E"); leader(x1+D*s, y0+45*s, x1+D*s+9, y0+45*s+5, "A")
y = grid(218, 268, [["Item", "Part", "Drawing", "Qty", "Bar stock", "Mass"], ["A", "Die", "-01", "1", "\u00d8 38.1 (1-1/2 in)", f"{mass['A']:.0f} g"], ["B", "Base with lower plug", "-02", "1", "\u00d8 38.1 (1-1/2 in)", f"{mass['B']:.0f} g"], ["C", "Upper punch, plain", "-03", "1", "\u00d8 19.05 (3/4 in)", f"{mass['C']:.0f} g"], ["D", "Upper punch, logo", "-04, -05", "1", "\u00d8 19.05 (3/4 in)", f"{mass['D']:.0f} g"], ["E", "Ejection ring", "-06", "1", "\u00d8 38.1 (1-1/2 in)", f"{mass['E']:.0f} g"]], [14, 54, 26, 13, 46, 20])
notes(218, y-9, "GENERAL NOTES", [
 "Use: hand pressing a dry salt and mineral powder into 10 mm tablets, with no lubricant. All parts touch food.",
 f"<font name='B'>MAXIMUM LOAD 8.9 kN (1 US ton), arbor press only.</font> Not for a hydraulic press. Average face pressure is {p:.0f} MPa.",
 "Material: 316 or 316L with mill certificate, <font name='B'>strain-hardened (cold-worked) bar</font>, for example ASTM A276 condition B, or A193 B8M class 2. Yield 550 MPa min for C and D, 345 MPa min for A and B. Item E may be annealed. Do not use annealed bar for A to D.",
 "316 galls easily on 316. Finish the bore and shanks by lapping along the axis, and never force a dry fit. If a punch binds, stop and polish.",
 "Remove all burrs. Break unmarked edges 0.1 to 0.2 mm, <font name='B'>except the punch and plug tips (see detail)</font>.",
 "Passivate to ASTM A967 after polishing. No plating, no marking on faces that touch powder. Mark part letters on outside diameters or punch heads only.",
 "Degrease fully and bag parts separately."], 176, 2.75)

# ---------- 2 die ----------
new("Item A: Die", "SS-TOOL-011-01", 1, "2:1", MAT_B); s = 2; x, y = 105, 105
profile(die_pts, x, y, s); [line(x-r*s, y+z*s, x+r*s, y+z*s, .3) for r, z in ((b+.4, 0), (b, .4), (b, DIE_H-1.5), (b+.5, DIE_H))]; line(x, y-6, x, y+DIE_H*s+6, .15, G, CL)
text(x, y-42, "SECTION X-X", 3.8, "c", "B")
dimh(x-D*s, x+D*s, y-24, y+2, y+2, ["\u00d8 38.1 \u00b10.1", inch(38.1)+" stock surface acceptable"])
dimh(x-b*s, x+b*s, y+36, None, None, ["\u00d8 10 H7"]); back(x, y+31, "+0.015 / 0", 2.6); text(x, y+31, "+0.015 / 0", 2.6, "c"); back(x, y+27, "[.3937/.3943]", 2.1); text(x, y+27, "[.3937/.3943]", 2.1, "c", col=G)
dimv(y, y+DIE_H*s, x-D*s-14, x-D*s, x-D*s+2, ["35 \u00b10.1", inch(35)])
dimh(x-(b+.5)*s, x+(b+.5)*s, y+DIE_H*s+13, y+DIE_H*s, y+DIE_H*s, ["\u00d8 11 lead-in"], out=True)
leader(x+b*s+.4, y+(DIE_H-1)*s, x+D*s+12, y+DIE_H*s+4, ["Lead-in 0.5 x 1.5 deep", "Blend and polish into bore"])
leader(x+(D-.5)*s, y+.5*s, x+D*s+12, y+8, ["1 x 45\u00b0, both ends"]); leader(x+(b+.2)*s, y+.2*s, x+14, y-9, ["0.4 x 45\u00b0", "polished"])
line(x+D*s, y+17*s, x+D*s, y+17*s, .1); leader(x+b*s, y+22*s, x+D*s+12, y+22*s, ["Bore: Ra 0.2 \u00b5m max", "Lapped along the axis"]); fcf(x+D*s+18, y+31, "cyl", "0.008"); fcf(x+D*s+18, y+24, "perp", "\u2300 0.02", "A")
datum(x-28, y, "A")
x2 = 285; circ(x2, 200, D*2); circ(x2, 200, (D-1)*2, .25); circ(x2, 200, b*2); circ(x2, 200, (b+.5)*2, .25); line(x2-46, 200, x2+46, 200, .15, G, CL); line(x2, 154, x2, 246, .15, G, CL); text(x2, 248, "TOP VIEW", 3.8, "c", "B"); text(x2-47, 202, "X", 4, "r", "B"); text(x2+47, 202, "X", 4, "l", "B")
iso(parts["A-die"], 375, 205, 50); text(375, 172, "Reference view", 2.6, "c", col=G)
notes(208, 137, "NOTES", ["Drill, ream, then lap the bore. It must be straight or open very slightly toward the bottom (0.005 max). <font name='B'>It must never narrow toward the bottom</font>, because tablets leave that way.", "The top is the end with the long lead-in. Mark TOP on the outside diameter.", "Top and bottom faces parallel within 0.02.", "Punches C and D and plug B must slide through by hand, clean and dry."], 200)

# ---------- 3 base ----------
def tipcall(x, y): circ(x, y, 5, .2, ([4, 2], 0))
new("Item B: Base with lower plug", "SS-TOOL-011-02", 1, "2:1", MAT_B); x, y = 105, 125
outline(base_pts, x, y, s); line(x-D*s, y+.5*s, x+D*s, y+.5*s, .25); line(x-R*s, y+BASE_H*s+.5, x+R*s, y+BASE_H*s+.5, .2); line(x, y-6, x, y+52, .15, G, CL)
text(x, y-34, "FRONT VIEW", 3.8, "c", "B")
dimh(x-D*s, x+D*s, y-14, y, y, ["\u00d8 38.1 \u00b10.1", inch(38.1)]); dimh(x-R*s, x+R*s, y+56, y+41, y+41, ["\u00d8 9.950 \u00b10.005", inch(9.95, 4)], out=True)
dimv(y, y+20, x-D*s-14, x-D*s, x-D*s, ["10 \u00b10.1", inch(10)]); dimv(y+20, y+40, x-R*s-22, x-R*s-30, x-R*s, ["10 \u00b10.05", inch(10)])
text(x-R*s-31, y+45, "to flat face", 2.4, "c", col=G); tipcall(x+R*s, y+40.5); leader(x+R*s+4.6, y+42.5, x+38, y+45, ["DETAIL T, sheet 6"])
leader(x+R*s+.2, y+20.2, x+D*s+10, y+30, ["Root fillet R0.25 max", "Must clear 0.4 x 45\u00b0 on die"]); leader(x+D*s, y+15, x+D*s+10, y+18, ["Seat face: flat, Ra 0.8 \u00b5m"]); leader(x+(D-.25)*s, y+.5, x+D*s+10, y+6, ["0.5 x 45\u00b0"])
fcf(x+D*s+15, y-8, "perp", "\u2300 0.02", "B"); text(x+D*s+46, y-6.3, "plug axis to seat face", 2.6); datum(x-20, y+20, "B", -1)
x2 = 285; circ(x2, 215, D*1.6); circ(x2, 215, R*1.6); circ(x2, 215, FLAT*1.6, .25); line(x2-37, 215, x2+37, 215, .15, G, CL); line(x2, 178, x2, 252, .15, G, CL); text(x2, 255, "TOP VIEW (1.6:1)", 3.8, "c", "B")
iso(parts["B-base-plug"], 375, 213, 50); text(375, 180, "Reference view", 2.6, "c", col=G)
notes(222, 118, "NOTES", ["Machine from one piece.", "Working face: mirror polish, Ra 0.05 \u00b5m target, 0.1 max, with no visible tool marks.", "Plug shank: Ra 0.2 \u00b5m max, polished along the axis.", "Bottom face parallel to seat face within 0.02."], 200)

# ---------- 4, 5 punches ----------
def punch_sheet(letter_, name, no, logo):
    new(name, no, 1, "2:1", MAT_P); x, y = 110, 95; s = 2; top = y+55*s
    outline(punch_pts, x, y, s); line(x-HR*s, y+1, x+HR*s, y+1, .25); line(x-R*s, y+22, x+R*s, y+22, .2); line(x, y-6, x, top+12, .15, G, CL)
    if logo: line(x-3*s, top+.6, x+3*s, top+.6, .35)
    text(x, y-34, "FRONT VIEW", 3.8, "c", "B")
    dimh(x-HR*s, x+HR*s, y-14, y, y, ["\u00d8 19.05 \u00b10.1", inch(19.05)]); dimh(x-R*s, x+R*s, top+22, top+1, top+1, ["\u00d8 9.950 \u00b10.005", inch(9.95, 4)], out=True)
    dimv(y, y+20, x-HR*s-14, x-HR*s, x-HR*s, ["10 \u00b10.1", inch(10)]); dimv(y+20, top, x-HR*s-14, None, x-R*s, ["45 \u00b10.05", inch(45)]); dimv(y, top, x-HR*s-32, x-HR*s-16, x-HR*s-16, ["55 \u00b10.05 to flat face", inch(55)])
    tipcall(x+R*s, top+.5); leader(x+R*s+4.6, top+2.5, x+34, top+6, ["DETAIL T, sheet 6"])
    leader(x+R*s+.6, y+20.6, x+38, y+32, ["R1.0 fillet, polished"]); leader(x+(HR-.25)*s, y+.5, x+38, y+8, ["0.5 x 45\u00b0"]); leader(x+R*s, y+70, x+38, y+76, ["Shank: Ra 0.2 \u00b5m max", "Polished along the axis"])
    fcf(x+44, y+60, "straight", "0.01"); fcf(x+44, y+52, "perp", "0.02", "C"); text(x+76, y+53.7, "flat face to shank axis C", 2.6); text(x+68, y+61.7, "shank axis", 2.6); c.setLineWidth(.2*mm); c.rect((x+R*s+38)*mm, (top+20)*mm, 6*mm, 6*mm); text(x+R*s+41, top+21.7, "C", 3.2, "c", "B"); text(x+R*s+46, top+21.7, "datum: shank axis", 2.5, col=G)
    x2 = 285; circ(x2, 215, HR*3); circ(x2, 215, R*3); circ(x2, 215, FLAT*3, .25); line(x2-33, 215, x2+33, 215, .15, G, CL); line(x2, 182, x2, 248, .15, G, CL); text(x2, 254, "VIEW ON WORKING FACE (3:1)", 3.8, "c", "B")
    if logo: art_at(base_p, x2, 215, 3, AQ); text(x2, 178, "Logo is mirrored on the punch. See sheet 6", 2.6, "c", col=G)
    iso(parts[letter_], 380, 215, 58, (1, -1.2, .9)); text(380, 181, "Reference view", 2.6, "c", col=G)
    n = ["Turn from one piece, shank and head in one set-up where possible. Total runout of shank to head 0.05.", "Working face: mirror polish, Ra 0.05 \u00b5m target, 0.1 max, with no visible tool marks.", "Shown working face up. In use, the face points down and the press ram bears on the head.", "Head face flat and square to the shank within 0.03."]
    if logo: n += ["Raised logo is 0.30 high, level with the rim. Machine from the STEP file or the mirrored DXF. <font name='B'>Do not mirror it again.</font>", "Match overall length to item C within 0.05."]
    notes(222, 160, "NOTES", n, 190)
punch_sheet("C-plain-punch", "Item C: Upper punch, plain", "SS-TOOL-011-03", False)
punch_sheet("D-logo-punch", "Item D: Upper punch, logo", "SS-TOOL-011-04", True)

# ---------- 6 details ----------
new("Item D logo and tip detail (items B, C, D)", "SS-TOOL-011-05", "-", "As noted", MAT_P)
s = 9
for x, g, t, t2 in ((66, base_p, "PUNCH VIEW: CUT THIS (9:1)", "Looking at the punch face. Shaded = raised."), (172, tab, "TABLET VIEW: CHECK ONLY (9:1)", "How the pressed tablet reads. Shaded = recessed.")):
    circ(x, 200, R*s); circ(x, 200, FLAT*s, .25); circ(x, 200, (R-LAND)*s, .18); art_at(g, x, 200, s, AQ); line(x-50, 200, x+50, 200, .13, G, CL); line(x, 152, x, 250, .13, G, CL); text(x, 256, t, 3.8, "c", "B"); text(x, 251, t2, 2.6, "c", col=G)
art_at(top_p, 66, 200, s, None, .18); B_ = base_p.bounds
dimh(66+B_[0]*s, 66+B_[2]*s, 145, 200+B_[1]*s, 200+B_[1]*s, [f"{B_[2]-B_[0]:.2f}", inch(B_[2]-B_[0])]); dimv(200+B_[1]*s, 200+B_[3]*s, 14.5, 66+B_[0]*s, 66+B_[0]*s, [f"{B_[3]-B_[1]:.2f}"])
T_ = tab.bounds; text(172, 145, f"Logo sits inside a \u00d8 {LOGO_CIRCLE} circle centred on the face", 2.8, "c")
# logo wall section 20:1
k = 20; x, y = 26, 88; i = INSET*k; h = DEPTH*k; g = GROOVE*k
poly([(x, y-14), (x, y+h), (x+26, y+h), (x+26+i, y), (x+26+i+g, y), (x+26+2*i+g, y+h), (x+52+2*i+g, y+h), (x+52+2*i+g, y-14)], .5, hatch=True); xr = x+52+2*i+g
dimh(x+26+i, x+26+i+g, y-20, y, y, [f"{GROOVE:.2f} \u00b10.05", inch(GROOVE)], out=True); dimv(y, y+h, xr+8, x+26+2*i+g, xr, ["0.30 \u00b10.03", inch(.3)], out=True)
text(x+13, y+h+3, "Raised logo", 2.7, "c"); leader(x+26+i*.4, y+h*.6, x+34, y+h+11, ["35\u00b0 \u00b13\u00b0 from vertical"]); text(x+36, y-35, "SECTION THROUGH WAVE GROOVE (20:1)", 3.4, "c", "B"); text(x+36, y-40, "Top edges R0.08. Roots R0.10. No undercuts", 2.6, "c", col=G)
# rim detail 30:1
k = 30; x, y = 212, 90; o = lambda a, b_: (x+(a-R)*k, y+b_*k)
pts = [o(R-1.75, -.55), o(R-1.75, 0), o(FLAT, 0), o(R-LAND, CH_H), o(R, CH_H), o(R, -.55)]; poly(pts, .5, hatch=True)
dimh(o(FLAT, 0)[0], o(R-LAND, 0)[0], y+CH_H*k+10, y, y+CH_H*k, ["0.50 \u00b10.03", inch(.5)], tx=o(FLAT, 0)[0]-11); dimh(o(R-LAND, 0)[0], x, y+CH_H*k+10, None, y+CH_H*k, ["0.20 \u00b10.03", inch(.2)], out=True)
dimv(y, y+CH_H*k, x+30, o(FLAT, 0)[0], x, ["0.30 \u00b10.03", inch(.3)], out=True); text(o(R-1.7, 0)[0], y+2, "Flat face", 2.7); line(x, y-18, x, y-24, .18); text(x, y-28, "Outside of shank", 2.6, "c", col=G)
text(x-16, y-37, "DETAIL T: CHAMFER RIM, ITEMS B, C, D (30:1)", 3.4, "c", "B"); text(x-16, y-42, "Outer corner sharp, burr-free, 0.02 max break. Root R0.10", 2.6, "c", col=G)
notes(272, 256, "NOTES", ["The rim forms a 0.50 x 0.30 chamfer around the tablet. It is thin and soft in 316, so protect it: never set a punch down on its face.", f"Smallest logo corners at the face: outside R{R_OUT:.2f}, inside R{R_IN:.2f}. Groove is about {GROOVE+2*INSET:.2f} wide at the top of the relief.", "Logo profile within \u00b10.05, centred within 0.10. Rotation is not critical.", "Suggested method: CNC mill with a tapered or ball cutter up to \u00d8 0.6, or engrave / EDM, then polish by hand with diamond paste.", "CAD: <font name='B'>SS316-D-logo-punch.step</font> (nominal size, edge radii not modelled).", "Outline: <font name='B'>SS316-logo-PUNCH-mirrored.dxf</font>, 1:1 mm, already mirrored. Layers RELIEF_BASE and RELIEF_TOP.", "Check: press the finished punch into clay or wax. The mark must match the TABLET VIEW."], 138)

# ---------- 7 ring ----------
new("Item E: Ejection ring", "SS-TOOL-011-06", 1, "2:1", "316 / 316L, annealed acceptable"); s = 2; x, y = 105, 120
profile([(8, 0), (D-.5, 0), (D, .5), (D, 24.5), (D-.5, 25), (8, 25)], x, y, s); [line(x-16, y+q, x+16, y+q, .3) for q in (0, 50)]; line(x, y-6, x, y+56, .15, G, CL); text(x, y-34, "SECTION X-X", 3.8, "c", "B")
dimh(x-D*s, x+D*s, y-14, y, y, ["\u00d8 38.1 \u00b10.1", inch(38.1)]); dimh(x-16, x+16, y+26, None, None, ["\u00d8 16 \u00b10.2", inch(16)]); dimv(y, y+50, x-D*s-14, x-D*s, x-D*s, ["25 \u00b10.1", inch(25)]); leader(x+(D-.25)*s, y+49.5, x+D*s+10, y+56, ["0.5 x 45\u00b0, both ends"])
x2 = 285; circ(x2, 205, D*2); circ(x2, 205, 16); line(x2-46, 205, x2+46, 205, .15, G, CL); line(x2, 159, x2, 251, .15, G, CL); text(x2, 254, "TOP VIEW", 3.8, "c", "B"); text(x2-47, 207, "X", 4, "r", "B"); text(x2+47, 207, "X", 4, "l", "B")
iso(parts["E-ejection-ring"], 375, 208, 50); text(375, 176, "Reference view", 2.6, "c", col=G)
notes(208, 135, "NOTES", ["Faces parallel within 0.05.", "All surfaces Ra 1.6 \u00b5m max. Deburr the bore so tablets are not scratched."], 200)

# ---------- 8 inspection ----------
new("Quote details and inspection record", "SS-TOOL-011-07", "-", "None", "Stainless steel 316 / 316L")
rows = [["Item", "Feature", "Required (mm)", "Inch reference", "Measured"], ["A", "Bore diameter, top / middle / bottom", "10.000 to 10.015", ".3937 to .3943", ""], ["A", "Bore cylindricity", "0.008 max", ".0003", ""], ["A", "Bore square to bottom face", "0.02 max", ".0008", ""], ["B", "Plug diameter", "9.945 to 9.955", ".3915 to .3919", ""], ["C", "Shank diameter", "9.945 to 9.955", ".3915 to .3919", ""], ["D", "Shank diameter", "9.945 to 9.955", ".3915 to .3919", ""], ["C, D", "Length to flat face, matched within 0.05", "54.95 to 55.05", "2.163 to 2.167", ""], ["C, D", "Shank straightness", "0.01 max", ".0004", ""], ["B, C, D", "Rim height / chamfer width / land", "0.30 / 0.50 / 0.20, each \u00b10.03", ".012 / .020 / .008", ""], ["D", "Logo height", "0.27 to 0.33", ".011 to .013", ""], ["D", "Clay or wax impression matches tablet view", "Yes", "", ""], ["A to D", "Punches and plug slide through bore by hand, dry", "Yes", "", ""], ["All", "Passivated, degreased, burr-free", "Yes", "", ""], ["All", "Mill certificate supplied, yield as noted", "Yes", "", ""]]
grid(16, 268, rows, [20, 88, 52, 40, 44], 2.8)
text(16, 126, "Resulting clearance between punch and bore: 0.045 to 0.070 mm on diameter.", 2.8)
y = notes(272, 262, "PLEASE QUOTE", ["Items A to E, one of each, priced separately.", "Option 1: a second item C and item D made at the same time.", "Option 2: low-temperature surface hardening for stainless on A to D (for example Kolsterising or S3P type) to reduce galling and wear. State the finished sizes after treatment.", "Option 3: items A to D in hardened 440C instead, for comparison.", "Lead time, shipping, tax, and any changes you suggest to make the parts easier to machine."], 138)
for i, t in enumerate(("Contact", "Phone / email", "Quote needed by", "Parts needed by", "Press ram size and shape", "Press clear height (100 mm min)", "Press travel (21 mm min)")): text(272, y-8-i*8.5, t, 3); line(332, y-9-i*8.5, 412, y-9-i*8.5, .2)
text(16, 112, "Inspected by", 3); line(42, 111, 110, 111, .2); text(118, 112, "Date", 3); line(130, 111, 175, 111, .2)
assert sheet[0] == TOTAL; c.save(); print("sheets", sheet[0])
