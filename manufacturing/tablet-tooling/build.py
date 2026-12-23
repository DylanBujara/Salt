"""SeaSurge 10mm tablet tooling: logo artwork (DXF, SVG), 3D parts (STEP) and the RFQ (PDF).
Usage: python3 build.py     needs: pip install cadquery ezdxf shapely reportlab
All sizes in mm. "Tablet view" = how the logo reads on the tab. "Punch view" = mirrored, looking at the punch face."""
import math, os
import cadquery as cq, ezdxf
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
import shapely
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor, white, black

OUT = os.path.dirname(os.path.abspath(__file__)); at = lambda f: os.path.join(OUT, f)
DIA, LOGO_CIRCLE, DEPTH, DRAFT = 10.0, 6.8, 0.30, 35
INSET = DEPTH * math.tan(math.radians(DRAFT))
GROOVE, R_OUT, R_IN = 0.80, 0.40, 0.20
# parts
P_DIA, P_LEN, HEAD_D, HEAD_H = 9.965, 45, 20, 10
DIE_OD, DIE_H, DIE_ID = 38, 35, 10.0075
PLUG_LEN, BASE_H = 10, 10
RING_ID, RING_H = 16, 25
CH_W, CH_H, LAND = 0.50, 0.30, 0.10       # tablet edge chamfer (wide x high) and flat land on the punch rim

# ---------- artwork ----------
def bez(p, n=80):
    a, b, c, d = p
    return [tuple((1-t)**3*a[i] + 3*(1-t)**2*t*b[i] + 3*(1-t)*t*t*c[i] + t**3*d[i] for i in (0, 1)) for t in (k/n for k in range(n+1))]
crest = bez([(15,47),(25,19),(60,7),(97,4)]) + bez([(97,4),(77,17),(67,30),(63,47)])[1:] + bez([(63,47),(51,36),(32,36),(15,47)])[1:-1]
body = unary_union([Point(46,58).buffer(34, 128), Polygon(crest)])
wave = bez([(-4,75),(18,55),(38,46),(51,52)]) + bez([(51,52),(61,57),(62,66),(55,70)])[1:]

def art():
    c = shapely.minimum_bounding_circle(body); s = LOGO_CIRCLE / (2*shapely.minimum_bounding_radius(body))
    for _ in range(6):                       # rounding trims the tip, so rescale until it fits the circle
        f = lambda g: affinity.scale(affinity.translate(g, -c.centroid.x, -c.centroid.y), s, -s, origin=(0, 0))
        g = f(body).difference(f(LineString(wave)).buffer(GROOVE/2, 64))
        g = g.buffer(-R_OUT, 64).buffer(R_OUT, 64)          # round outside corners and the tip
        g = g.buffer(R_IN, 64).buffer(-R_IN, 64)            # round inside corners
        c2 = shapely.minimum_bounding_circle(g).centroid; r = shapely.minimum_bounding_radius(g)
        g = affinity.translate(g, -c2.x, -c2.y); s *= LOGO_CIRCLE / (2*r)
    return g
tab = art()
polys = lambda g: list(g.geoms) if hasattr(g, "geoms") else [g]
top_t = tab.buffer(-INSET, 64)
mir = lambda g: affinity.scale(g, -1, 1, origin=(0, 0))
base_p, top_p = mir(tab), mir(top_t)
assert all(not p.interiors for p in polys(tab)), "closed islands"
assert len(polys(top_t)) == len(polys(tab)), "part of the logo vanishes at the top of the relief"
# narrowest gap between raised areas, and whether every raised area survives a 0.35mm wide probe
b, h = tab.bounds, 0
print("pads", len(polys(tab)), "size %.2f x %.2f" % (b[2]-b[0], b[3]-b[1]), "circle %.2f" % (2*shapely.minimum_bounding_radius(tab)), "area %.1f" % tab.area)
print("lost if gaps under 0.70 were filled: %.4f mm2" % (tab.buffer(.35, 64).buffer(-.35, 64).area - tab.area))
print("top width check, area lost at 0.35 wide: %.4f mm2" % (top_t.area - top_t.buffer(-.175, 64).buffer(.175, 64).area))

