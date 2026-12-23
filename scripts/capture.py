"""Simulation de prise de vue au téléphone : fond, perspective 3D, ombre, lumière, balance des blancs, flou, bruit."""
import math
import cv2
import numpy as np

FONDS = ["bois", "bureau_gris", "tissu", "table_sombre", "nappe_claire"]
NIVEAUX = {"face": (0, 5), "leger": (5, 15), "fort": (15, 28)}


def _wb(rng):
    """Balance des blancs sur l'axe chaud/froid (BGR), avec une légère dérive du vert."""
    t = rng.uniform(-.045, .06); g = rng.uniform(-.012, .012)
    return [round(1 - t, 3), round(1 + g, 3), round(1 + t, 3)]


def tirer_parametres(rng, niveau, portrait):
    lo, hi = NIVEAUX[niveau]
    a = rng.uniform(lo, hi); th = rng.uniform(0, 2 * math.pi)  # inclinaison totale répartie sur 2 axes
    return dict(
        niveau=niveau, pitch=round(a * math.cos(th), 2), yaw=round(a * math.sin(th), 2),
        roll=round(rng.uniform(-3, 3) if niveau == "face" else rng.uniform(-9, 9), 2),
        remplissage=round(rng.uniform(.74, .9), 3), dx=rng.uniform(-.04, .04), dy=rng.uniform(-.04, .04),
        fond=rng.choice(FONDS), portrait=portrait,
        gain=round(rng.uniform(.82, 1.06), 3), grad=round(rng.uniform(0, .25), 3), grad_dir=rng.uniform(0, 2 * math.pi),
        vignette=round(rng.uniform(0, .3), 3), ombre_portee=rng.random() < .35,
        wb=_wb(rng),
        flou=round(rng.uniform(0, 1.3), 2), bouge=rng.random() < .12, bruit=round(rng.uniform(1.5, 5.5), 2),
        qualite=int(rng.integers(72, 95)), seed=int(rng.integers(0, 2**31 - 1)),
    )


