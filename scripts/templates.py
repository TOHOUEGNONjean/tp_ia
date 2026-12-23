"""Dix modèles fictifs (5 attestations, 5 diplômes). Chaque fonction dessine un document rempli et renvoie le Doc."""
import math
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from prims import *
from data import date_fr, MOIS_EN

LW, LH = landscape(A4)
PW, PH = A4


def bg(c, W, H, col):
    c.setFillColor(rgba(col)); c.rect(0, 0, W, H, stroke=0, fill=1)


# ---------------------------------------------------------------- m01 attestation UNS (paysage, vert)
def m01(path, p, rng):
    W, H = LW, LH; d = Doc(path, W, H, "Attestation UNS"); c = d.c
    g, gl = rgba("#1F7A3A"), rgba("#1F7A3A", .5)
    bg(c, W, H, "#FBFCF8")
    microtext_fill(c, 30, 30, W - 30, H - 30, "UNS SAKARO ATTESTATION AUTHENTIQUE", rgba("#1F7A3A", .045), 3.4, 5.2)
    for k, R in enumerate([150, 118, 86]): rosette(c, W / 2, H / 2 - 20, R, rgba("#1F7A3A", .07), 29 + 4 * k, .3)
    c.setStrokeColor(g); c.setLineWidth(2.2); c.rect(14, 14, W - 28, H - 28)
    c.setLineWidth(.7); c.rect(19, 19, W - 38, H - 38)
    guilloche_band(c, 24, 24, W - 24, H - 24, gl, 3.2, 3, 14); c.setStrokeColor(g); c.rect(29, 29, W - 58, H - 58)
    for xx in (W * .18, W / 2, W * .82):
        for yy in (H - 21, 17):
            c.setFillColor(rgba("#FBFCF8")); c.rect(xx - 18, yy - 3, 36, 13, stroke=0, fill=1)
            d.t(xx, yy, "Uns", "SerifBI", 13, "#1F7A3A", "c")
    emblem(d, 95, H - 95, 44, "UNIVERSITÉ NATIONALE DE SAKARO", "SCIENTIA ET LABOR", g, rgba("#E8C547"), "livre")
    d.t(95, H - 150, "UNIVERSITÉ NATIONALE DE SAKARO", "SansB", 7, align="c"); d.t(95, H - 158, "(UNS)", "SansB", 7, align="c")
    emblem(d, W - 95, H - 95, 44, "FACULTÉ DES SCIENCES ÉCONOMIQUES", "ET DE GESTION", g, rgba("#E8C547"), "graph")
    d.t(W - 95, H - 150, "FACULTÉ DES SCIENCES ÉCONOMIQUES", "SansB", 7, align="c"); d.t(W - 95, H - 158, "ET DE GESTION (FASEG)", "SansB", 7, align="c")
    d.t(W / 2, H - 52, "RÉPUBLIQUE DU KÉRANDA", "SansB", 11, align="c")
    d.t(W / 2, H - 71, "MINISTÈRE DE L'ENSEIGNEMENT SUPÉRIEUR", "SansB", 9.5, align="c")
    d.t(W / 2, H - 83, "ET DE LA RECHERCHE SCIENTIFIQUE", "SansB", 9.5, align="c")
    d.t(165, H - 58, "N° " + p["num"], "Mono", 13, "#B3121F", key="numero")
    d.t(W / 2 + .8, H - 121.8, "ATTESTATION DE LICENCE", "Deco", 30, "#2B2B2B", "c")
    d.t(W / 2, H - 121, "ATTESTATION DE LICENCE", "Deco", 30, "#1F7A3A", "c")
    d.t(W / 2, H - 140, f"N° {p['num2']}-{p['annee']}/UNS/FASEG/D/VD/SSE", "SerifB", 10.5, align="c")
    y = H - 178
    vis = ["Nous, Professeurs de la Faculté des Sciences Économiques et de Gestion (FASEG) de l'Université Nationale de Sakaro (UNS),",
           "Vu la loi n° 2011-014 du 12 mai 2011 portant orientation de l'enseignement supérieur en République du Kéranda ;",
           "Vu le décret n° 2012-207 du 3 août 2012 portant création, organisation et fonctionnement de l'Université Nationale de Sakaro ;",
           "Vu l'arrêté n° 0418/MESRS/CAB/DC/SGM du 15 avril 2014 portant attribution et fonctionnement de la FASEG ;",
           "Vu l'arrêté rectoral n° 0233-17/UNS/SG/VR-AA fixant le régime du contrôle des aptitudes et des connaissances ;"]
    for v in vis: d.t(62, y, v, "Serif", 7.6); y -= 10.5
    y -= 8
    w = d.t(62, y, "Vu la délibération du jury en date du ", "Serif", 10.5)
    d.t(62 + w, y, date_fr(p["delib"]) + ".", "SerifB", 10.5, key="date_delib"); y -= 26
    w = d.t(62, y, "Il est délivré à", "Serif", 11.5); dotted(c, 62 + w + 3, y, 430)
    d.t(62 + w + 9, y + 1.5, f"{p['civ']} {p['nom_complet']}", "SerifB", 11.5, "#0B1F5C", key="nom")
    w = d.t(432, y, p["ne"] + " le", "Serif", 11.5); dotted(c, 432 + w + 3, y, 600)
    d.t(432 + w + 9, y + 1.5, date_fr(p["naiss"], False), "SerifB", 11.5, "#0B1F5C", key="naiss")
    w = d.t(602, y, "à", "Serif", 11.5); dotted(c, 602 + w + 3, y, W - 62)
    d.t(602 + w + 9, y + 1.5, p["lieu"], "SerifB", 11.5, "#0B1F5C", key="lieu"); y -= 24
    w = d.t(62, y, p["inscrit"] + " à l'Université Nationale de Sakaro sous le numéro matricule", "Serif", 11.5)
    dotted(c, 62 + w + 3, y, W - 62); d.t(62 + w + 9, y + 1.5, p["matricule"], "SerifB", 11.5, "#0B1F5C", key="matricule"); y -= 38
    d.t(W / 2, y, "ATTESTATION DE LICENCE PROFESSIONNELLE", "SerifB", 14.5, "#111111", "c"); y -= 28
    for (lab, val, x0, x1, k) in [("Domaine :", p["domaine"], 62, 470, "domaine"), ("Mention :", p["mention_dip"], 490, W - 62, "mention_dip")]:
        w = d.t(x0, y, lab, "SerifB", 10.5); dotted(c, x0 + w + 3, y, x1); d.t(x0 + w + 9, y + 1.5, val, "SerifB", 10, "#0B1F5C", key=k)
    y -= 21
    for (lab, val, x0, x1, k) in [("Spécialité :", p["specialite"], 62, 470, "specialite"), ("Côte (Mention) :", f"{p['mention']} ({p['note_s']}/20)", 490, W - 62, "mention")]:
        w = d.t(x0, y, lab, "SerifB", 10.5); dotted(c, x0 + w + 3, y, x1); d.t(x0 + w + 9, y + 1.5, val, "SerifB", 10, "#0B1F5C", key=k)
    y -= 28
    d.t(62, y, "En foi de quoi la présente attestation lui est délivrée pour servir et valoir ce que de droit.", "SerifI", 9.5)
    d.t(W - 62, y, "Fait à Sakaro, le " + date_fr(p["deliv"]), "Serif", 10, align="r", key="date_deliv")
    d.t(160, 150, "Le Doyen de la FASEG,", "SerifB", 10, align="c"); d.t(W / 2, 150, "L'Impétrant(e),", "SerifB", 10, align="c")
    d.t(W - 165, 150, "Le Vice-Recteur chargé des Affaires", "SerifB", 10, align="c")
    d.t(W - 165, 139, "Académiques de l'Université Nationale de Sakaro,", "SerifB", 10, align="c")
    stamp(d, 135, 104, 34, ("FACULTÉ DES SCIENCES ÉCO. ET DE GESTION", "UNIVERSITÉ NATIONALE DE SAKARO"), ["FASEG", "LE DOYEN", "UNS"], rgba("#2440A8", .78), rng.uniform(-20, 5), rng.randint(0, 9999))
    signature(d, 150, 96, 90, 24, rgba("#0B1F5C", .9), rng.randint(0, 9999), 1.1)
    signature(d, W / 2 - 35, 104, 70, 18, rgba("#1A3A9C", .85), rng.randint(0, 9999), .9, key="signature_titulaire")
    stamp(d, W - 205, 100, 36, ("UNIVERSITÉ NATIONALE DE SAKARO", "VICE-RECTORAT AFFAIRES ACADÉMIQUES"), ["UNS", "1er VICE", "RECTEUR"], rgba("#8E1F7A", .72), rng.uniform(-5, 18), rng.randint(0, 9999))
    signature(d, W - 195, 92, 90, 26, rgba("#0B1F5C", .9), rng.randint(0, 9999), 1.1)
    d.t(160, 62, "Professeur Codjo Arsène DOSSOU-GBÈTE", "SerifBI", 9.5, align="c")
    d.t(W - 165, 62, "Professeur Yémalin Gildas HOUNKANRIN", "SerifBI", 9.5, align="c")
    d.t(W / 2, 49, f"Enregistrée au Rectorat le {date_fr(p['reg'], False)}  sous le N° {p['num3']}/UNS/VR-AA/SCO", "Serif", 8.5, align="c")
    d.t(W / 2, 37, "NB : Cette attestation n'est délivrée qu'une seule fois. Le titulaire devra en faire des copies certifiées conformes.", "SerifBI", 6.8, align="c")
    qr_block(d, W / 2 + 95, 80, 36, f"UNS|ATT|{p['num']}|{p['matricule']}|{p['nom_complet']}")
    d.save(); return d