def ring(p, tol=0.002): return list(p.simplify(tol).exterior.coords)[:-1]
def dxf(name, layers, notes):
    d = ezdxf.new("R2010", units=ezdxf.units.MM); d.header["$MEASUREMENT"] = 1; m = d.modelspace()
    for layer, color, geom in layers:
        d.layers.add(layer, color=color)
        for p in polys(geom): m.add_lwpolyline(ring(p), close=True, dxfattribs={"layer": layer})
    d.layers.add("FACE_DIA_10", color=8); m.add_circle((0, 0), DIA/2, dxfattribs={"layer": "FACE_DIA_10"})
    d.layers.add("CHAMFER_START", color=3); m.add_circle((0, 0), P_DIA/2-LAND-CH_W, dxfattribs={"layer": "CHAMFER_START"})
    d.layers.add("NOTES", color=8)
    for i, n in enumerate(notes): m.add_text(n, height=.4, dxfattribs={"layer": "NOTES"}).set_placement((-5, -6 - i*.7))
    d.saveas(at(name))
dxf("seasurge-10mm-logo-PUNCH-mirrored.dxf", [("RELIEF_BASE", 1, base_p), ("RELIEF_TOP", 5, top_p)],
    ["PUNCH VIEW: MIRRORED, LOOKING AT THE PUNCH FACE. DO NOT MIRROR AGAIN.", "UNITS MM. RELIEF IS RAISED 0.30. RED = BASE OUTLINE, BLUE = TOP OUTLINE (35 DEG WALLS)."])
