"""Primitives de dessin (reportlab) avec enregistrement des zones (champs, cachets, signatures, logos)."""
import math, random
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color, HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = "/usr/share/fonts/truetype/liberation/"
GF = "/usr/share/fonts/truetype/google-fonts/"
FONTS = {
    "Serif": LIB + "LiberationSerif-Regular.ttf", "SerifB": LIB + "LiberationSerif-Bold.ttf",
    "SerifI": LIB + "LiberationSerif-Italic.ttf", "SerifBI": LIB + "LiberationSerif-BoldItalic.ttf",
    "Sans": LIB + "LiberationSans-Regular.ttf", "SansB": LIB + "LiberationSans-Bold.ttf",
    "Narrow": LIB + "LiberationSansNarrow-Regular.ttf", "NarrowB": LIB + "LiberationSansNarrow-Bold.ttf",
    "Deco": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "DejaSans": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "Cardo": GF + "ofl/cardo/Cardo-Regular.ttf", "CardoB": GF + "ofl/cardo/Cardo-Bold.ttf",
    "CardoI": GF + "ofl/cardo/Cardo-Italic.ttf",
    "Crimson": GF + "ofl/crimsontext/CrimsonText-Regular.ttf", "CrimsonB": GF + "ofl/crimsontext/CrimsonText-Bold.ttf",
    "CrimsonI": GF + "ofl/crimsontext/CrimsonText-Italic.ttf", "CrimsonBI": GF + "ofl/crimsontext/CrimsonText-BoldItalic.ttf",
    "Poppins": GF + "Poppins-Regular.ttf", "PoppinsB": GF + "Poppins-Bold.ttf",
    "PoppinsL": GF + "Poppins-Light.ttf", "PoppinsM": GF + "Poppins-Medium.ttf",
    "Anton": GF + "ofl/anton/Anton-Regular.ttf", "Archivo": GF + "ofl/archivoblack/ArchivoBlack-Regular.ttf",
    "Chorus": os.path.join(HERE, "fonts", "Chorus.ttf"),
    "Mono": LIB + "LiberationMono-Bold.ttf",
}
for k, p in FONTS.items():
    pdfmetrics.registerFont(TTFont(k, p))


def rgba(hexc, a=1.0):
    c = HexColor(hexc)
    return Color(c.red, c.green, c.blue, alpha=a)


def hexrgb(col):
    return (int(col.red * 255), int(col.green * 255), int(col.blue * 255))


class Doc:
    def __init__(self, path, W, H, title):
        self.W, self.H = W, H
        self.c = canvas.Canvas(path, pagesize=(W, H))
        self.c.setTitle(title)
        self.regions = []  # dicts avec bbox en points (x0, y0, x1, y1), origine en bas à gauche

    def t(self, x, y, text, font="Serif", size=10, color="#1A1A1A", align="l", key=None, alpha=1.0):
        c = self.c
        c.setFillColor(rgba(color, alpha)); c.setFont(font, size)
        w = pdfmetrics.stringWidth(text, font, size)
        x0 = x if align == "l" else (x - w / 2 if align == "c" else x - w)
        c.drawString(x0, y, text)
        if key:
            self.regions.append(dict(kind="text", key=key, bbox=(x0, y - size * 0.25, x0 + w, y + size * 0.82),
                                     text=text, font=font, size=size, color=color, align=align, anchor=(x, y)))
        return w

    def save(self):
        self.c.showPage(); self.c.save()


def wrap(text, font, size, width):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if pdfmetrics.stringWidth(t, font, size) <= width: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines


def guilloche_band(c, x0, y0, x1, y1, col, amp=4, waves=3, period=18, lw=0.35):
    c.setStrokeColor(col); c.setLineWidth(lw)
    per = 2 * (x1 - x0) + 2 * (y1 - y0)
    for k in range(waves):
        ph = k * 2 * math.pi / waves
        p = c.beginPath(); n = int(per / 1.4)
        for i in range(n + 1):
            s = per * i / n
            if s < x1 - x0: x, y, nx, ny = x0 + s, y0, 0, 1
            elif s < (x1 - x0) + (y1 - y0): x, y, nx, ny = x1, y0 + s - (x1 - x0), -1, 0
            elif s < 2 * (x1 - x0) + (y1 - y0): x, y, nx, ny = x1 - (s - (x1 - x0) - (y1 - y0)), y1, 0, -1
            else: x, y, nx, ny = x0, y1 - (s - 2 * (x1 - x0) - (y1 - y0)), 1, 0
            d = amp * math.sin(2 * math.pi * s / period + ph)
            (p.moveTo if i == 0 else p.lineTo)(x + nx * d, y + ny * d)
        c.drawPath(p, stroke=1, fill=0)


def rosette(c, cx, cy, R, col, turns=37, lw=0.25, rf=0.37, df=0.62, N=1800):
    r, d = R * rf, R * df
    c.setStrokeColor(col); c.setLineWidth(lw)
    p = c.beginPath()
    for i in range(N + 1):
        t = turns * 2 * math.pi * i / N
        x = (R - r) * math.cos(t) + d * math.cos((R - r) / r * t)
        y = (R - r) * math.sin(t) - d * math.sin((R - r) / r * t)
        (p.moveTo if i == 0 else p.lineTo)(cx + x, cy + y)
    c.drawPath(p, stroke=1, fill=0)


def microtext_fill(c, x0, y0, x1, y1, txt, col, size=3.2, step=6):
    c.saveState()
    p = c.beginPath(); p.rect(x0, y0, x1 - x0, y1 - y0); c.clipPath(p, stroke=0, fill=0)
    c.setFillColor(col); c.setFont("Sans", size)
    line = (txt + "  ") * 40
    y, k = y0 - 10, 0
    while y < y1 + 10:
        c.drawString(x0 - 40 - (k % 4) * 9, y, line); y += step; k += 1
    c.restoreState()


def circ_text(c, cx, cy, r, text, font, size, start=90, top=True):
    c.setFont(font, size)
    widths = [pdfmetrics.stringWidth(ch, font, size) for ch in text]
    total = sum(widths) + 0.6 * (len(text) - 1)
    a = math.radians(start) + (total / r / 2 if top else -total / r / 2)
    for ch, w in zip(text, widths):
        da = (w / 2) / r
        a_ch = a - da if top else a + da
        c.saveState(); c.translate(cx + r * math.cos(a_ch), cy + r * math.sin(a_ch))
        c.rotate(math.degrees(a_ch) - 90 if top else math.degrees(a_ch) + 90)
        c.drawCentredString(0, 0, ch); c.restoreState()
        a = a - (w + 0.6) / r if top else a + (w + 0.6) / r


def star(c, cx, cy, R, r, n=5, rot=90):
    p = c.beginPath()
    for i in range(2 * n):
        rad = R if i % 2 == 0 else r
        a = math.radians(rot + i * 180 / n)
        (p.moveTo if i == 0 else p.lineTo)(cx + rad * math.cos(a), cy + rad * math.sin(a))
    p.close(); return p


