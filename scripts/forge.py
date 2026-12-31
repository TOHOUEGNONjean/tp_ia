"""Falsifications réalisées sur l'image du document (Pillow + OpenCV)."""
import datetime, random
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from prims import FONTS
from data import person, date_fr, SPECIALITES

DPI = 150
S = DPI / 72
TYPES = ["texte_modifie", "texte_desaligne", "cachet_colle", "cachet_tourne",
         "signature_collee", "logo_remplace", "zone_masquee", "date_incoherente"]
AUTRES_POLICES = ["DejaSans", "Sans", "Serif", "Cardo", "Poppins", "Crimson", "Narrow", "SerifB", "SansB"]


class R(random.Random):
    """Générateur Python avec la méthode integers de numpy."""
    def integers(self, a, b=None, size=None):
        if b is None: a, b = 0, a
        if size: return np.array([self.randint(int(a), int(b) - 1) for _ in range(size)])
        return self.randint(int(a), int(b) - 1)


def px_box(b, Hpt, pad=0):
    x0, y0, x1, y1 = b
    return [int(x0 * S) - pad, int((Hpt - y1) * S) - pad, int(x1 * S) + pad, int((Hpt - y0) * S) + pad]


def clamp(box, w, h):
    return [max(0, box[0]), max(0, box[1]), min(w, box[2]), min(h, box[3])]


def couleur_fond(img, box):
    """Médiane d'un anneau autour de la zone (le faussaire efface avec la couleur du papier)."""
    h, w = img.shape[:2]
    x0, y0, x1, y1 = clamp([box[0] - 8, box[1] - 8, box[2] + 8, box[3] + 8], w, h)
    ring = np.concatenate([img[y0:box[1], x0:x1].reshape(-1, 3), img[box[3]:y1, x0:x1].reshape(-1, 3),
                           img[y0:y1, x0:box[0]].reshape(-1, 3), img[y0:y1, box[2]:x1].reshape(-1, 3)])
    if len(ring) == 0: return (240, 240, 240)
    return tuple(int(v) for v in np.median(ring, axis=0))


def police(name, size_pt):
    return ImageFont.truetype(FONTS[name], max(6, int(round(size_pt * S))))


def hex2bgr(h):
    h = h.lstrip("#"); r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (b, g, r)


def dessiner_texte(img, reg, text, Hpt, font_name=None, size_mul=1.0, color=None, dx=0, dy=0):
    pil = Image.fromarray(img[..., ::-1].copy())
    d = ImageDraw.Draw(pil)
    f = police(font_name or reg["font"], reg["size"] * size_mul)
    col = color or hex2bgr(reg["color"])
    ax, ay = reg["anchor"]
    if reg["align"] == "l": x, anc = reg["bbox"][0] * S, "ls"
    elif reg["align"] == "c": x, anc = ax * S, "ms"
    else: x, anc = ax * S, "rs"
    d.text((x + dx, (Hpt - ay) * S + dy), text, font=f, fill=(col[2], col[1], col[0]), anchor=anc)
    return np.array(pil)[..., ::-1].copy()


def effacer(img, box, col):
    cv2.rectangle(img, (box[0], box[1]), (box[2], box[3]), col, -1)


def nouvelle_valeur(reg, p, rng):
    """Remplace la valeur d'un champ en gardant la casse et le format d'origine."""
    t, k = reg["text"], reg["key"]
    q = person(rng)
    pairs = []
    if k == "nom":
        for a, b in [(p["nom_complet"], q["nom_complet"]), (p["nom_inverse"], q["nom_inverse"])]:
            pairs += [(a.upper(), b.upper()), (a, b)]
    elif k == "mention":
        new = rng.choice([m for m in ["TRÈS BIEN", "BIEN", "ASSEZ-BIEN"] if m != p["mention"]])
        pairs = [(p["mention"], new), (p["mention"].title(), new.title()), (p["note_s"], f"{rng.uniform(15.5, 18.5):.2f}".replace(".", ","))]
    elif k == "note":
        pairs = [(p["note_s"], f"{rng.uniform(15.5, 18.5):.2f}".replace(".", ","))]
    elif k == "matricule":
        pairs = [(p["matricule"], q["matricule"]), (p["matricule"][:6], q["matricule"][:6])]
    elif k == "specialite":
        _, _, spe = rng.choice([s for s in SPECIALITES if s[2] != p["specialite"]])
        pairs = [(p["specialite"], spe), (p["specialite"].title(), spe.title()), (p["serie"][1], "Mathématiques et Physique")]
    elif k == "naiss":
        n2 = p["naiss"].replace(year=p["naiss"].year + rng.choice([-3, -2, 2, 3]))
        pairs = [(date_fr(p["naiss"]), date_fr(n2)), (date_fr(p["naiss"], False), date_fr(n2, False))]
    elif k in ("date_deliv",):
        n2 = p["delib"] - datetime.timedelta(days=int(rng.integers(30, 400)))
        pairs = [(date_fr(p["deliv"]).upper(), date_fr(n2).upper()), (date_fr(p["deliv"]), date_fr(n2)), (date_fr(p["deliv"], False), date_fr(n2, False))]
    for a, b in pairs:
        if a and a in t: return t.replace(a, b)
    return None