dxf("seasurge-10mm-logo-TABLET-view.dxf", [("LOGO_RECESS", 1, tab)], ["TABLET VIEW: AS READ ON THE TAB. REFERENCE ONLY, NOT FOR CUTTING THE PUNCH."])
def path(g): return " ".join("M" + " L".join("%.3f %.3f" % (x, -y) for x, y in ring(p)) + " Z" for p in polys(g))
for name, g, note in [("seasurge-10mm-logo-PUNCH-mirrored.svg", base_p, "Punch view, mirrored"), ("seasurge-10mm-logo-TABLET-view.svg", tab, "Tablet view")]:
    open(at(name), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="11mm" height="11mm" viewBox="-5.5 -5.5 11 11"><title>{note}, 1:1 mm</title><circle r="5" fill="none" stroke="#888" stroke-width=".05"/><path d="{path(g)}" fill="#06202b"/></svg>\n')

# ---------- 3D parts ----------
def wire(p, step=0.12):
    e = p.exterior; n = int(e.length/step)
    return [e.interpolate(i/n, normalized=True).coords[0] for i in range(n)]
def rim(z):                                  # raised rim on a punch face that forms the tablet chamfer
    a = P_DIA/2; return cq.Workplane("XZ").polyline([(a, z-.5), (a, z+CH_H), (a-LAND, z+CH_H), (a-LAND-CH_W, z), (a-LAND-CH_W, z-.5)]).close().revolve(360, (0, 0, 0), (0, 1, 0))
def punch(logo):
    w = cq.Workplane("XY").circle(HEAD_D/2).extrude(HEAD_H).faces("<Z").chamfer(.5).faces(">Z").workplane().circle(P_DIA/2).extrude(P_LEN).union(rim(HEAD_H + P_LEN))
    if logo:
        for p in polys(base_p):
            lo, z = wire(p), HEAD_H + P_LEN; n = len(lo); hi = []
            for i in range(n):                 # same points moved inward along the normal, so the walls loft cleanly
                (x0, y0), (x1, y1) = lo[i-1], lo[(i+1) % n]; q = math.hypot(x1-x0, y1-y0); nx, ny = -(y1-y0)/q, (x1-x0)/q
                sg = 1 if p.exterior.is_ccw else -1; hi.append((lo[i][0] + sg*nx*INSET, lo[i][1] + sg*ny*INSET))
            loop = lambda pts, z: cq.Wire.assembleEdges([cq.Edge.makeSpline([cq.Vector(x, y, z) for x, y in pts], periodic=True)])
            lower = cq.Workplane(obj=cq.Solid.makeLoft([loop(lo, z), loop(hi, z + DEPTH)], True))
            w = w.union(lower)
    return w
parts = {
    "A-die": cq.Workplane("XY").circle(DIE_OD/2).extrude(DIE_H).faces("<Z or >Z").chamfer(1).cut(cq.Workplane("XY").circle(DIE_ID/2).extrude(DIE_H))
        .cut(cq.Workplane("XZ").polyline([(0, DIE_H), (DIE_ID/2 + .5, DIE_H), (DIE_ID/2, DIE_H - 1.5), (0, DIE_H - 1.5)]).close().revolve(360, (0, 0, 0), (0, 1, 0))),
    "B-base-plug": cq.Workplane("XY").circle(DIE_OD/2).extrude(BASE_H).faces("<Z").chamfer(.5).faces(">Z").workplane().circle(P_DIA/2).extrude(PLUG_LEN).union(rim(BASE_H + PLUG_LEN)),
    "C-plain-punch": punch(False), "D-logo-punch": punch(True),
    "E-ejection-ring": cq.Workplane("XY").circle(DIE_OD/2).circle(RING_ID/2).extrude(RING_H),
}
for n, w in parts.items():
    s = w.val(); solids = w.solids().size(); bb = s.BoundingBox()
    print(n, "valid", s.isValid(), "solids", solids, "height %.2f" % bb.zlen, "vol %.1f" % s.Volume())
    assert s.isValid() and solids == 1
    cq.exporters.export(w, at(f"seasurge-10mm-{n}.step"))
from OCP.BRepGProp import BRepGProp; from OCP.GProp import GProp_GProps
def vol(w): g = GProp_GProps(); BRepGProp.VolumeProperties_s(w.val().wrapped, g, 1e-6); return g.Mass()   # .Volume() is too coarse for splines
back = cq.importers.importStep(at("seasurge-10mm-D-logo-punch.step"))
extra, want = vol(back) - vol(parts["C-plain-punch"]), DEPTH/3*(tab.area + top_t.area + math.sqrt(tab.area*top_t.area))
print("relief volume in STEP %.3f, expected %.3f" % (extra, want)); assert abs(extra/want - 1) < .02
pts = back.val().tessellate(.002, .1)[0]
for z, g in ((HEAD_H+P_LEN+DEPTH, top_p),):
    q = [(v.x, v.y) for v in pts if abs(v.z - z) < 1e-4 and math.hypot(v.x, v.y) < 4]; b = g.bounds
    print("top outline in STEP", [round(v, 2) for v in (min(a for a, _ in q), min(b_ for _, b_ in q), max(a for a, _ in q), max(b_ for _, b_ in q))], "drawing", [round(v, 2) for v in b])

# ---------- RFQ ----------
NAVY, GREY, AQ = HexColor("#06202b"), HexColor("#5b6b72"), HexColor("#0a8f78")
c = canvas.Canvas(at("seasurge-10mm-tooling-RFQ.pdf"), pagesize=letter); W, H = letter; L = 18*mm
c.setTitle("SeaSurge RFQ: 10 mm tablet compression tooling")
S = lambda size=9, col=black, bold=False: ParagraphStyle("s", fontName="Helvetica-Bold" if bold else "Helvetica", fontSize=size, leading=size*1.32, textColor=col)
pno = [0]
def page(t):
    if pno[0]: c.showPage()
    pno[0] += 1
    c.setFillColor(NAVY); c.rect(0, H-20*mm, W, 20*mm, fill=1, stroke=0)
    c.setFillColor(white); c.setFont("Helvetica-Bold", 14); c.drawString(L, H-13*mm, t)
    c.setFont("Helvetica", 9); c.drawRightString(W-L, H-13*mm, "SeaSurge  |  SS-TOOL-010 rev A")
    c.setFillColor(GREY); c.setFont("Helvetica", 8); c.drawString(L, 10*mm, "All dimensions in mm unless stated. Do not scale from this PDF. Confidential: for quotation only."); c.drawRightString(W-L, 10*mm, f"Page {pno[0]} of 4")
def para(x, y, w, txt, st=None):
    p = Paragraph(txt, st or S()); _, h = p.wrap(w, 900); p.drawOn(c, x, y-h); return y-h
def head(y, t): c.setFillColor(AQ); c.setFont("Helvetica-Bold", 11); c.drawString(L, y-10, t); return y-16
def table(y, rows, widths):
    t = Table([[Paragraph(str(v), S(8.5, white if i == 0 else black, i == 0)) for v in r] for i, r in enumerate(rows)], colWidths=[w*mm for w in widths])
    t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), NAVY), ("GRID", (0,0), (-1,-1), .4, HexColor("#b9c4c8")), ("VALIGN", (0,0), (-1,-1), "MIDDLE"), ("TOPPADDING", (0,0), (-1,-1), 3), ("BOTTOMPADDING", (0,0), (-1,-1), 4)]))
    _, h = t.wrap(0, 0); assert y-h > 15*mm, ("table runs off page", pno); t.drawOn(c, L, y-h); return y-h-8

