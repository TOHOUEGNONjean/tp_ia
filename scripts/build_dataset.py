"""Génère le jeu de données : photos d'originaux et leurs versions falsifiées sur l'image.

Usage : python3 build_dataset.py --sortie dataset --docs-par-modele 12 --graine 2026
"""
import argparse, csv, os, subprocess, sys, tempfile, random
import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from templates import MODELES
from data import person
from capture import tirer_parametres, capture
from forge import falsifier, px_box, TYPES, S, DPI


def rasteriser(pdf, png):
    subprocess.run(["pdftoppm", "-r", str(DPI), "-png", "-singlefile", pdf, png[:-4]], check=True)
    return cv2.imread(png, cv2.IMREAD_COLOR)


def jpeg(img, q):
    ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, int(q)])
    return buf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sortie", default="dataset")
    ap.add_argument("--docs-par-modele", type=int, default=12)
    ap.add_argument("--graine", type=int, default=2026)
    a = ap.parse_args()
    out = a.sortie
    for sd in ("authentiques", "falsifies", "_sources"): os.makedirs(os.path.join(out, sd), exist_ok=True)
    rng = np.random.default_rng(a.graine)
    n = a.docs_par_modele
    total = n * len(MODELES)
    # répartition équilibrée des fraudes et des angles
    ftypes = (TYPES * (total // len(TYPES) + 1))[:total]; rng.shuffle(ftypes)
    niveaux = ["face", "leger", "fort"]
    splits = (["train"] * (n - 2 * max(1, round(n * .15)))) + ["val"] * max(1, round(n * .15)) + ["test"] * max(1, round(n * .15))

    docs, biblio = [], {"stamp": [], "signature": [], "logo": []}
    tmp = tempfile.mkdtemp()
    print("1/2 rendu des documents")
    for mid, (fn, tdoc, orient) in MODELES.items():
        sp = list(splits); random.Random(a.graine + mid).shuffle(sp)
        for k in range(1, n + 1):
            seed = int(rng.integers(0, 2**31 - 1))
            prng = random.Random(seed)
            p = person(prng)
            pdf = os.path.join(out, "_sources", f"m{mid:02d}_{tdoc}_{k:03d}.pdf")
            d = fn(pdf, p, prng)
            flat = rasteriser(pdf, os.path.join(tmp, "f.png"))
            png = os.path.join(tmp, f"m{mid:02d}_{k:03d}.png"); cv2.imwrite(png, flat)
            for r in d.regions:
                if r["kind"] in biblio and r["key"] != "timbre":
                    b = px_box(r["bbox"], d.H); h, w = flat.shape[:2]
                    b = [max(0, b[0]), max(0, b[1]), min(w, b[2]), min(h, b[3])]
                    if b[2] - b[0] > 10 and b[3] - b[1] > 10: biblio[r["kind"]].append((mid, flat[b[1]:b[3], b[0]:b[2]].copy()))
            docs.append(dict(mid=mid, tdoc=tdoc, k=k, p=p, regions=d.regions, Hpt=d.H, png=png, portrait=orient == "portrait",
                             niveau=niveaux[(k - 1) % 3], split=sp[k - 1]))
        print(f"  m{mid:02d} ok")

    print("2/2 photos et falsifications")
    rows = []
    for i, doc in enumerate(docs):
        flat = cv2.imread(doc["png"], cv2.IMREAD_COLOR)
        P = tirer_parametres(rng, doc["niveau"], doc["portrait"])
        photo, Hm, _ = capture(flat, P)
        base = f"m{doc['mid']:02d}_{doc['tdoc']}_{doc['k']:03d}"
        f_orig = base + "_orig.jpg"
        jpeg(photo, P["qualite"]).tofile(os.path.join(out, "authentiques", f_orig))
        commun = dict(modele=f"m{doc['mid']:02d}", type_doc=doc["tdoc"], num=doc["k"], angle_niveau=P["niveau"],
                      pitch=P["pitch"], yaw=P["yaw"], roll=P["roll"], flou=P["flou"], bruit=P["bruit"],
                      qualite_jpeg=P["qualite"], fond=P["fond"], split=doc["split"], paire=base)
        rows.append(dict(fichier=f_orig, dossier="authentiques", classe=0, type_fraude="aucune", champ="", detail="",
                         zone_x="", zone_y="", zone_l="", zone_h="", **commun))
        # falsification sur l'image du document, puis retouche de la photo dans la zone modifiée
        frng = np.random.default_rng(P["seed"] + 7)
        fimg, ftype, champ, detail = falsifier(flat, doc["regions"], doc["p"], doc["Hpt"], ftypes[i], biblio, doc["mid"], frng)
        diff = (cv2.absdiff(fimg, flat).max(axis=2) > 10).astype(np.uint8) * 255
        diff = cv2.dilate(diff, np.ones((9, 9), np.uint8))
        Wc, Hc = photo.shape[1], photo.shape[0]
        m = cv2.warpPerspective(diff, Hm, (Wc, Hc), flags=cv2.INTER_LINEAR)
        m = cv2.GaussianBlur(m, (0, 0), 1.2).astype(np.float32)[..., None] / 255
        patch, _, _ = capture(fimg, P, flou=P["flou"] * float(frng.uniform(.4, 1.0)), bruit_seed=P["seed"] + 99)
        q2 = int(frng.integers(80, 98))
        patch = cv2.imdecode(jpeg(patch, q2), cv2.IMREAD_COLOR)  # trace de double compression
        faux = np.clip(photo.astype(np.float32) * (1 - m) + patch.astype(np.float32) * m, 0, 255).astype(np.uint8)
        ys, xs = np.where(m[..., 0] > .3)
        zx, zy = (int(xs.min()), int(ys.min())) if len(xs) else (0, 0)
        zl, zh = (int(xs.max() - zx), int(ys.max() - zy)) if len(xs) else (0, 0)
        f_faux = f"{base}_faux_{ftype}.jpg"
        jpeg(faux, P["qualite"]).tofile(os.path.join(out, "falsifies", f_faux))
        rows.append(dict(fichier=f_faux, dossier="falsifies", classe=1, type_fraude=ftype, champ=champ, detail=detail,
                         zone_x=zx, zone_y=zy, zone_l=zl, zone_h=zh, **commun))
        if (i + 1) % 20 == 0: print(f"  {i + 1}/{len(docs)}")

    cols = ["fichier", "dossier", "classe", "type_fraude", "champ", "detail", "zone_x", "zone_y", "zone_l", "zone_h",
            "modele", "type_doc", "num", "paire", "split", "angle_niveau", "pitch", "yaw", "roll", "flou", "bruit", "qualite_jpeg", "fond"]
    with open(os.path.join(out, "labels.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=cols, delimiter=";"); wr.writeheader(); wr.writerows(rows)
    print("terminé :", len(rows), "images")


if __name__ == "__main__":
    main()