def champs(regions, keys):
    return [r for r in regions if r["kind"] == "text" and r["key"] in keys and not r.get("boxed")]


def coller(img, crop, box, mode, rng, sc_range=(.92, 1.08), off=6):
    """Colle un élément dans box. mode 'rect' : avec son fond ; 'encre' : multiplication (seule l'encre se dépose)."""
    h, w = img.shape[:2]
    bw, bh = box[2] - box[0], box[3] - box[1]
    sc = rng.uniform(*sc_range)
    cw, ch = max(4, int(bw * sc)), max(4, int(bh * sc))
    crop = cv2.resize(crop, (cw, ch), interpolation=cv2.INTER_AREA)
    x0 = box[0] + (bw - cw) // 2 + int(rng.integers(-off, off + 1)); y0 = box[1] + (bh - ch) // 2 + int(rng.integers(-off, off + 1))
    x0, y0 = max(0, min(w - cw, x0)), max(0, min(h - ch, y0))
    roi = img[y0:y0 + ch, x0:x0 + cw]
    if mode == "rect":
        roi[:] = crop
    else:
        border = np.concatenate([crop[0], crop[-1], crop[:, 0], crop[:, -1]])
        paper = np.median(border, axis=0).astype(np.float32) + 1
        ink = np.clip(crop.astype(np.float32) / paper[None, None, :], 0, 1)
        roi[:] = np.clip(roi.astype(np.float32) * ink, 0, 255).astype(np.uint8)
    return [x0, y0, x0 + cw, y0 + ch]