page("Request for quotation: 10 mm tablet tooling"); y = H-26*mm
y = para(L, y, W-2*L, "<b>Company:</b> SeaSurge &nbsp;&nbsp; <b>Contact:</b> ______________________ &nbsp;&nbsp; <b>Email / phone:</b> ______________________________<br/><b>Date:</b> ______________ &nbsp;&nbsp; <b>Quote needed by:</b> ______________ &nbsp;&nbsp; <b>Parts needed by:</b> ______________", S(9.5))-8
y = head(y, "What we need")
y = para(L, y, W-2*L, "One prototype punch and die set to press a round, flat-faced 10 mm electrolyte tablet with <b>chamfered top and bottom edges</b> by hand in a 1-ton arbor press. The powder is sea salt, potassium citrate and magnesium citrate, with <b>no binder and no lubricant</b>. Polish, draft and corrosion resistance therefore matter more than usual. One top punch carries a raised, mirrored logo.")-8
y = head(y, "Parts to quote (please price each line separately)")
y = table(y, [["Item", "Part", "Qty", "STEP file"], ["A", "Die, 10 mm bore", "1", "seasurge-10mm-A-die.step"], ["B", "Base with lower plug, plain face with chamfer rim", "1", "seasurge-10mm-B-base-plug.step"], ["C", "Upper punch, plain face with chamfer rim", "1", "seasurge-10mm-C-plain-punch.step"], ["D", "Upper punch, raised logo and chamfer rim", "1", "seasurge-10mm-D-logo-punch.step"], ["E", "Ejection ring", "1", "seasurge-10mm-E-ejection-ring.step"], ["Option 1", "Second logo punch (same as D), made at the same time", "1", "As item D"], ["Option 2", "Items B and C with flat faces and no rim, as a fallback if powder sticks at the rim", "1 set", "As B and C, rim omitted"]], [20, 82, 16, 62])
y = head(y, "Load")
y = table(y, [["Condition", "Force", "Pressure on 10 mm face"], ["Normal use (1 US ton, full press rating)", "8.9 kN", "113 MPa"], ["Minimum safe working load required for A to D", "20 kN", "255 MPa"]], [90, 40, 50])
y = head(y, "Please include in your quote")
for t in ["Price per item, set-up or tooling charges, tax, shipping and lead time.", "The steel and hardness you propose, and the <b>maximum safe working load in writing</b>, including for the logo punch and the thin chamfer rim.", "How you will make the relief (for example hard milling, EDM or engraving) and any changes you recommend to it.", "A dimensional report for bore, punch diameters and relief depth, plus the steel certificate."]:
    y = para(L+4*mm, y, W-2*L-4*mm, "&bull; "+t)-2