def _noise_field(rng, h, w, scale):
    small = rng.random((max(2, h // scale), max(2, w // scale))).astype(np.float32)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)


def fond(kind, W, H, rng):
    h4, w4 = H // 4, W // 4
    if kind == "bois":
        base = np.array(rng.choice([[45, 90, 140], [35, 70, 115], [70, 120, 165]]), np.float32)
        y = np.arange(h4, dtype=np.float32)[:, None]
        ny = _noise_field(rng, h4, w4, 6) * 18
        stripes = np.sin((y + ny) * rng.uniform(.25, .45)) * .5 + .5
        t = .75 + .3 * stripes + .15 * _noise_field(rng, h4, w4, 2)
        img = base[None, None, :] * t[..., None]
    elif kind == "bureau_gris":
        g = rng.uniform(120, 175); img = np.full((h4, w4, 3), g, np.float32) * (0.92 + .12 * _noise_field(rng, h4, w4, 10))[..., None]
    elif kind == "tissu":
        base = np.array(rng.choice([[120, 60, 40], [40, 90, 40], [60, 40, 110], [30, 30, 120]]), np.float32)
        t = .85 + .15 * _noise_field(rng, h4, w4, 1) + .1 * _noise_field(rng, h4, w4, 12)
        img = base[None, None, :] * t[..., None]
    elif kind == "table_sombre":
        img = np.full((h4, w4, 3), rng.uniform(25, 55), np.float32) * (0.85 + .3 * _noise_field(rng, h4, w4, 8))[..., None]
    else:
        g = rng.uniform(200, 235); img = np.full((h4, w4, 3), g, np.float32) * (0.95 + .06 * _noise_field(rng, h4, w4, 3))[..., None]
        img[..., 0] *= rng.uniform(.9, 1.0)
    img = cv2.resize(np.clip(img, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(img, (3, 3), 0)


def homographie(P, wd, hd, W, H):
    f = 1.15 * max(W, H)
    k = P["remplissage"] * min(W / wd, H / hd)
    rx, ry, rz = map(math.radians, (P["pitch"], P["yaw"], P["roll"]))
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    R = Rz @ Ry @ Rx
    src = np.float32([[0, 0], [wd, 0], [wd, hd], [0, hd]])
    for _ in range(30):
        pts = []
        for u, v in src:
            X = np.array([(u - wd / 2) * k, (v - hd / 2) * k, 0.0])
            Pc = R @ X + np.array([P["dx"] * W, P["dy"] * H, f])
            pts.append([f * Pc[0] / Pc[2] + W / 2, f * Pc[1] / Pc[2] + H / 2])
        pts = np.float32(pts)
        m = 0.02 * min(W, H)
        if pts[:, 0].min() > m and pts[:, 1].min() > m and pts[:, 0].max() < W - m and pts[:, 1].max() < H - m: break
        k *= .96
    return cv2.getPerspectiveTransform(src, pts)


def eclairage(P, W, H, rng):
    h4, w4 = H // 4, W // 4
    yy, xx = np.mgrid[0:h4, 0:w4].astype(np.float32)
    xn, yn = xx / w4 - .5, yy / h4 - .5
    L = P["gain"] + P["grad"] * (xn * math.cos(P["grad_dir"]) + yn * math.sin(P["grad_dir"]))
    L -= P["vignette"] * (xn ** 2 + yn ** 2) * 1.6
    if P["ombre_portee"]:  # ombre du téléphone ou de la main
        sh = np.zeros((h4, w4), np.float32)
        cx, cy = rng.uniform(0, w4), rng.choice([rng.uniform(-h4 * .2, h4 * .25), rng.uniform(h4 * .75, h4 * 1.2)])
        cv2.ellipse(sh, (int(cx), int(cy)), (int(w4 * rng.uniform(.25, .5)), int(h4 * rng.uniform(.2, .4))), rng.uniform(0, 180), 0, 360, 1.0, -1)
        sh = cv2.GaussianBlur(sh, (0, 0), w4 * .06)
        L *= 1 - rng.uniform(.15, .3) * sh
    return cv2.resize(L, (W, H), interpolation=cv2.INTER_LINEAR)


def capture(flat, P, flou=None, bruit_seed=None):
    """flat : image BGR uint8 du document. Renvoie (photo BGR uint8, homographie, masque document)."""
    rng = np.random.default_rng(P["seed"])
    W, H = (1200, 1600) if P["portrait"] else (1600, 1200)
    bgimg = fond(P["fond"], W, H, rng)
    hd, wd = flat.shape[:2]
    Hm = homographie(P, wd, hd, W, H)
    warped = cv2.warpPerspective(flat, Hm, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT)
    mask = cv2.warpPerspective(np.full((hd, wd), 255, np.uint8), Hm, (W, H), flags=cv2.INTER_LINEAR)
    # ombre portée du papier sur le fond
    sm = cv2.resize(mask, (W // 4, H // 4)).astype(np.float32) / 255
    sm = cv2.GaussianBlur(sm, (0, 0), 3)
    M = np.float32([[1, 0, rng.uniform(1, 4)], [0, 1, rng.uniform(1, 5)]])
    sm = cv2.warpAffine(sm, M, (W // 4, H // 4))
    sm = cv2.resize(sm, (W, H))
    bgimg = (bgimg.astype(np.float32) * (1 - .45 * sm[..., None]))
    m = (mask.astype(np.float32) / 255)[..., None]
    img = warped.astype(np.float32) * m + bgimg * (1 - m)
    L = eclairage(P, W, H, rng)
    img *= L[..., None] * np.float32(P["wb"])[None, None, :]
    img = np.clip(img, 0, 255).astype(np.uint8)
    s = P["flou"] if flou is None else flou
    if s > .2: img = cv2.GaussianBlur(img, (0, 0), s)
    if P["bouge"]:
        n = int(rng.integers(3, 7)); ker = np.zeros((n, n), np.float32); ker[n // 2, :] = 1 / n
        ker = cv2.warpAffine(ker, cv2.getRotationMatrix2D((n / 2, n / 2), float(rng.uniform(0, 180)), 1), (n, n))
        ker /= max(ker.sum(), 1e-6); img = cv2.filter2D(img, -1, ker)
    nrng = np.random.default_rng(P["seed"] + 1 if bruit_seed is None else bruit_seed)
    noise = nrng.normal(0, P["bruit"], img.shape).astype(np.float32)
    img = np.clip(img.astype(np.float32) + noise, 0, 255).astype(np.uint8)
    return img, Hm, mask