def emblem(doc, cx, cy, R, top, bottom, main, accent, kind="livre", fill="#FFFFFF"):
    """Logo fictif circulaire : anneau de texte + motif central."""
    c = doc.c
    c.saveState()
    c.setFillColor(rgba(fill)); c.setStrokeColor(main); c.setLineWidth(max(1, R * 0.035))
    c.circle(cx, cy, R, stroke=1, fill=1)
    c.setLineWidth(0.6); c.circle(cx, cy, R * 0.93, stroke=1, fill=0); c.circle(cx, cy, R * 0.62, stroke=1, fill=0)
    c.setFillColor(main)
    fs = R * 0.13
    while pdfmetrics.stringWidth(top, "SansB", fs) > R * 0.74 * math.pi * 0.95: fs -= 0.2
    circ_text(c, cx, cy, R * 0.72, top, "SansB", fs, 90, True)
    fs2 = R * 0.11
    while pdfmetrics.stringWidth(bottom, "SansB", fs2) > R * 0.8 * math.pi * 0.7: fs2 -= 0.2
    circ_text(c, cx, cy, R * 0.80, bottom, "SansB", fs2, 270, False)
    s = R * 0.5
    if kind == "livre":
        p = c.beginPath()
        p.moveTo(cx - s * .8, cy + s * .75); p.lineTo(cx + s * .8, cy + s * .75); p.lineTo(cx + s * .8, cy - s * .1)
        p.curveTo(cx + s * .8, cy - s * .6, cx + s * .3, cy - s * .85, cx, cy - s)
        p.curveTo(cx - s * .3, cy - s * .85, cx - s * .8, cy - s * .6, cx - s * .8, cy - s * .1); p.close()
        c.setFillColor(accent); c.setStrokeColor(main); c.setLineWidth(1); c.drawPath(p, stroke=1, fill=1)
        c.setFillColor(main); c.rect(cx - s * .8, cy + s * .42, s * 1.6, s * .33, stroke=0, fill=1)
        c.setFillColor(rgba("#F2C230"))
        for k in (-1, 0, 1): c.drawPath(star(c, cx + k * s * .45, cy + s * .585, s * .12, s * .05), stroke=0, fill=1)
        c.setFillColor(rgba("#FFFFFF")); c.setLineWidth(.7)
        for sg in (-1, 1):
            q = c.beginPath(); q.moveTo(cx, cy - s * .55)
            q.curveTo(cx + sg * s * .25, cy - s * .45, cx + sg * s * .5, cy - s * .5, cx + sg * s * .62, cy - s * .45)
            q.lineTo(cx + sg * s * .62, cy - s * .05)
            q.curveTo(cx + sg * s * .5, cy - s * .1, cx + sg * s * .25, cy - s * .05, cx, cy - s * .15); q.close()
            c.drawPath(q, stroke=1, fill=1)
        c.setFillColor(rgba("#E2571C")); c.circle(cx, cy + s * .22, s * .1, stroke=0, fill=1)
    elif kind == "graph":
        b = R * .1
        for i, h in enumerate([.35, .55, .45, .75, .95]):
            c.setFillColor(accent if i % 2 else main)
            c.rect(cx - R * .42 + i * b * 1.7, cy - R * .38, b * 1.2, R * h * .75, stroke=0, fill=1)
        c.setStrokeColor(rgba("#C8102E")); c.setLineWidth(1.2)
        p = c.beginPath(); p.moveTo(cx - R * .45, cy - R * .2)
        p.curveTo(cx - R * .1, cy - R * .1, cx + R * .1, cy + R * .25, cx + R * .45, cy + R * .38)
        c.drawPath(p, stroke=1, fill=0)
    elif kind == "globe":
        c.setStrokeColor(main); c.setLineWidth(1)
        c.circle(cx, cy, s * .9, stroke=1, fill=0)
        for k in (-.5, 0, .5): c.ellipse(cx - s * .9 * abs(1 - abs(k)) * (1 if k else .45), cy - s * .9, cx + s * .9 * abs(1 - abs(k)) * (1 if k else .45), cy + s * .9, stroke=1, fill=0)
        for k in (-.45, 0, .45): c.line(cx - s * .9 * math.cos(math.asin(k)), cy + k * s * .9 * 1.0, cx + s * .9 * math.cos(math.asin(k)), cy + k * s * .9)
        c.setFillColor(accent); c.drawPath(star(c, cx, cy + s * 1.05, s * .18, s * .07), stroke=0, fill=1)
    elif kind == "balance":
        c.setStrokeColor(main); c.setLineWidth(1.4)
        c.line(cx, cy - s * .7, cx, cy + s * .6); c.line(cx - s * .7, cy + s * .45, cx + s * .7, cy + s * .45)
        c.line(cx - s * .35, cy - s * .7, cx + s * .35, cy - s * .7)
        c.setFillColor(accent)
        for sg in (-1, 1):
            c.line(cx + sg * s * .7, cy + s * .45, cx + sg * s * .9, cy - s * .05)
            c.line(cx + sg * s * .7, cy + s * .45, cx + sg * s * .5, cy - s * .05)
            c.wedge(cx + sg * s * .7 - s * .25, cy - s * .3, cx + sg * s * .7 + s * .25, cy + s * .2, 180, 180, stroke=0, fill=1)
    elif kind == "engrenage":
        c.setFillColor(main)
        p = c.beginPath(); n = 12
        for i in range(n * 2):
            a = math.pi * i / n; rr = s * (.85 if i % 2 == 0 else .68)
            (p.moveTo if i == 0 else p.lineTo)(cx + rr * math.cos(a), cy + rr * math.sin(a))
        p.close(); c.drawPath(p, stroke=0, fill=1)
        c.setFillColor(rgba(fill)); c.circle(cx, cy, s * .4, stroke=0, fill=1)
        c.setFillColor(accent); c.circle(cx, cy, s * .22, stroke=0, fill=1)
    elif kind == "epi":
        c.setFillColor(accent)
        for sg in (-1, 1):
            for i in range(6):
                c.saveState(); c.translate(cx + sg * s * .18, cy - s * .55 + i * s * .2); c.rotate(sg * -35)
                c.ellipse(-s * .07, -s * .16, s * .07, s * .16, stroke=0, fill=1); c.restoreState()
        c.setStrokeColor(main); c.setLineWidth(1.4); c.line(cx, cy - s * .8, cx, cy + s * .7)
        c.setFillColor(main); c.drawPath(star(c, cx, cy + s * .85, s * .15, s * .06), stroke=0, fill=1)
    c.restoreState()
    doc.regions.append(dict(kind="logo", key="logo", bbox=(cx - R, cy - R, cx + R, cy + R)))