y -= 6; y = head(y, "Please confirm before cutting")
y = para(L, y, W-2*L, "The arbor press details below are filled in by SeaSurge. Tell us if any part will not fit.<br/>Ram size / shape: ______________ &nbsp; Clear height under ram: ______________ mm &nbsp; Ram travel: ______________ mm<br/>Stacked height: B, A and the punch need at least 100 mm of clear height under the ram to start the punch in the die, then about 21 mm of travel.", S(9))

page("Materials, finish and tolerances"); y = H-26*mm
y = table(y, [["Feature", "Requirement"],
 ["Steel, items A to D", "Hardened stainless tool steel suitable for food contact. 440C at 58-60 HRC, or equivalent. A more corrosion-resistant grade (for example 1.2083 / S136 at 52-54 HRC) is acceptable if it meets the 20 kN load. Plain D2 is not preferred, because the powder is mostly salt."],
 ["Steel, item E", "304 or 316 stainless, not hardened"],
 ["Die bore (A)", "10.000 +0.015 / 0 (H7). Straight, no taper that narrows toward either end. Lapped along the axis, Ra 0.1 \u00b5m or better."],
 ["Punch and plug diameter (B, C, D)", "9.965 +0.005 / -0.005. Clearance in the bore is 0.030 to 0.055 on diameter."],
 ["Faces that touch powder", "Mirror polish, Ra 0.05 \u00b5m or better. No tool marks, pits or burrs."],
 ["Chamfer rim (B, C, D)", "Raised rim forming a tablet chamfer 0.50 wide x 0.30 high (\u00b1 0.03). Flat land at the outer edge 0.10 \u00b1 0.03. Radius about 0.10 where the slope meets the face. See page 3."],
 ["Punch outer edge", "Sharp but burr-free, 0.02 maximum break"],
 ["Face squareness to shank", "0.02"], ["Punch shank straightness", "0.01 over the full working length"],
 ["Relief height (D)", "0.30 \u00b1 0.03"], ["Relief position", "Centred on the face within 0.10. Rotation is not critical."],
 ["Relief wall angle", "35\u00b0 \u00b1 3\u00b0 from vertical, sloping so the base is wider than the top. No undercuts."],
 ["Relief edges", "Radius about 0.08 at the top edge and about 0.10 where the wall meets the face"],
 ["General tolerance", "\u00b1 0.10. Lengths of C and D matched within 0.05. Punch and plug lengths are measured to the flat face, not the rim or logo."]], [52, 128])
y = head(y, "Food contact and delivery")
for t in ["No plating or coating unless you can supply food-contact documentation for it. No leaded or resulfurised steel.", "Passivate after machining if suited to the grade and heat treatment.", "Remove all oil, polishing compound and magnetism. Bag each part separately with rust protection that washes off.", "Engrave part letters on the head or outside only, never on a face that touches powder."]:
    y = para(L+4*mm, y, W-2*L-4*mm, "&bull; "+t)-2
y -= 6; y = head(y, "Acceptance check")
y = para(L, y, W-2*L, "B, C and D slide through the clean, dry bore by hand with no tight spots. The logo punch, pressed into soft clay or wax, leaves an impression that matches the <b>tablet view</b> on page 3, not its mirror image.")

page("Logo detail, item D"); sc = 8*mm
def draw(g, cx, cy, s, fill, line=None):
    for p in polys(g):
        q = c.beginPath(); r = ring(p); q.moveTo(cx+r[0][0]*s, cy+r[0][1]*s); [q.lineTo(cx+x*s, cy+yy*s) for x, yy in r[1:]]; q.close()
        if fill: c.setFillColor(fill)
        c.setStrokeColor(line or black); c.setLineWidth(.7); c.drawPath(q, fill=1 if fill else 0, stroke=1 if line else 0)