def falsifier(flat, regions, p, Hpt, ftype, biblio, model_id, rng, niveau="discret"):
    """Renvoie (image falsifiée, champ visé, détail). biblio : éléments d'autres documents {kind: [(model_id, crop)]}."""
    rng = R(int(rng.integers(0, 2**31 - 1)))
    img = flat.copy(); h, w = img.shape[:2]
    V = niveau == "visible"
    if ftype in ("texte_modifie", "zone_masquee"):
        cands = champs(regions, ["nom", "mention", "note", "matricule", "specialite", "naiss"])
        rng.shuffle(cands)
        for reg in cands:
            new = nouvelle_valeur(reg, p, rng)
            if not new: continue
            box = clamp(px_box(reg["bbox"], Hpt, 5 if V else 2), w, h)
            if ftype == "texte_modifie":
                effacer(img, box, couleur_fond(img, box))
                autre = [f for f in AUTRES_POLICES if f != reg["font"]]
                if V: fn, mul = rng.choice(autre), rng.uniform(.82, 1.18)
                elif rng.random() < .6: fn, mul = rng.choice(autre), rng.uniform(.92, 1.06)
                else: fn, mul = reg["font"], rng.uniform(.95, 1.05)
                j = 70 if V else 25
                col = tuple(int(np.clip(c + rng.integers(-j, j + 1), 0, 255)) for c in hex2bgr(reg["color"]))
                img = dessiner_texte(img, reg, new, Hpt, fn, mul, col, dy=int(rng.integers(-4, 5)) if V else 0)
                return img, ftype, reg["key"], f"{fn}"
            else:
                pad = int(rng.integers(8, 17)) if V else int(rng.integers(3, 8))
                pts = np.array([[box[0] - pad + rng.integers(-3, 4), box[1] - pad + rng.integers(-2, 3)],
                                [box[2] + pad + rng.integers(-3, 4), box[1] - pad + rng.integers(-2, 3)],
                                [box[2] + pad + rng.integers(-3, 4), box[3] + pad + rng.integers(-2, 3)],
                                [box[0] - pad + rng.integers(-3, 4), box[3] + pad + rng.integers(-2, 3)]], np.int32)
                blanc = tuple(int(v) for v in (rng.integers(248, 256, 3) if V else rng.integers(236, 252, 3)))
                cv2.fillPoly(img, [pts], blanc)
                fn = rng.choice(["Chorus", "Sans", "SerifI", "DejaSans"])
                col = rng.choice([(140, 40, 20), (30, 30, 30), (160, 60, 30)])
                img = dessiner_texte(img, reg, new, Hpt, fn, rng.uniform(.9, 1.05) * (1.25 if fn == "Chorus" else 1), col)
                return img, ftype, reg["key"], fn
        ftype = "texte_desaligne"
    if ftype == "texte_desaligne":
        cands = champs(regions, ["nom", "mention", "note", "matricule", "specialite", "naiss", "date_deliv", "numero", "lieu"])
        reg = cands[int(rng.integers(len(cands)))]
        box = clamp(px_box(reg["bbox"], Hpt, 3), w, h)
        bg = couleur_fond(img, box)
        crop = Image.fromarray(img[box[1]:box[3], box[0]:box[2], ::-1].copy())
        effacer(img, box, bg)
        ang = float(rng.choice([-1, 1]) * (rng.uniform(3, 7) if V else rng.uniform(.8, 3.5)))
        crop = crop.rotate(ang, expand=True, fillcolor=(bg[2], bg[1], bg[0]), resample=Image.BICUBIC)
        dx = int(rng.choice([-1, 1]) * (rng.integers(12, 36) if V else rng.integers(3, 18)))
        dy = int(rng.choice([-1, 1]) * (rng.integers(6, 16) if V else rng.integers(3, 9)))
        x0 = max(0, min(w - crop.width, box[0] + dx)); y0 = max(0, min(h - crop.height, box[1] + dy))
        img[y0:y0 + crop.height, x0:x0 + crop.width] = np.array(crop)[..., ::-1]
        return img, ftype, reg["key"], f"angle={ang:.1f} dx={dx} dy={dy}"
    if ftype == "date_incoherente":
        reg = [r for r in regions if r["kind"] == "text" and r["key"] == "date_deliv"][0]
        new = nouvelle_valeur(reg, p, rng)
        box = clamp(px_box(reg["bbox"], Hpt, 2), w, h)
        effacer(img, box, couleur_fond(img, box))
        if V:
            col = tuple(int(np.clip(c + rng.integers(-60, 61), 0, 255)) for c in hex2bgr(reg["color"]))
            img = dessiner_texte(img, reg, new, Hpt, rng.choice([f for f in AUTRES_POLICES if f != reg["font"]]), rng.uniform(.88, 1.12), col)
        else:
            img = dessiner_texte(img, reg, new, Hpt)
        return img, ftype, "date_deliv", new
    if ftype in ("cachet_colle", "cachet_tourne", "signature_collee", "logo_remplace"):
        kind = {"cachet_colle": "stamp", "cachet_tourne": "stamp", "signature_collee": "signature", "logo_remplace": "logo"}[ftype]
        cands = [r for r in regions if r["kind"] == kind and r["key"] != "timbre"]
        reg = cands[int(rng.integers(len(cands)))]
        box = clamp(px_box(reg["bbox"], Hpt, 0), w, h)
        bg = couleur_fond(img, box)
        if ftype == "cachet_tourne":
            crop = img[box[1]:box[3], box[0]:box[2]].copy()
            effacer(img, box, bg) if rng.random() < (.4 if V else .7) else None
            ang = float(rng.choice([-1, 1]) * (rng.uniform(40, 90) if V else rng.uniform(15, 45)))
            sc = float(rng.uniform(.7, 1.35) if V else rng.uniform(.85, 1.2))
            M = cv2.getRotationMatrix2D((crop.shape[1] / 2, crop.shape[0] / 2), ang, sc)
            crop = cv2.warpAffine(crop, M, (crop.shape[1], crop.shape[0]), borderValue=bg)
            coller(img, crop, box, "encre", rng)
            return img, ftype, reg["key"], f"angle={ang:.0f} echelle={sc:.2f}"
        pool = [c for (mid, c) in biblio[kind] if mid != model_id]
        crop = pool[int(rng.integers(len(pool)))]
        if kind == "logo":
            effacer(img, box, bg); mode = "rect"
        else:
            if rng.random() < .8: effacer(img, box, bg)
            mode = "rect" if (V or rng.random() < .4) else "encre"
        if V: coller(img, crop, box, mode, rng, sc_range=(.75, 1.3), off=20)
        else: coller(img, crop, box, mode, rng)
        return img, ftype, reg["key"], mode
    raise ValueError(ftype)