def stamp(doc, cx, cy, R, outer, center, col, angle=-12, seed=1, key="cachet", shape="round"):
    rnd = random.Random(seed); c = doc.c
    c.saveState(); c.translate(cx, cy); c.rotate(angle)
    c.setStrokeColor(col); c.setFillColor(col)
    if shape == "round":
        c.setLineWidth(1.8); c.circle(0, 0, R, stroke=1, fill=0)
        c.setLineWidth(.7); c.circle(0, 0, R - 3.5, stroke=1, fill=0); c.circle(0, 0, R * .55, stroke=1, fill=0)
        circ_text(c, 0, 0, R * .71, outer[0], "SansB", R * .135, 90, True)
        circ_text(c, 0, 0, R * .80, outer[1], "SansB", R * .135, 270, False)
        for sx in (-1, 1): c.drawPath(star(c, sx * R * .77, 0, R * .06, R * .025), stroke=0, fill=1)
        sizes, ys_ = [R * .12, R * .17, R * .12], [R * .2, -R * .06, -R * .3]; wmax = R * .95
    else:  # rectangulaire
        c.setLineWidth(1.6); c.rect(-R * 1.5, -R * .6, R * 3, R * 1.2, stroke=1, fill=0)
        c.setLineWidth(.6); c.rect(-R * 1.42, -R * .52, R * 2.84, R * 1.04, stroke=1, fill=0)
        sizes, ys_ = [R * .2, R * .26, R * .2], [R * .22, -R * .1, -R * .38]; wmax = R * 2.7
    for ln, fs, yy in zip(center, sizes, ys_):
        while pdfmetrics.stringWidth(ln, "SansB", fs) > wmax: fs -= .3
        c.setFont("SansB", fs); c.drawCentredString(0, yy, ln)
    c.setFillColor(rgba("#FFFFFF", .55))
    for _ in range(26):
        a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(0, R)
        c.circle(rr * math.cos(a), rr * math.sin(a), rnd.uniform(.6, 2.4), stroke=0, fill=1)
    c.restoreState()
    e = R * (1.6 if shape != "round" else 1.05)
    doc.regions.append(dict(kind="stamp", key=key, bbox=(cx - e, cy - e, cx + e, cy + e)))