def dim(x1, y1, x2, y2, t, dx=0, dy=3):
    c.setStrokeColor(GREY); c.setFillColor(black); c.setLineWidth(.5); c.line(x1, y1, x2, y2); a = math.atan2(y2-y1, x2-x1)
    for (x, yy, k) in ((x1, y1, 0), (x2, y2, math.pi)):
        for e in (.35, -.35): c.line(x, yy, x+5*math.cos(a+k+e), yy+5*math.sin(a+k+e))
    c.setFont("Helvetica", 8.5); c.drawCentredString((x1+x2)/2+dx, (y1+y2)/2+dy, t)
cy = H-82*mm; cx1, cx2 = L+42*mm, W-L-42*mm
for cx, g, t, s2 in [(cx1, base_p, "PUNCH VIEW (mirrored): cut this", "Looking straight at the punch face. Shaded = raised."), (cx2, tab, "TABLET VIEW: for checking only", "How the pressed tab reads. Shaded = recessed.")]:
    c.setStrokeColor(black); c.setLineWidth(.8); c.setFillColor(HexColor("#f4f1ea")); c.circle(cx, cy, 5*sc, fill=1, stroke=1)
    c.setLineWidth(.6); c.circle(cx, cy, (P_DIA/2-LAND-CH_W)*sc, fill=0, stroke=1); c.setLineWidth(.4); c.circle(cx, cy, (P_DIA/2-LAND)*sc, fill=0, stroke=1)
    draw(g, cx, cy, sc, HexColor("#8fd9c9"), NAVY)
    c.setFillColor(black); c.setFont("Helvetica-Bold", 10); c.drawCentredString(cx, cy+5*sc+12, t)
draw(top_p, cx1, cy, sc, None, AQ)
bb = base_p.bounds
for cx, t in ((cx1, "Looking straight at the punch face. Shaded = raised."), (cx2, "How the pressed tab reads. Shaded = recessed.")):
    c.setFillColor(GREY); c.setFont("Helvetica", 8.5); c.drawCentredString(cx, cy-5*sc-36, t)
dim(cx1-5*sc, cy-5*sc-8, cx1+5*sc, cy-5*sc-8, "\u00d8 9.965 punch face", dy=-10)
dim(cx2-5*sc, cy-5*sc-8, cx2+5*sc, cy-5*sc-8, "\u00d8 10 tablet", dy=-10)
y = cy-5*sc-48
y = table(y, [["Logo feature", "Size"], ["Overall size at the base", f"{bb[2]-bb[0]:.2f} wide x {bb[3]-bb[1]:.2f} high, inside a \u00d8 {LOGO_CIRCLE:.1f} circle centred on the face"], ["Wave groove between raised areas", f"{GROOVE:.2f} wide at the face, about {GROOVE+2*INSET:.2f} at the top of the relief"], ["Smallest outside corner / inside corner at the base", f"R {R_OUT:.2f} / R {R_IN:.2f}"], ["Outline files", "seasurge-10mm-logo-PUNCH-mirrored.dxf: RELIEF_BASE and RELIEF_TOP layers, 1:1 in mm, <b>already mirrored</b>"], ["3D file", "seasurge-10mm-D-logo-punch.step (edge radii are not modelled; follow page 2)"]], [66, 114])
# section
c.setFillColor(AQ); c.setFont("Helvetica-Bold", 11); c.drawString(L, y-10, "Relief section and chamfer rim section (not to scale)"); y0 = y-62; x0 = L+31; k = 17*mm/.80; dz = 34
i = 17*mm*INSET/.8
q = c.beginPath(); pts = [(x0-30, y0-22), (x0-30, y0+dz), (x0+50, y0+dz), (x0+50+i, y0), (x0+50+i+17*mm, y0), (x0+50+2*i+17*mm, y0+dz), (x0+100+2*i+17*mm, y0+dz), (x0+100+2*i+17*mm, y0-22)]
q.moveTo(*pts[0]); [q.lineTo(*p) for p in pts[1:]]; q.close(); c.setFillColor(HexColor("#d5dde0")); c.setStrokeColor(black); c.setLineWidth(1); c.drawPath(q, fill=1, stroke=1)
dim(x0+50+i, y0+7, x0+50+i+17*mm, y0+7, f"{GROOVE:.2f}")
xr = x0+100+2*i+17*mm; c.setStrokeColor(GREY); c.setLineWidth(.4); c.line(x0+50+i+17*mm, y0, xr+22, y0); c.line(xr, y0+dz, xr+22, y0+dz); dim(xr+16, y0, xr+16, y0+dz, "0.30", dx=16, dy=-3)
c.setFillColor(black); c.setFont("Helvetica", 8.5); c.drawString(x0-26, y0+14, "Raised logo"); c.drawString(xr-50, y0+14, "Raised logo"); c.drawCentredString(x0+50+i+8.5*mm, y0-14, "Punch face"); c.drawString(x0-30, y0-34, "Walls 35\u00b0 from vertical")