# ---------------------------------------------------------------- m02 diplôme UNS (paysage, bordeaux et or)
def m02(path, p, rng):
    W, H = LW, LH; d = Doc(path, W, H, "Diplome UNS"); c = d.c
    bord, gold = rgba("#6E1423"), rgba("#B08D2E")
    bg(c, W, H, "#FBF6E9")
    microtext_fill(c, 40, 40, W - 40, H - 40, "REPUBLIQUE DU KERANDA UNS DIPLOME ORIGINAL", rgba("#6E1423", .04), 3.2, 4.8)
    for k, R in enumerate([170, 140, 108, 72]): rosette(c, W / 2, H / 2 - 10, R, rgba("#B08D2E", .11), 31 + 3 * k, .3)
    c.setFillColor(bord); c.rect(10, 10, W - 20, H - 20, stroke=0, fill=1)
    c.setFillColor(rgba("#FBF6E9")); c.rect(22, 22, W - 44, H - 44, stroke=0, fill=1)
    c.saveState(); pth = c.beginPath(); pth.rect(10, 10, W - 20, H - 20); c.clipPath(pth, stroke=0, fill=0)
    guilloche_band(c, 16, 16, W - 16, H - 16, rgba("#E8D08A", .9), 4, 4, 16, .4); c.restoreState()
    for k, R in enumerate([150, 110]): rosette(c, W / 2, H / 2 - 10, R, rgba("#B08D2E", .10), 31 + 3 * k, .3)
    c.setStrokeColor(gold); c.setLineWidth(1.5); c.rect(28, 28, W - 56, H - 56); c.setLineWidth(.5); c.rect(32, 32, W - 64, H - 64)
    guilloche_band(c, 38, 38, W - 38, H - 38, rgba("#B08D2E", .55), 2.6, 3, 11, .3); c.rect(43, 43, W - 86, H - 86)
    for xx, yy in [(38, 38), (W - 38, 38), (38, H - 38), (W - 38, H - 38)]:
        c.setFillColor(rgba("#FBF6E9")); c.circle(xx, yy, 13, stroke=0, fill=1); rosette(c, xx, yy, 12, gold, 13, .35, N=600)
    d.t(W / 2, H - 66, "RÉPUBLIQUE DU KÉRANDA", "SansB", 11, align="c")
    d.t(W / 2, H - 77, "Fraternité  *  Justice  *  Travail", "SerifI", 8.5, align="c")
    d.t(W / 2, H - 91, "MINISTÈRE DE L'ENSEIGNEMENT SUPÉRIEUR ET DE LA RECHERCHE SCIENTIFIQUE", "SansB", 9, align="c")
    emblem(d, 108, H - 100, 46, "UNIVERSITÉ NATIONALE DE SAKARO", "SCIENTIA ET LABOR", bord, gold, "livre")
    emblem(d, W - 108, H - 100, 46, "FACULTÉ DES SCIENCES ÉCONOMIQUES", "ET DE GESTION", bord, gold, "graph")
    d.t(W / 2, H - 112, "UNIVERSITÉ NATIONALE DE SAKARO", "SerifB", 13, "#6E1423", "c")
    d.t(W / 2 + 1, H - 161, "DIPLÔME DE LICENCE", "Deco", 40, "#8A6D1F", "c"); d.t(W / 2, H - 160, "DIPLÔME DE LICENCE", "Deco", 40, "#6E1423", "c")
    y = H - 205
    d.t(W / 2, y, "Le Recteur de l'Université Nationale de Sakaro, vu les textes en vigueur, vu le procès-verbal de délibération", "Serif", 10.5, align="c"); y -= 15
    w = pdfmetrics.stringWidth("du jury en date du ", "Serif", 10.5) + pdfmetrics.stringWidth(date_fr(p["delib"]) + ", atteste que", "Serif", 10.5)
    x0 = W / 2 - w / 2; x0 += d.t(x0, y, "du jury en date du ", "Serif", 10.5)
    x0 += d.t(x0, y, date_fr(p["delib"]), "Serif", 10.5, key="date_delib"); d.t(x0, y, ", atteste que", "Serif", 10.5); y -= 29
    d.t(W / 2, y, f"{p['civ']} {p['nom_complet']}", "SerifBI", 22, "#0B1F5C", "c", key="nom"); y -= 24
    d.t(W / 2, y, f"{p['ne']} le {date_fr(p['naiss'])} à {p['lieu']}, matricule {p['matricule']},", "Serif", 10.5, align="c", key="naiss"); y -= 15
    d.t(W / 2, y, "a satisfait aux épreuves et obtenu le grade de", "Serif", 10.5, align="c"); y -= 30
    d.t(W / 2, y, "LICENCE PROFESSIONNELLE", "SerifB", 15, "#6E1423", "c"); y -= 28
    rows = [("Domaine", p["domaine"].title(), "domaine"), ("Mention", p["mention_dip"].title(), "mention_dip"),
            ("Spécialité", p["specialite"].title(), "specialite"), ("Mention obtenue", p["mention"].title(), "mention")]
    for i, (k, v, key) in enumerate(rows):
        xx = W / 2 - 260 if i % 2 == 0 else W / 2 + 20; yy = y - (i // 2) * 17
        w = d.t(xx, yy, k + " : ", "SerifB", 10.5); d.t(xx + w, yy, v, "SerifI", 10.5, "#0B1F5C", key=key)
    y -= 46
    d.t(W / 2, y, "pour en jouir avec les droits et prérogatives qui y sont attachés.", "SerifI", 10, align="c"); y -= 18
    d.t(W / 2, y, "Fait à Sakaro, le " + date_fr(p["deliv"]), "Serif", 10, align="c", key="date_deliv")
    d.t(165, 150, "Le Doyen de la FASEG", "SerifB", 10, align="c"); d.t(W / 2, 132, "Le Titulaire", "SerifB", 10, align="c")
    d.t(W - 170, 150, "Le Recteur", "SerifB", 10, align="c")
    stamp(d, 140, 110, 34, ("FACULTÉ DES SCIENCES ÉCO. ET DE GESTION", "UNIVERSITÉ NATIONALE DE SAKARO"), ["FASEG", "LE DOYEN", "UNS"], rgba("#2440A8", .75), rng.uniform(-15, 5), rng.randint(0, 9999))
    signature(d, 152, 100, 88, 24, rgba("#0B1F5C", .9), rng.randint(0, 9999), 1.1)
    signature(d, W / 2 - 35, 92, 70, 18, rgba("#1A3A9C", .85), rng.randint(0, 9999), .9, key="signature_titulaire")
    stamp(d, W - 205, 106, 37, ("UNIVERSITÉ NATIONALE DE SAKARO", "RÉPUBLIQUE DU KÉRANDA"), ["UNS", "LE RECTEUR", "SAKARO"], rgba("#8E1F7A", .7), rng.uniform(-5, 15), rng.randint(0, 9999))
    signature(d, W - 200, 96, 92, 26, rgba("#0B1F5C", .9), rng.randint(0, 9999), 1.15)
    d.t(165, 62, "Professeur Codjo Arsène DOSSOU-GBÈTE", "SerifBI", 9.5, align="c")
    d.t(W - 170, 62, "Professeur Mahougnon Firmin AHOYO", "SerifBI", 9.5, align="c")
    gold_seal(c, W / 2 + 120, 105, 30, "SCEAU OFFICIEL", f"UNS {p['annee']}")
    qr_block(d, W / 2 - 150, 86, 40, f"UNS|DIP|{p['num']}|{p['matricule']}|{p['nom_complet']}")
    d.t(62, 47, f"N° D-LIC-{str(p['annee'])[2:]}-{p['num3']}", "Mono", 12, "#B3121F", key="numero")
    d.t(W / 2, 48, f"Enregistré au Rectorat sous le N° {p['num2']}/UNS/R/SG/SSE/{p['annee']}", "Serif", 7.5, align="c")
    d.save(); return d


# ---------------------------------------------------------------- m03 attestation de succès (portrait, jaune)
def m03(path, p, rng):
    W, H = PW, PH; d = Doc(path, W, H, "Attestation de succes OKEC"); c = d.c
    bg(c, W, H, "#FAF0A0")
    # filigrane : carte fictive et balance
    c.setFillColor(rgba("#E2C24A", .45))
    pth = c.beginPath(); pts = [(260, 520), (330, 560), (400, 540), (430, 470), (410, 390), (440, 330), (390, 260), (320, 240), (280, 300), (240, 360), (220, 440)]
    pth.moveTo(*pts[0]); [pth.lineTo(*q) for q in pts[1:]]; pth.close(); c.drawPath(pth, stroke=0, fill=1)
    for k, R in enumerate([120, 80]): rosette(c, W / 2 + 30, 420, R, rgba("#C49A1C", .25), 23 + 4 * k, .35)
    c.saveState(); c.translate(W / 2, 330); c.rotate(28); c.setFillColor(rgba("#D4AE34", .35)); c.setFont("Archivo", 46)
    c.drawCentredString(0, 0, "TRAVAIL  JUSTICE"); c.restoreState()
    microtext_fill(c, 0, 0, W, H, "OKEC EXAMENS ET CONCOURS", rgba("#B8941C", .07), 3, 5)
    # en-tête
    emblem(d, 62, H - 60, 26, "RÉPUBLIQUE DU KÉRANDA", "OKEC", rgba("#7A5A10"), rgba("#3C8D3C"), "balance", "#FAF0A0")
    for i, ln in enumerate(["MINISTÈRE", "DE L'ENSEIGNEMENT SUPÉRIEUR", "ET DE LA RECHERCHE", "SCIENTIFIQUE", "RÉPUBLIQUE DU KÉRANDA"]):
        d.t(95, H - 44 - i * 7.5, ln, "SansB", 5.8)
    for i, ln in enumerate(["01 BP 4521 Sakaro", "Tél. : +000 21 30 00 00", "contact.okec@kd.example", "www.okec-examens.example"]):
        d.t(W - 40, H - 44 - i * 8, ln, "Sans", 6.2, align="r")
    c.setStrokeColor(rgba("#7A5A10")); c.setLineWidth(.8); c.line(40, H - 92, W - 40, H - 92)
    d.t(W / 2, H - 118, "OFFICE KÉRANDAIS DES EXAMENS ET CONCOURS", "SansB", 12.5, align="c")
    d.t(W / 2 - 40, H - 160, f"N° {p['num2']}", "Chorus", 18, "#1B2A8A", "r", key="numero")
    d.t(W / 2 - 38, H - 160, f"/{str(p['annee'])[2:]}-OKEC/DEC/MESRS/SEL/SEMC", "Sans", 8)
    qr_block(d, W - 92, H - 185, 52, f"OKEC|{p['num2']}|{p['matricule']}|{p['nom_complet']}")
    d.t(W / 2, H - 205, "A T T E S T A T I O N   D E   S U C C È S", "PoppinsM", 13, "#5A4A20", "c")
    y = H - 240
    d.t(55, y, "Le Directeur de l'Office des Examens et Concours, soussigné, atteste que", "Poppins", 8.5); y -= 24
    rows = [("M./Mme", p["nom_complet"], "nom"), ("Date et lieu de naissance", f"{date_fr(p['naiss'])} à {p['lieu']}", "naiss"),
            ("Nationalité", "Kérandaise", None), ("Numéro d'inscription", p["matricule"], "matricule")]
    for lab, val, k in rows:
        d.t(55, y, lab, "PoppinsL", 8, "#6B5A30"); d.t(190, y, ":", "Poppins", 8)
        d.t(200, y, val, "PoppinsM", 8.5, "#111111", key=k); y -= 19
    y -= 4
    d.t(55, y, "a subi avec succès les épreuves de l'examen national de", "PoppinsL", 8.5, "#6B5A30"); y -= 26
    d.t(W / 2, y, "LICENCE PROFESSIONNELLE (BAC + 3)", "PoppinsM", 13.5, "#5A4A20", "c"); y -= 28
    rows = [("Domaine", p["domaine"].title(), "domaine"), ("Mention", p["mention_dip"].title(), "mention_dip"),
            ("Spécialité", p["specialite"], "specialite"), ("Session", str(p["annee"]), "session"),
            ("Moyenne", p["note_s"] + "/20", "note"), ("Appréciation", p["mention"].title(), "mention"),
            ("Établissement", "ÉCOLE SUPÉRIEURE DE TALIBA", None)]
    for lab, val, k in rows:
        d.t(55, y, lab, "PoppinsL", 8, "#6B5A30"); d.t(190, y, ":", "Poppins", 8)
        d.t(200, y, val, "PoppinsM", 8.2, "#111111", key=k); y -= 17
    y -= 4
    d.t(55, y, f"Arrêté n° {p['num3']}/OKEC/DEC/MESRS du {date_fr(p['delib'])}", "PoppinsL", 7.2, "#333333", key="date_delib"); y -= 18
    d.t(55, y, "En foi de quoi la présente attestation lui est délivrée pour servir et valoir ce que de droit.", "Poppins", 7.6); y -= 34
    d.t(W - 60, y, "Sakaro, le " + date_fr(p["deliv"]), "Poppins", 9, align="r", key="date_deliv"); y -= 16
    d.t(W - 60, y, "Le Directeur des Examens et Concours", "PoppinsM", 8.5, align="r")
    stamp(d, W - 160, y - 55, 36, ("OFFICE DES EXAMENS ET CONCOURS", "RÉPUBLIQUE DU KÉRANDA"), ["OKEC", "LE DIRECTEUR", "SAKARO"], rgba("#25389C", .75), rng.uniform(-25, 10), rng.randint(0, 9999))
    signature(d, W - 150, y - 60, 90, 26, rgba("#13207A", .9), rng.randint(0, 9999), 1.1)
    d.t(W - 60, y - 105, "Dr Kouassi Félicien GBÉNOU", "PoppinsM", 8.5, align="r")
    qr_block(d, 55, 70, 50, f"OKEC-VERIF|{p['matricule']}")
    d.t(55, 50, "Toutes ratures, surcharges ou photocopies non certifiées annulent la validité de cette attestation.", "PoppinsL", 6)
    d.save(); return d


# ---------------------------------------------------------------- m04 diplôme d'État à cases (paysage, rouge)
def m04(path, p, rng):
    W, H = LW, LH; d = Doc(path, W, H, "Diplome d'Etat"); c = d.c
    bg(c, W, H, "#FFFFFF")
    microtext_fill(c, 30, 30, W - 30, H - 30, "DIPLOME D ETAT KERANDA", rgba("#C0182A", .035), 3, 4.6)
    for k, R in enumerate([140, 100]): rosette(c, W / 2, H / 2, R, rgba("#2B3F9E", .08), 27 + 4 * k, .3)
    c.setStrokeColor(rgba("#C0182A")); c.setLineWidth(5); c.rect(24, 24, W - 48, H - 48)
    c.setStrokeColor(rgba("#2B3F9E")); c.setLineWidth(1.5); c.rect(31, 31, W - 62, H - 62)
    c.setStrokeColor(rgba("#C0182A")); c.setLineWidth(.6); c.rect(35, 35, W - 70, H - 70)
    # drapeau fictif
    fx, fy = 60, H - 108
    for i, col in enumerate(["#1E7A3A", "#F2C230", "#2B3F9E"]):
        c.setFillColor(rgba(col)); c.rect(fx, fy + i * 13, 64, 13, stroke=0, fill=1)
    c.setFillColor(rgba("#FFFFFF")); c.drawPath(star(c, fx + 14, fy + 32, 7, 3), stroke=0, fill=1)
    d.regions.append(dict(kind="logo", key="logo", bbox=(fx, fy, fx + 64, fy + 39)))
    emblem(d, W - 90, H - 85, 30, "JUSTICE  PAIX  TRAVAIL", "KÉRANDA", rgba("#8A6D1F"), rgba("#F2C230"), "epi", "#FFF7D6")
    d.t(W / 2, H - 62, "RÉPUBLIQUE DU KÉRANDA", "SerifB", 12, align="c")
    d.t(W / 2, H - 75, "MINISTÈRE DE L'ENSEIGNEMENT PRIMAIRE, SECONDAIRE ET TECHNIQUE", "SerifB", 8.5, align="c")
    d.t(W / 2, H - 100, "DIPLÔME D'ÉTAT", "CardoB", 22, "#111111", "c")
    d.t(W / 2, H - 112, "D'ÉTUDES SECONDAIRES DU CYCLE LONG", "SerifB", 8, align="c")
    txt = ("NOUS, SOUSSIGNÉS, MEMBRES DU JURY DE L'EXAMEN D'ÉTAT DE FIN D'ÉTUDES SECONDAIRES DU CYCLE LONG, INSTITUÉ PAR "
           "L'ORDONNANCE N° 89-173 DU 7 JUILLET 1989 ; VU LA LOI-CADRE N° 14/004 DE L'ENSEIGNEMENT NATIONAL ; VU LES RÉSULTATS "
           "DE LA SESSION ; ATTESTONS QUE")
    y = H - 135
    for ln in wrap(txt, "Serif", 7.2, W - 140): d.t(70, y, ln, "Serif", 7.2); y -= 9
    y -= 10
    c.setStrokeColor(rgba("#111111")); c.setLineWidth(.6)
    for i, lab in enumerate(["LE NOMMÉ", "LA NOMMÉE"]):
        c.rect(70, y - i * 13 - 1, 8, 8, stroke=1, fill=0); d.t(84, y - i * 13, lab, "Serif", 7.5)
    xo = 70 if p["sexe"] == "M" else 70
    d.t(xo + 1, y - (0 if p["sexe"] == "M" else 13), "X", "SansB", 8, "#1B2A8A")
    dotted(c, 150, y, W - 200); d.t(156, y + 1, p["nom_complet"].upper(), "Mono", 10, "#1B2A8A", key="nom")
    y -= 30
    d.t(70, y, "NÉ(E) À", "Serif", 7.5); dotted(c, 105, y, 280); d.t(110, y + 1, p["lieu"].upper(), "Mono", 9.5, "#1B2A8A", key="lieu")
    d.t(300, y, "LE", "Serif", 7.5)
    dd = p["naiss"].strftime("%d%m%Y"); xs = 318
    for i, ch in enumerate(dd):
        c.rect(xs + i * 13 + (6 if i >= 2 else 0) + (6 if i >= 4 else 0), y - 3, 12, 12, stroke=1, fill=0)
    x_ = xs
    for i, ch in enumerate(dd):
        xx = xs + i * 13 + (6 if i >= 2 else 0) + (6 if i >= 4 else 0)
        d.t(xx + 6, y, ch, "Mono", 9, "#1B2A8A", "c")
    d.regions.append(dict(kind="text", key="naiss", bbox=(xs, y - 3, xs + 8 * 13 + 12, y + 9), text=dd, font="Mono", size=9, color="#1B2A8A", align="l", anchor=(xs, y), boxed=True))
    y -= 22
    pct = rng.randint(50, 82)
    d.t(70, y, f"A PARTICIPÉ À LA SESSION {p['annee']} DE L'EXAMEN D'ÉTAT ET A OBTENU", "Serif", 7.5)
    for i, ch in enumerate(f"{pct:02d}"):
        c.rect(372 + i * 13, y - 3, 12, 12, stroke=1, fill=0); d.t(378 + i * 13, y, ch, "Mono", 9, "#1B2A8A", "c")
    d.regions.append(dict(kind="text", key="note", bbox=(372, y - 3, 398, y + 9), text=f"{pct:02d}", font="Mono", size=9, color="#1B2A8A", align="l", anchor=(372, y), boxed=True))
    d.t(402, y, "%", "Serif", 8)
    words = ["CINQUANTE", "SOIXANTE", "SOIXANTE-DIX", "QUATRE-VINGT"][min(3, (pct - 50) // 10)]
    y -= 14; d.t(72, y, f"{words} POUR CENT", "Mono", 8.5, "#1B2A8A", key="note_lettres")
    y -= 16
    for ln in wrap("POUR CENT DES POINTS AUX CONDITIONS DE RÉUSSITE FIXÉES PAR L'ORDONNANCE SUSMENTIONNÉE. EN FOI DE QUOI, LUI DÉLIVRONS LE PRÉSENT DIPLÔME D'ÉTUDES SECONDAIRES DU CYCLE LONG", "Serif", 7.2, W - 140):
        d.t(70, y, ln, "Serif", 7.2); y -= 9
    y -= 6
    d.t(70, y, "DE LA SECTION", "Serif", 7.5); dotted(c, 135, y, 330); d.t(140, y + 1, p["serie"][1].upper(), "Mono", 9, "#1B2A8A", key="specialite")
    d.t(350, y, "OPTION", "Serif", 7.5); dotted(c, 385, y, 600); d.t(390, y + 1, "SÉRIE " + p["serie"][0], "Mono", 9, "#1B2A8A", key="mention_dip")
    y -= 26
    d.t(W / 2 - 60, y, "DÉLIVRÉ À SAKARO, LE", "Serif", 7.5); d.t(W / 2 + 30, y, date_fr(p["deliv"]).upper(), "Mono", 9, "#1B2A8A", key="date_deliv")
    y -= 22
    for i, lab in enumerate(["LES MEMBRES DU JURY", "L'INSPECTEUR GÉNÉRAL, PRÉSIDENT DU JURY", "LE SECRÉTAIRE GÉNÉRAL"]):
        d.t(150 + i * 200, y, lab, "Serif", 6.5, align="c")
    stamp(d, 360, y - 40, 30, ("INSPECTION GÉNÉRALE", "RÉPUBLIQUE DU KÉRANDA"), ["IG", "PRÉSIDENT", "JURY"], rgba("#2440A8", .72), rng.uniform(-20, 20), rng.randint(0, 9999))
    signature(d, 330, y - 45, 80, 22, rgba("#0B1F5C", .9), rng.randint(0, 9999), 1)
    signature(d, 520, y - 42, 80, 22, rgba("#0B1F5C", .9), rng.randint(0, 9999), 1, key="signature_sg")
    for i in range(3): signature(d, 100 + i * 25, y - 40 + i * 8, 40, 10, rgba("#1A3A9C", .8), rng.randint(0, 9999), .6, key="signature_jury")
    # timbre fiscal fictif
    c.setFillColor(rgba("#2B3F9E")); c.rect(W - 150, 92, 52, 62, stroke=0, fill=1)
    c.setStrokeColor(rgba("#FFFFFF")); c.setDash(1, 2); c.rect(W - 147, 95, 46, 56, stroke=1, fill=0); c.setDash()
    d.t(W - 124, 125, "TIMBRE", "SansB", 6, "#FFFFFF", "c"); d.t(W - 124, 117, "FISCAL", "SansB", 6, "#FFFFFF", "c")
    d.t(W - 124, 105, "500 KR", "SansB", 7, "#F2C230", "c")
    d.regions.append(dict(kind="stamp", key="timbre", bbox=(W - 150, 92, W - 98, 154)))
    d.t(W - 124, 82, "LE (LA) TITULAIRE", "Serif", 6.5, align="c")
    # cases du code
    code = p["matricule"] + p["num"][-6:]
    d.t(70, 62, "T" + str(p["annee"])[2:], "Mono", 8)
    for i, ch in enumerate(code):
        c.setStrokeColor(rgba("#111111")); c.rect(95 + i * 17, 58, 16, 14, stroke=1, fill=0)
        d.t(103 + i * 17, 62, ch, "Mono", 9, "#111111", "c")
    d.regions.append(dict(kind="text", key="numero", bbox=(95, 58, 95 + len(code) * 17, 72), text=code, font="Mono", size=9, color="#111111", align="l", anchor=(95, 62), boxed=True))
    d.t(W / 2, 44, "N.B. : Sans rature ni surcharge. Aucun duplicata de ce diplôme ne sera délivré.", "SerifI", 6.5, align="c")
    d.save(); return d


# ---------------------------------------------------------------- m05 attestation de diplôme d'école (portrait, blanc)
def m05(path, p, rng):
    W, H = PW, PH; d = Doc(path, W, H, "Attestation ENAS"); c = d.c
    bg(c, W, H, "#FDFDFB")
    microtext_fill(c, 0, 0, W, H, "ENAS ECOLE NATIONALE D ADMINISTRATION DE SAKARO", rgba("#1B4F8A", .03), 3, 5)
    for k, R in enumerate([150, 110]): rosette(c, W / 2, H / 2 - 40, R, rgba("#1B4F8A", .06), 25 + 4 * k, .3)
    d.t(50, H - 52, "Université Nationale de Sakaro", "SerifBI", 12, "#1B4F8A")
    for i, ln in enumerate(["ÉCOLE NATIONALE D'ADMINISTRATION", "ET DE MAGISTRATURE DE SAKARO", "E.N.A.S"]):
        d.t(118, H - 70 - i * 10, ln, "SansB", 7.5, align="c")
    emblem(d, W / 2 + 10, H - 75, 32, "ÉCOLE NATIONALE D'ADMINISTRATION", "ENAS SAKARO", rgba("#1B4F8A"), rgba("#C8102E"), "balance")
    d.t(W - 50, H - 55, "République du Kéranda", "Chorus", 17, "#111111", "r")
    d.t(50, H - 112, f"N° {p['num2']}", "Chorus", 15, "#1B2A8A", key="numero")
    d.t(102, H - 112, f"/{p['annee']}/UNS/ENAS/DA/SSE", "SansB", 7.5)
    d.t(W / 2, H - 165, "ATTESTATION DE DIPLÔME", "Archivo", 20, "#222222", "c")
    d.t(W / 2, H - 178, ". . . . . . . . . . . .", "SansB", 9, align="c")
    y = H - 215
    d.t(50, y, "Le Directeur de l'École Nationale d'Administration et de Magistrature de Sakaro (ENAS)", "Sans", 9.5); y -= 24
    w = d.t(50, y, "Vu le procès-verbal de délibération des résultats du contrôle continu en date du ", "SansB", 8.2)
    d.t(50 + w, y, date_fr(p["delib"]), "SansB", 8.2, key="date_delib"); y -= 26
    x = 50; x += d.t(x, y, "Atteste que ", "Sans", 9.5); x += d.t(x, y, f"{p['civ']} {p['nom_complet']}", "SansB", 9.5, key="nom")
    d.t(x, y, f", {p['ne']} le", "Sans", 9.5); y -= 15
    x = 50; x += d.t(x, y, date_fr(p["naiss"]), "Sans", 9.5, key="naiss"); x += d.t(x, y, " à ", "Sans", 9.5)
    x += d.t(x, y, p["lieu"], "Sans", 9.5, key="lieu"); d.t(x, y, ", de nationalité kérandaise, inscrit(e) sous le numéro", "Sans", 9.5); y -= 15
    x = 50; x += d.t(x, y, "matricule ", "Sans", 9.5); x += d.t(x, y, p["matricule"], "Sans", 9.5, key="matricule")
    x += d.t(x, y, " dans la Spécialité ", "Sans", 9.5); d.t(x, y, p["specialite"].title(), "SansB", 9.5, key="specialite"); y -= 15
    x = 50; x += d.t(x, y, "de la Mention ", "Sans", 9.5); x += d.t(x, y, p["mention_dip"].title(), "SansB", 9.5, key="mention_dip")
    d.t(x, y, " de cette École, a satisfait aux exigences du", "Sans", 9.5); y -= 15
    x = 50; x += d.t(x, y, "programme d'études de la Licence professionnelle de ", "Sans", 9.5)
    x += d.t(x, y, str(p["annee"] - 3) + " à " + str(p["annee"]), "Sans", 9.5, key="session"); d.t(x, y, ", avec la mention", "Sans", 9.5); y -= 15
    d.t(50, y, p["mention"].title() + ".", "SansB", 9.5, key="mention"); y -= 30
    d.t(50, y, "En foi de quoi, la présente attestation de diplôme lui est délivrée pour qu'il en", "Sans", 9.5); y -= 15
    d.t(50, y, "jouisse avec les droits et prérogatives qui y sont attachés.", "Sans", 9.5); y -= 34
    w = d.t(W / 2 + 30, y, "Fait à Sakaro, le ", "Sans", 9.5)
    d.t(W / 2 + 30 + w + 4, y, date_fr(p["deliv"], False), "Chorus", 15, "#B3121F", key="date_deliv"); y -= 40
    d.t(110, y, "Le Directeur-Adjoint,", "SansB", 9.5, align="c"); d.t(110, y - 11, "chargé des Études et Stages", "Sans", 7.5, align="c")
    d.t(W - 130, y, "Le Directeur,", "SansB", 9.5, align="c")
    stamp(d, 95, y - 60, 32, ("ÉCOLE NATIONALE D'ADMINISTRATION", "ENAS SAKARO"), ["ENAS", "DIRECTEUR", "ADJOINT"], rgba("#2440A8", .78), rng.uniform(-20, 20), rng.randint(0, 9999))
    signature(d, 100, y - 70, 85, 26, rgba("#111111", .85), rng.randint(0, 9999), 1)
    stamp(d, W - 135, y - 58, 30, ("ENAS SAKARO", "DIRECTION"), ["ENAS", "LE DIRECTEUR", "SAKARO"], rgba("#3A3A9C", .55), rng.uniform(-10, 10), rng.randint(0, 9999), shape="rect")
    signature(d, W - 165, y - 66, 80, 24, rgba("#1B2A8A", .85), rng.randint(0, 9999), 1)
    d.t(110, y - 108, "Dr Edouard AKPLOGAN", "SansB", 8.5, align="c")
    d.t(W - 130, y - 108, "Épiphane SOHOUÉ", "SansB", 8.5, align="c"); d.t(W - 130, y - 118, "Agrégé des Facultés de Droit", "SansI" if False else "Sans", 7, align="c")
    d.t(50, 72, "Remarque : Cette attestation de diplôme n'est délivrée qu'une seule fois. L'École ne délivre pas de duplicata.", "SansB", 6.8)
    d.t(50, 63, "L'original de la présente attestation de diplôme sera exigé pour le retrait du diplôme correspondant.", "Sans", 6.8)
    c.setStrokeColor(rgba("#111111")); c.setLineWidth(.8); c.line(45, 52, W - 45, 52)
    d.t(W / 2, 42, "ÉCOLE NATIONALE D'ADMINISTRATION ET DE MAGISTRATURE DE SAKARO, 03 BP 1234 SAKARO, Tél. : +000 21 36 00 00", "SansB", 5.6, align="c")
    d.save(); return d


# ---------------------------------------------------------------- m06 certificat de réussite (paysage, vert, script)
def m06(path, p, rng):
    W, H = LW, LH; d = Doc(path, W, H, "Certificat Lumen"); c = d.c
    bg(c, W, H, "#FFFFFF")
    g1, g2 = rgba("#1E6B2E"), rgba("#2E8B3E")
    for col, off in [(g1, 0), (g2, 18)]:
        c.setFillColor(col); pth = c.beginPath()
        pth.moveTo(W, H); pth.lineTo(W - 260 + off, H); pth.curveTo(W - 120, H - 60 - off, W - 60, H - 160, W, H - 230 - off); pth.close()
        c.drawPath(pth, stroke=0, fill=1)
        pth = c.beginPath(); pth.moveTo(0, 0); pth.lineTo(330 - off, 0); pth.curveTo(200, 50 + off, 80, 120, 0, 200 + off); pth.close()
        c.drawPath(pth, stroke=0, fill=1)
    c.setFillColor(rgba("#FFFFFF")); c.roundRect(40, 38, W - 80, H - 76, 6, stroke=0, fill=1)
    c.setStrokeColor(rgba("#C9A13B")); c.setLineWidth(1.6); c.roundRect(48, 46, W - 96, H - 92, 4, stroke=1, fill=0)
    c.setLineWidth(.5); c.roundRect(53, 51, W - 106, H - 102, 3, stroke=1, fill=0)
    for (xx, yy, sx, sy) in [(60, H - 60, 1, -1), (W - 60, H - 60, -1, -1), (60, 60, 1, 1), (W - 60, 60, -1, 1)]:
        c.setStrokeColor(rgba("#C9A13B")); c.setLineWidth(1)
        for k in range(4):
            pth = c.beginPath(); pth.moveTo(xx, yy + sy * (10 + k * 7))
            pth.curveTo(xx + sx * 20, yy + sy * (30 + k * 5), xx + sx * (30 + k * 8), yy + sy * 20, xx + sx * (10 + k * 7), yy)
            c.drawPath(pth, stroke=1, fill=0)
    emblem(d, 120, H - 110, 32, "INSTITUT LUMEN DE KALINDA", "SAVOIR", g1, rgba("#C9A13B"), "globe")
    d.t(W / 2, H - 120, "CERTIFICAT", "Cardo", 44, "#1E6B2E", "c")
    d.t(W / 2, H - 146, "DE RÉUSSITE ET D'EXCELLENCE", "PoppinsM", 11, "#555555", "c")
    c.setFillColor(g1); c.roundRect(W / 2 - 60, H - 182, 120, 18, 9, stroke=0, fill=1)
    d.t(W / 2, H - 177, "Décerné à", "Poppins", 10, "#FFFFFF", "c")
    d.t(W / 2, H - 245, p["nom_inverse"], "Chorus", 50, "#B8860B", "c", key="nom")
    c.setStrokeColor(rgba("#C9A13B")); c.setLineWidth(.8); c.line(W / 2 - 220, H - 258, W / 2 + 220, H - 258)
    d.t(W / 2, H - 285, f"en reconnaissance de sa réussite au programme de formation certifiante en {p['specialite'].title()},", "Crimson", 12, "#333333", "c", key="specialite")
    x0 = W / 2 - 200; y = H - 302
    x0 += d.t(x0, y, "session de ", "Crimson", 12, "#333333")
    x0 += d.t(x0, y, p["session"], "Crimson", 12, "#333333", key="session")
    x0 += d.t(x0, y, ", avec la moyenne de ", "Crimson", 12, "#333333")
    x0 += d.t(x0, y, p["note_s"] + "/20", "CrimsonB", 12, "#333333", key="note")
    d.t(x0, y, f", mention {p['mention'].title()}.", "Crimson", 12, "#333333", key="mention")
    d.t(W / 2, y - 18, "Délivré à Kalinda le " + date_fr(p["deliv"]), "CrimsonI", 11, "#333333", "c", key="date_deliv")
    gold_seal(c, W / 2, 115, 34, "EXCELLENCE", "LUMEN")
    for (xx, nm, ti, k) in [(220, "Aurélie KPOSSOU", "Directrice des Études", "signature"), (W - 220, "Bertin DAKO", "Directeur Général", "signature_dg")]:
        signature(d, xx - 40, 120, 80, 22, rgba("#111111", .9), rng.randint(0, 9999), 1, key=k)
        c.setStrokeColor(rgba("#555555")); c.setLineWidth(.6); c.line(xx - 75, 108, xx + 75, 108)
        d.t(xx, 96, nm, "PoppinsM", 9, "#222222", "c"); d.t(xx, 85, ti, "Poppins", 7.5, "#666666", "c")
    stamp(d, W - 170, 150, 30, ("INSTITUT LUMEN DE KALINDA", "DIRECTION GÉNÉRALE"), ["LUMEN", "DG", "KALINDA"], rgba("#1E6B2E", .6), rng.uniform(-20, 20), rng.randint(0, 9999))
    d.t(W - 65, 60, f"Réf. ILK-{p['annee']}-{p['num3']}", "Poppins", 7, "#777777", "r", key="numero")
    d.save(); return d


# ---------------------------------------------------------------- m07 diplôme de fin d'études secondaires (paysage, bleu canard)
def m07(path, p, rng):
    W, H = LW, LH; d = Doc(path, W, H, "Diplome Nordhaven"); c = d.c
    teal, gold = rgba("#14454F"), rgba("#B8954A")
    bg(c, W, H, "#14454F")
    c.setFillColor(rgba("#F8F3E6")); c.rect(28, 28, W - 56, H - 56, stroke=0, fill=1)
    microtext_fill(c, 28, 28, W - 28, H - 28, "ACADEMIE DE NORDHAVEN", rgba("#14454F", .03), 3, 5)
    c.setStrokeColor(gold); c.setLineWidth(1.2); c.rect(40, 40, W - 80, H - 80); c.setLineWidth(.4); c.rect(45, 45, W - 90, H - 90)
    for xx, yy in [(40, 40), (W - 40, 40), (40, H - 40), (W - 40, H - 40)]:
        c.setFillColor(gold); c.drawPath(star(c, xx, yy, 10, 3, 4, 45), stroke=0, fill=1)
    # soleil
    c.setStrokeColor(gold); c.setLineWidth(.7)
    for i in range(23):
        a = math.radians(15 + i * 150 / 22); c.line(W / 2 + 14 * math.cos(a), H - 92 + 14 * math.sin(a), W / 2 + (34 + (i % 2) * 8) * math.cos(a), H - 92 + (34 + (i % 2) * 8) * math.sin(a))
    d.regions.append(dict(kind="logo", key="logo", bbox=(W / 2 - 45, H - 95, W / 2 + 45, H - 50)))
    d.t(W / 2, H - 120, "A C A D É M I E   D E   N O R D H A V E N", "Crimson", 15, "#14454F", "c")
    d.t(W / 2, H - 148, "LE PRÉSENT DIPLÔME EST DÉCERNÉ À", "Poppins", 8, "#555555", "c")
    d.t(W / 2, H - 198, p["nom_inverse"].upper(), "Cardo", 32, "#14454F", "c", key="nom")
    d.t(W / 2, H - 232, f"{p['ne']} le {date_fr(p['naiss'])} à {p['lieu']}, pour avoir satisfait aux exigences du", "Crimson", 11.5, "#555555", "c", key="naiss")
    d.t(W / 2 + 1, H - 268, "DIPLÔME DE FIN D'ÉTUDES SECONDAIRES", "CardoB", 21, "#14454F", "c")
    d.t(W / 2, H - 292, f"Série {p['serie'][0]} ({p['serie'][1]}), mention {p['mention'].title()}", "CrimsonI", 12, "#333333", "c", key="mention")
    d.t(W / 2, H - 314, "DÉCERNÉ LE " + date_fr(p["deliv"]).upper(), "Poppins", 8, "#555555", "c", key="date_deliv")
    c.setStrokeColor(gold); c.line(W / 2 - 60, H - 325, W / 2 + 60, H - 325)
    gold_seal(c, W / 2, 125, 36, "NORDHAVEN", str(p["annee"]))
    for (xx, nm, ti, k) in [(210, "Marguerite TCHÉKPO", "PROVISEURE", "signature"), (W - 210, "David OKOUN", "INSPECTEUR D'ACADÉMIE", "signature_ia")]:
        signature(d, xx - 45, 130, 90, 24, rgba("#111111", .9), rng.randint(0, 9999), 1.1, key=k)
        c.setStrokeColor(rgba("#333333")); c.setLineWidth(.6); c.line(xx - 80, 118, xx + 80, 118)
        d.t(xx, 104, nm.upper(), "Poppins", 8, "#333333", "c"); d.t(xx, 94, ti, "Poppins", 6.5, "#777777", "c")
    stamp(d, 300, 150, 28, ("ACADÉMIE DE NORDHAVEN", "PROVISORAT"), ["AN", "PROVISEUR", str(p["annee"])], rgba("#2440A8", .55), rng.uniform(-25, 25), rng.randint(0, 9999))
    d.t(W - 60, 56, f"N° AN/{p['annee']}/{p['num3']}", "Mono", 8.5, "#14454F", "r", key="numero")
    d.save(); return d


# ---------------------------------------------------------------- m08 diplôme de licence école privée (paysage, guilloche bleu)
def m08(path, p, rng):
    W, H = LW, LH; d = Doc(path, W, H, "Diplome ESCIT"); c = d.c
    bg(c, W, H, "#FBFBF7")
    for k in range(6): guilloche_band(c, 18 + k * 3, 18 + k * 3, W - 18 - k * 3, H - 18 - k * 3, rgba(["#1B6FB0", "#36A3D9", "#1B6FB0", "#7BC67B", "#1B6FB0", "#36A3D9"][k], .7), 3, 2, 10 + k, .45)
    c.setStrokeColor(rgba("#1B6FB0")); c.setLineWidth(1); c.rect(42, 42, W - 84, H - 84)
    microtext_fill(c, 43, 43, W - 43, H - 43, "ESCIT TALIBA DIPLOME", rgba("#1B6FB0", .03), 3, 5)
    for k, R in enumerate([160, 120, 80]): rosette(c, W / 2, H / 2 - 20, R, rgba("#36A3D9", .07), 29 + 3 * k, .3)
    # logo lettres
    c.setFillColor(rgba("#1B3F8A")); c.circle(95, H - 92, 34, stroke=0, fill=1)
    c.setFillColor(rgba("#FFFFFF")); c.setFont("Archivo", 26); c.drawCentredString(95, H - 102, "ES")
    c.setFillColor(rgba("#F2C230")); c.setFont("Archivo", 9); c.drawCentredString(95, H - 116, "CIT")
    d.regions.append(dict(kind="logo", key="logo", bbox=(61, H - 126, 129, H - 58)))
    for i, ln in enumerate(["École Supérieure de Commerce, d'Informatique", "et de Technologie de Taliba", "Agrément N° 03-1248 / MESRS", "BP 4896, Tél. : +000 20 23 01 37", "www.escit-taliba.example"]):
        d.t(140, H - 66 - i * 10, ln, "SansB" if i < 2 else "Sans", 8 if i < 2 else 7)
    for i, ln in enumerate(["RÉPUBLIQUE DU KÉRANDA", "Un Peuple, Un But, Une Foi", "Ministère de l'Enseignement Supérieur", "et de la Recherche Scientifique"]):
        d.t(W - 70, H - 66 - i * 10, ln, "SansB" if i == 0 else "Sans", 8, align="r")
    d.t(W - 70, H - 114, f"N° {p['num2']}/ESCIT-DG", "SansB", 7.5, "#B3121F", "r", key="numero")
    d.t(W / 2 + 2, H - 166, "DIPLÔME DE LICENCE", "Archivo", 34, "#9AA9C8", "c")
    d.t(W / 2, H - 164, "DIPLÔME DE LICENCE", "Archivo", 34, "#1B3F8A", "c")
    y = H - 198
    d.t(W / 2, y, "Nous soussignés, École Supérieure de Commerce, d'Informatique et de Technologie (ESCIT), attestons que M./Mlle/Mme", "Sans", 9, align="c"); y -= 26
    d.t(W / 2, y, p["nom_complet"].upper(), "SerifBI", 17, "#0B1F5C", "c", key="nom"); y -= 21
    x = W / 2 - 120; x += d.t(x, y, f"{p['ne']}(e) le ", "SerifBI", 11.5, "#0B1F5C"); x += d.t(x, y, date_fr(p["naiss"], False), "SerifBI", 11.5, "#0B1F5C", key="naiss")
    x += d.t(x, y, "  à  ", "SerifBI", 11.5, "#0B1F5C"); x += d.t(x, y, p["lieu"], "SerifBI", 11.5, "#0B1F5C", key="lieu")
    x += d.t(x, y, "   N° Mle : ", "SansB", 10, "#0B1F5C"); d.t(x, y, p["matricule"], "SansB", 10, "#0B1F5C", key="matricule"); y -= 20
    d.t(W / 2, y, "a été déclaré(e) définitivement admis(e) à l'examen de fin de cycle du Diplôme de Licence Professionnelle de l'ESCIT.", "Sans", 9, align="c"); y -= 26
    for lab, val, k in [("Session de", p["session"] + ", Centre de l'ESCIT", "session"), ("Domaine", p["domaine"].title(), "domaine"),
                         ("Spécialité", p["specialite"].title(), "specialite"), ("Mention", p["mention"].title(), "mention")]:
        w = d.t(130, y, lab + " : ", "SansB", 10, "#1B3F8A"); d.t(130 + w, y, val, "SansB" if k == "mention" else "Sans", 10, "#C0182A" if k == "mention" else "#111111", key=k)
        c.setStrokeColor(rgba("#1B3F8A")); c.setLineWidth(.4); c.line(130, y - 2, 130 + w - 4, y - 2); y -= 17
    d.t(W / 2, y - 4, "En foi de quoi la présente attestation lui est délivrée pour servir et valoir ce que de droit.", "Sans", 9, align="c")
    d.t(W - 80, y - 22, "Taliba, le " + date_fr(p["deliv"], False), "SerifBI", 10, "#111111", "r", key="date_deliv")
    d.t(W - 150, y - 36, "Le Président-Fondateur", "SansB", 9.5, "#1B3F8A", "c")
    c.setFillColor(rgba("#F2B705"))
    pth = c.beginPath()
    for i in range(36):
        a = math.radians(i * 10); rr = 40 if i % 2 == 0 else 22
        (pth.moveTo if i == 0 else pth.lineTo)(W / 2 - 40 + rr * math.cos(a), 105 + rr * math.sin(a))
    pth.close(); c.drawPath(pth, stroke=0, fill=1)
    c.setFillColor(rgba("#F7D354")); c.circle(W / 2 - 40, 105, 18, stroke=0, fill=1)
    stamp(d, W - 180, 100, 33, ("ÉCOLE SUPÉRIEURE ESCIT", "TALIBA  KÉRANDA"), ["ESCIT", "LE PRÉSIDENT", "FONDATEUR"], rgba("#1B3F8A", .75), rng.uniform(-20, 20), rng.randint(0, 9999))
    signature(d, W - 175, 92, 95, 28, rgba("#111111", .9), rng.randint(0, 9999), 1.1)
    d.t(W - 150, 56, "Dr Sékou Diakité KAMARA", "SerifBI", 9.5, align="c")
    d.t(W / 2, 50, "NB : La présente attestation ne doit être en aucun cas photocopiée sans certification.", "SansB", 6.2, "#C0182A", "c")
    d.save(); return d


# ---------------------------------------------------------------- m09 attestation de réussite (portrait, institut polytechnique)
def m09(path, p, rng):
    W, H = PW, PH; d = Doc(path, W, H, "Attestation IPM"); c = d.c
    bg(c, W, H, "#FFFFFF")
    c.setFillColor(rgba("#BFE3F5", .35)); c.circle(W / 2 + 20, H / 2 - 20, 150, stroke=0, fill=1)
    c.setFillColor(rgba("#A6D4EE", .35)); c.setFont("Archivo", 120); c.drawCentredString(W / 2 + 20, H / 2 - 60, "IPM")
    c.setFillColor(rgba("#1B6FB0")); c.circle(78, H - 75, 30, stroke=0, fill=1)
    c.setFillColor(rgba("#F2C230")); c.setFont("Archivo", 20); c.drawCentredString(78, H - 82, "IPM")
    d.regions.append(dict(kind="logo", key="logo", bbox=(48, H - 105, 108, H - 45)))
    d.t(78, H - 118, "Le savoir au service de tous", "SerifI", 5.5, "#1B6FB0", "c")
    c.setFillColor(rgba("#DCEFFA")); c.rect(125, H - 115, W - 165, 70, stroke=0, fill=1)
    c.setStrokeColor(rgba("#1B6FB0")); c.setLineWidth(.6); c.rect(125, H - 115, W - 165, 70, stroke=1, fill=0)
    for i, (ln, f, s, col) in enumerate([("INSTITUT POLYTECHNIQUE ET DE COMMERCE DE MBARA (IPM)", "SerifB", 9, "#B3121F"),
                                         ("Agréé par l'État, Arrêté N° 0417/MES/CAB du 23/11/2015", "SerifI", 6.8, "#B3121F"),
                                         ("DIRECTION GÉNÉRALE", "SerifB", 7.5, "#111111"),
                                         ("DIRECTION DES AFFAIRES ACADÉMIQUES", "SerifB", 7.5, "#111111"),
                                         ("SERVICE DE LA SCOLARITÉ ET DES EXAMENS", "SerifB", 7.5, "#111111"),
                                         ("Siège : 14, Avenue des Flamboyants, Mbara. Tél. : +000 06 000 00 00", "Serif", 6, "#B3121F")]):
        d.t(125 + (W - 165) / 2, H - 56 - i * 10, ln, f, s, col, "c")
    c.setStrokeColor(rgba("#C0182A")); c.setLineWidth(2); c.line(45, H - 130, W - 45, H - 130)
    d.t(50, H - 150, f"N° {p['num3'][:5]}", "Mono", 10, "#1B2A8A", key="numero")
    d.t(115, H - 150, f"/{p['annee']}/IPM/DG/DAAC/SSE", "SerifB", 7.5)
    d.t(W / 2, H - 195, "ATTESTATION DE", "SansB", 17, "#C0182A", "c"); d.t(W / 2, H - 215, "RÉUSSITE", "SansB", 17, "#C0182A", "c")
    y = H - 250
    for ln in wrap("Je soussigné, Professeur Jean-Mathurin NZÉKOU, Directeur Général de l'Institut Polytechnique et de Commerce de Mbara (IPM) ;", "Serif", 9, W - 110):
        d.t(55, y, ln, "Serif", 9); y -= 13
    y -= 6; d.t(55, y, "Vu le procès-verbal de la soutenance ;", "Serif", 9); y -= 19
    x = 55; x += d.t(x, y, "Vu les procès-verbaux des jurys attestant que ", "Serif", 9)
    d.t(x, y, f"{p['civ']} {p['nom_complet']}", "SerifB", 9, "#C0182A", key="nom"); y -= 19
    x = 55; x += d.t(x, y, f"{p['ne'].capitalize()}(e) le : ", "Serif", 9); x += d.t(x, y, date_fr(p["naiss"]), "SerifI", 9, "#C0182A", key="naiss")
    x += d.t(x, y, " à ", "SerifI", 9, "#C0182A"); d.t(x, y, p["lieu"], "SerifI", 9, "#C0182A", key="lieu"); y -= 19
    for ln in ["a satisfait au contrôle des connaissances et aux stages prévus par les textes réglementaires à l'issue de la",
               f"session ordinaire de l'année {p['annee'] - 1}-{p['annee']}."]:
        d.t(55, y, ln, "Serif", 9, key="session" if "session" in ln else None); y -= 13
    y -= 6; d.t(55, y, "Certifie que le Diplôme de Licence Professionnelle lui a été décerné.", "Serif", 9); y -= 22
    for lab, val, k in [("Parcours", p["mention_dip"].title(), "mention_dip"), ("Option", p["specialite"].title(), "specialite"), ("Mention", p["mention"].title(), "mention")]:
        w = d.t(55, y, lab + " : ", "Serif", 9); d.t(55 + w, y, val, "SerifI", 9, "#C0182A" if k == "mention" else "#111111", key=k); y -= 20
    y -= 4; d.t(55, y, "En foi de quoi, la présente attestation lui est délivrée pour servir et valoir ce que de droit./-", "Serif", 9); y -= 50
    w = d.t(W - 175, y, "Fait à Mbara, le ", "Serif", 8.5)
    d.t(W - 175 + w, y, date_fr(p["deliv"]).upper(), "SerifB", 8.5, "#1B2A8A", key="date_deliv"); y -= 20
    d.t(W - 120, y, "Le Directeur Général,", "SerifB", 9, "#1B6FB0", "c")
    stamp(d, W - 125, y - 48, 27, ("INSTITUT POLYTECHNIQUE", "MBARA"), ["IPM", "Le Directeur", "Général"], rgba("#1B3F8A", .75), rng.uniform(-15, 15), rng.randint(0, 9999))
    signature(d, W - 160, y - 52, 75, 22, rgba("#1B2A8A", .85), rng.randint(0, 9999), 1)
    d.t(W - 120, y - 92, "Pr HDR Jean-Mathurin NZÉKOU", "SerifB", 8, "#1B6FB0", "c")
    d.save(); return d


# ---------------------------------------------------------------- m10 attestation de succès au baccalauréat (paysage, bandes pastel, photo)
def m10(path, p, rng):
    W, H = LW, LH; d = Doc(path, W, H, "Attestation BAC OBK"); c = d.c
    cols = ["#F6D6DE", "#F8F1C8", "#D8EBD9", "#D8E6F5", "#F2E0F0", "#FBE7CF"]
    for i in range(24):
        c.setFillColor(rgba(cols[i % len(cols)])); c.rect(0, i * H / 24, W, H / 24 + 1, stroke=0, fill=1)
    microtext_fill(c, 0, 0, W, H, "OFFICE DU BACCALAUREAT DU KERANDA", rgba("#9A3B5A", .05), 3, 4.4)
    c.saveState(); c.translate(W / 2 + 60, H / 2 - 20); c.rotate(12)
    c.setFillColor(rgba("#E8C32A", .35)); c.setFont("Chorus", 150); c.drawCentredString(0, -30, "Bac"); c.restoreState()
    for k, R in enumerate([130, 90]): rosette(c, W / 2 + 40, H / 2, R, rgba("#9A3B5A", .08), 25 + 4 * k, .3)
    c.setStrokeColor(rgba("#7A2E48")); c.setLineWidth(1.5); c.rect(20, 20, W - 40, H - 40)
    c.setFillColor(rgba("#7A2E48")); c.rect(20, H - 70, W - 40, 50, stroke=0, fill=1)
    d.t(W / 2, H - 42, "RÉPUBLIQUE DU KÉRANDA  *  OFFICE DU BACCALAURÉAT", "SansB", 13, "#FFFFFF", "c")
    d.t(W / 2, H - 60, "Ministère de l'Enseignement Supérieur et de la Recherche Scientifique", "Sans", 8.5, "#FFFFFF", "c")
    emblem(d, 75, H - 120, 32, "OFFICE DU BACCALAURÉAT", "KÉRANDA", rgba("#7A2E48"), rgba("#E8C32A"), "livre")
    silhouette(c, W - 140, H - 205, 84, 104)
    d.regions.append(dict(kind="photo", key="photo", bbox=(W - 140, H - 205, W - 56, H - 101)))
    d.t(W / 2 - 20, H - 118, "ATTESTATION DE SUCCÈS", "Anton", 30, "#7A2E48", "c")
    d.t(W / 2 - 20, H - 138, "AU BACCALAURÉAT DE L'ENSEIGNEMENT DU SECOND DEGRÉ", "SansB", 9.5, "#333333", "c")
    y = H - 175
    d.t(130, y, f"N° {p['num2']}/OBK/{p['annee']}", "Mono", 10, "#B3121F", key="numero"); y -= 26
    d.t(130, y, f"Vu le procès-verbal de délibération du Jury N° {rng.randint(10, 400)} en date du", "Sans", 9.5)
    d.t(450, y, date_fr(p["delib"]), "SansB", 9.5, key="date_delib"); y -= 18
    d.t(130, y, "Les Recteurs des Universités Nationales du Kéranda soussignés, attestent que :", "Sans", 9.5); y -= 26
    for lab, val, k, f, s in [("Nom et prénoms", f"{p['civ_c']} {p['nom_complet']}", "nom", "SansB", 12),
                              ("Date et lieu de naissance", f"{date_fr(p['naiss'], False)} à {p['lieu']}", "naiss", "SansB", 10.5),
                              ("Numéro de table", p["matricule"][:6] + "-" + p["num"][-3:], "matricule", "Mono", 10.5),
                              ("a obtenu le grade de", "BACHELIER DE L'ENSEIGNEMENT DU SECOND DEGRÉ", None, "SansB", 10.5),
                              ("Série", f"{p['serie'][0]} ({p['serie'][1]})", "specialite", "SansB", 10.5),
                              ("Mention", p["mention"].title(), "mention", "SansB", 10.5),
                              ("Session", p["session"], "session", "SansB", 10.5)]:
        d.t(130, y, lab, "Sans", 9.5, "#555555"); d.t(275, y, ":", "Sans", 9.5)
        d.t(285, y, val, f, s, "#111111", key=k); y -= 19
    d.t(W - 90, 168, "Fait à Sakaro, le " + date_fr(p["deliv"]), "Sans", 9.5, align="r", key="date_deliv")
    d.t(W - 175, 150, "Le Directeur de l'Office du Baccalauréat", "SansB", 9, align="c")
    stamp(d, W - 200, 102, 34, ("OFFICE DU BACCALAURÉAT", "RÉPUBLIQUE DU KÉRANDA"), ["OBK", "LE DIRECTEUR", "SAKARO"], rgba("#25389C", .72), rng.uniform(-25, 15), rng.randint(0, 9999))
    signature(d, W - 190, 92, 92, 28, rgba("#13207A", .9), rng.randint(0, 9999), 1.1)
    d.t(W - 175, 52, "Dr Alphonse DOSSA-SILVA", "SansB", 9, align="c")
    signature(d, 150, 80, 70, 18, rgba("#13207A", .85), rng.randint(0, 9999), .9, key="signature_titulaire")
    d.t(185, 60, "Signature de l'impétrant(e)", "Sans", 7.5, align="c")
    qr_block(d, 330, 58, 46, f"OBK|{p['num2']}|{p['matricule']}")
    d.t(W / 2, 30, "Cette attestation n'est valable que jusqu'à la délivrance du diplôme. Toute rature ou surcharge l'annule.", "SansB", 6.5, "#7A2E48", "c")
    d.save(); return d


MODELES = {  # id: (fonction, type_doc, orientation)
    1: (m01, "attestation", "paysage"), 2: (m02, "diplome", "paysage"), 3: (m03, "attestation", "portrait"),
    4: (m04, "diplome", "paysage"), 5: (m05, "attestation", "portrait"), 6: (m06, "diplome", "paysage"),
    7: (m07, "diplome", "paysage"), 8: (m08, "diplome", "paysage"), 9: (m09, "attestation", "portrait"),
    10: (m10, "attestation", "paysage"),
}