def signature(doc, x, y, w, h, col, seed=3, lw=1.0, key="signature"):
    rnd = random.Random(seed); c = doc.c
    c.saveState(); c.setStrokeColor(col); c.setLineCap(1); c.setLineJoin(1)
    p = c.beginPath(); p.moveTo(x, y + h * .1)
    p.curveTo(x - w * .05, y + h * 1.3, x + w * .22, y + h * 1.25, x + w * .12, y + h * .2)
    p.curveTo(x + w * .06, y - h * .3, x - w * .04, y + h * .2, x + w * .16, y + h * .45)
    n = rnd.randint(4, 7); t_tot = n * 2 * math.pi; N = 220; xs = x + w * .16; span = w * .7
    ph = rnd.uniform(0, 6)
    for k in range(1, N + 1):
        t = t_tot * k / N
        r = h * (.26 + .2 * math.sin(t / 3.1 + ph)) * rnd.uniform(.9, 1.1)
        p.lineTo(xs + span * k / N - r * .55 * math.sin(t), y + h * .35 + r * math.cos(t) - r + h * .15 * math.sin(t / 5.0 + ph))
    c.setLineWidth(lw); c.drawPath(p, stroke=1, fill=0)
    q = c.beginPath(); q.moveTo(x + w * .05, y - h * .15)
    q.curveTo(x + w * .45, y - h * .45, x + w * .75, y + h * .05, x + w, y - h * .05)
    c.setLineWidth(lw * .8); c.drawPath(q, stroke=1, fill=0)
    c.restoreState()
    doc.regions.append(dict(kind="signature", key=key, bbox=(x - w * .08, y - h * .55, x + w * 1.05, y + h * 1.35)))


def qr_block(doc, x, y, size, data):
    w = qr.QrCodeWidget(data); b = w.getBounds()
    d = Drawing(size, size, transform=[size / (b[2] - b[0]), 0, 0, size / (b[3] - b[1]), 0, 0])
    d.add(w); renderPDF.draw(d, doc.c, x, y)
    doc.regions.append(dict(kind="qr", key="qr", bbox=(x, y, x + size, y + size)))


def gold_seal(c, cx, cy, R, label="SCEAU OFFICIEL", sub="2025"):
    c.setFillColor(rgba("#C9A13B")); c.drawPath(star(c, cx, cy, R, R * .83, 24), stroke=0, fill=1)
    c.setFillColor(rgba("#E3C46A")); c.circle(cx, cy, R * .73, stroke=0, fill=1)
    c.setStrokeColor(rgba("#8A6D1F")); c.setLineWidth(.6); c.circle(cx, cy, R * .66, stroke=1, fill=0)
    c.setFillColor(rgba("#6B5214"))
    circ_text(c, cx, cy, R * .5, label, "SansB", R * .15, 90, True)
    circ_text(c, cx, cy, R * .52, sub, "SansB", R * .15, 270, False)
    c.drawPath(star(c, cx, cy, R * .2, R * .09, 5), stroke=0, fill=1)


def dotted(c, x, y, x_end, col="#555555"):
    c.setFillColor(rgba(col)); c.setFont("Serif", 8)
    while x < x_end: c.drawString(x, y, "."); x += 2.6


def frame_simple(c, W, H, col, m=14, double=True):
    c.setStrokeColor(col); c.setLineWidth(2); c.rect(m, m, W - 2 * m, H - 2 * m)
    if double: c.setLineWidth(.6); c.rect(m + 5, m + 5, W - 2 * m - 10, H - 2 * m - 10)


def silhouette(c, x, y, w, h):
    """Cadre photo d'identité avec silhouette neutre (aucun visage réel)."""
    c.setFillColor(rgba("#D9DEE6")); c.setStrokeColor(rgba("#555555")); c.setLineWidth(.6)
    c.rect(x, y, w, h, stroke=1, fill=1)
    c.saveState(); pth = c.beginPath(); pth.rect(x, y, w, h); c.clipPath(pth, stroke=0, fill=0)
    c.setFillColor(rgba("#8C96A6"))
    c.circle(x + w / 2, y + h * .62, w * .2, stroke=0, fill=1)
    c.ellipse(x + w * .15, y - h * .1, x + w * .85, y + h * .42, stroke=0, fill=1)
    c.restoreState()