xe = W-L-34; u = 85                                  # chamfer rim, 85 pt per mm, right-hand edge of the punch
q = c.beginPath(); pp = [(xe-150, y0-22), (xe-150, y0), (xe-.6*u, y0), (xe-.1*u, y0+.3*u), (xe, y0+.3*u), (xe, y0-22)]
q.moveTo(*pp[0]); [q.lineTo(*p) for p in pp[1:]]; q.close(); c.setFillColor(HexColor("#d5dde0")); c.setStrokeColor(black); c.setLineWidth(1); c.drawPath(q, fill=1, stroke=1)
c.setStrokeColor(GREY); c.setLineWidth(.4)
for xx in (xe-.6*u, xe-.1*u, xe): c.line(xx, y0+.3*u+3, xx, y0+.3*u+13)
dim(xe-.6*u, y0+.3*u+8, xe-.1*u, y0+.3*u+8, "0.50"); c.setFont("Helvetica", 8.5); c.drawString(xe+3, y0+.3*u+5, "0.10")
c.line(xe, y0, xe+20, y0); c.line(xe, y0+.3*u, xe+20, y0+.3*u); dim(xe+14, y0, xe+14, y0+.3*u, "0.30", dx=13, dy=-3)
c.drawString(xe-146, y0-14, "Punch face (B, C, D)"); c.drawRightString(xe, y0-34, "Outer edge of punch at right")

page("Part drawings, sections on centreline"); s = 1.7*mm
def sect(polyg, cx, y0, holes=()):
    for sg in (1, -1):
        q = c.beginPath(); q.moveTo(cx+sg*polyg[0][0]*s, y0+polyg[0][1]*s); [q.lineTo(cx+sg*a*s, y0+b_*s) for a, b_ in polyg[1:]]; q.close()
        c.setFillColor(HexColor("#d5dde0")); c.setStrokeColor(black if holes else HexColor("#d5dde0")); c.setLineWidth(.9); c.drawPath(q, fill=1, stroke=1)
    if not holes:
        q = c.beginPath(); q.moveTo(cx, y0+polyg[0][1]*s); [q.lineTo(cx+a*s, y0+b_*s) for a, b_ in polyg[1:-1]]; q.lineTo(cx, y0+polyg[-1][1]*s); [q.lineTo(cx-a*s, y0+b_*s) for a, b_ in reversed(polyg[1:-1])]; q.close(); c.setStrokeColor(black); c.drawPath(q, fill=0, stroke=1)
    c.setDash(6, 2); c.setStrokeColor(GREY); c.setLineWidth(.4); ys = [p[1] for p in polyg]; c.line(cx, y0+min(ys)*s-6, cx, y0+max(ys)*s+6); c.setDash()
def lab(cx, yy, t): c.setFillColor(AQ); c.setFont("Helvetica-Bold", 10.5); c.drawCentredString(cx, yy, t)
r = lambda v: v/2
X1, X2 = L+46*mm, W-L-44*mm
yA = H-112*mm
lab(X1, yA+35*s+20, "A  Die")
sect([(r(10), 0), (18, 0), (19, 1), (19, 34), (18, 35), (5.5, 35), (5, 33.5)], X1, yA, holes=1)
dim(X1-19*s, yA-12, X1+19*s, yA-12, "\u00d8 38", dy=-10); dim(X1-5*s, yA+15*s, X1+5*s, yA+15*s, "\u00d8 10 H7"); dim(X1-19*s-12, yA, X1-19*s-12, yA+35*s, "35", dx=-9)
c.setFont("Helvetica", 8); c.setFillColor(black); c.drawCentredString(X1, yA-34, "Lead-in at top: 0.5 x 1.5, blended and polished. Outer edges 1 x 45\u00b0.")
yC = H-125*mm
lab(X2, yC+55*s+14, "C and D  Upper punch, face down in use")
sect([(0, 0), (9.5, 0), (10, .5), (10, 10), (4.98, 10), (4.98, 55), (0, 55)], X2, yC)
c.setFillColor(HexColor("#8fd9c9")); c.setStrokeColor(NAVY); c.rect(X2-3.1*s, yC+55*s, 6.2*s, 1.6, fill=1, stroke=0)
dim(X2-10*s, yC-10, X2+10*s, yC-10, "\u00d8 20", dy=-10); dim(X2+10*s+10, yC, X2+10*s+10, yC+10*s, "10", dx=10, dy=-3); dim(X2+10*s+10, yC+10*s, X2+10*s+10, yC+55*s, "45", dx=10)
dim(X2-5*s, yC+34*s, X2+5*s, yC+34*s, "\u00d8 9.965")
c.setFont("Helvetica", 8); c.setFillColor(black); c.drawString(X2-10*s-38*mm+22, yC+52*s, "Logo relief 0.30"); c.drawString(X2-10*s-38*mm+22, yC+52*s-10, "on D only. Chamfer"); c.drawString(X2-10*s-38*mm+22, yC+52*s-20, "rim: see page 3")
yB = H-190*mm
lab(X1, yB+20*s+12, "B  Base with lower plug")
sect([(0, 0), (18.5, 0), (19, .5), (19, 10), (4.98, 10), (4.98, 20), (0, 20)], X1, yB)
dim(X1-19*s, yB-10, X1+19*s, yB-10, "\u00d8 38", dy=-10); dim(X1-19*s-12, yB, X1-19*s-12, yB+10*s, "10", dx=-10, dy=-3); dim(X1+5*s+12, yB+10*s, X1+5*s+12, yB+20*s, "10", dx=10, dy=-3); dim(X1-5*s, yB+14*s, X1+5*s, yB+14*s, "\u00d8 9.965")
lab(X2, yB+25*s+12, "E  Ejection ring")
sect([(8, 0), (19, 0), (19, 25), (8, 25)], X2, yB, holes=1)
dim(X2-19*s, yB-10, X2+19*s, yB-10, "\u00d8 38", dy=-10); dim(X2-8*s, yB+12*s, X2+8*s, yB+12*s, "\u00d8 16"); dim(X2+19*s+10, yB, X2+19*s+10, yB+25*s, "25", dx=10, dy=-3)
y = yB-32; y = head(y, "How it is used")
para(L, y, W-2*L, "Set the die (A) on the base (B), pour in 0.54 g of powder and press with C or D. Lift the die off the base, stand it on the ring (E), then push the same punch through so the tablet drops into the ring. The die leaves up to 23 mm of depth for loose powder, so it also accepts a 1.08 g dose.", S(9))
c.save(); print("done")
