import numpy as np
import cv2

def ordonner_coins(pts):
    s = pts.sum(axis=1)               # x + y
    d = np.diff(pts, axis=1).ravel()  # y - x
    return np.float32([
        pts[np.argmin(s)],   # haut-gauche : x + y le plus petit est en haut à gauche
        pts[np.argmin(d)],   # haut-droit  : y - x le plus petit est en haut à droite
        pts[np.argmax(s)],   # bas-droit   : x + y le plus grand en bas à droite
        pts[np.argmax(d)],   # bas-gauche  : y - x le plus grand en bas à gaouche
    ])

def trouver_coins(img):
    e = 800 / max(img.shape[:2])                       # facteur de réduction pour avoir un coté max de 800px en gardant la proportion
    petit = cv2.resize(img, None, fx=e, fy=e)          # copie réduite, plus rapide

    gris  = cv2.cvtColor(petit, cv2.COLOR_BGR2GRAY)    # passer l'image à niveau de gris pour bien voir les bordure
    flou  = cv2.GaussianBlur(gris, (5, 5), 0)          # enlève le bruit
    bords = cv2.Canny(flou, 30, 100)                   # détecte les bords apres une bonne compression
    bords = cv2.dilate(bords, np.ones((5, 5), np.uint8))  # referme les bords coupés

    contours, _ = cv2.findContours(bords, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    c = max(contours, key=cv2.contourArea)             # le plus grand = le document
    if cv2.contourArea(c) < 0.25 * petit.shape[0] * petit.shape[1]:
        return None                                    # trop petit : échec

    approx = cv2.approxPolyDP(c, 0.02 * cv2.arcLength(c, True), True)
    if len(approx) == 4:
        coins = approx.reshape(4, 2).astype(np.float32)  # un quadrilatère : parfait
    else:
        coins = cv2.boxPoints(cv2.minAreaRect(c))        # sinon, le rectangle qui l'entoure

    return ordonner_coins(coins / e)                   # retour à la taille réelle

def redresser(img):
    coins = trouver_coins(img)
    if coins is None:
        return img                                     # échec : on garde la photo

    l = int(max(np.linalg.norm(coins[0] - coins[1]), np.linalg.norm(coins[3] - coins[2])))
    h = int(max(np.linalg.norm(coins[0] - coins[3]), np.linalg.norm(coins[1] - coins[2])))
    dest = np.float32([[0, 0], [l, 0], [l, h], [0, h]])

    M = cv2.getPerspectiveTransform(coins, dest)       # calcul de la correction
    return cv2.warpPerspective(img, M, (l, h))         # application

def taille_fixe(doc):
    h, w = doc.shape[:2]
    if w >= h:
        taille = (640, 452)      # paysage : (largeur, hauteur)
    else:
        taille = (452, 640)      # portrait
    return cv2.resize(doc, taille, interpolation=cv2.INTER_AREA)

#Passer en couleurs Lab
#la clarté a(rouge , vert) b(bleu , jaune)
def en_lab(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)

#Retirer l'éclairage inégal
def retirer_eclairage(lab):
    for k in range(3):                                         # pour L, a et b
        fond = cv2.GaussianBlur(lab[..., k], (0, 0), 25)       # version très floue
        lab[..., k] = lab[..., k] - fond                       # on la retire
    return lab

def canonique(chemin):
    img = cv2.imread(chemin)
    doc = redresser(img)
    doc = taille_fixe(doc)
    lab = en_lab(doc)
    return retirer_eclairage(lab)
#Choisir les images de référence



def gabarit(indices):
    pile = np.stack([CANON[k] for k in indices])   # empile les images
    return np.median(pile, axis=0)                 # médiane pixel par pixel

def aligner(img, gab):
    # 1. On travaille sur la clarté L, à moitié de la taille (plus rapide)
    a = cv2.resize(img[..., 0], None, fx=0.5, fy=0.5)
    b = cv2.resize(gab[..., 0], None, fx=0.5, fy=0.5)

    # 2. Point de départ : aucune transformation
    W = np.eye(2, 3, dtype=np.float32)

    # 3. Règle d'arrêt : 60 essais au maximum, ou amélioration presque nulle
    critere = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-4)

    # 4. Recherche de la meilleure transformation
    try:
        _, W = cv2.findTransformECC(b, a, W, cv2.MOTION_AFFINE, critere, None, 5)
    except cv2.error:
        return img                    # pas de solution trouvée : on garde l'image

    # 5. Retour à la pleine taille, puis application
    W[:, 2] *= 2
    h, w = img.shape[:2]
    return cv2.warpAffine(img, W, (w, h),
                          flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                          borderMode=cv2.BORDER_REFLECT)

def gradient(lab):
    gx = cv2.Sobel(lab[..., 0], cv2.CV_32F, 1, 0)    # variation horizontale
    gy = cv2.Sobel(lab[..., 0], cv2.CV_32F, 0, 1)    # variation verticale
    force = np.sqrt(gx**2 + gy**2)                    # force du contour
    return cv2.GaussianBlur(force, (0, 0), 1.5)

N_GRILLE = 24

def moyenne_tuiles(carte, n=N_GRILLE):
    lignes = np.array_split(carte, n, axis=0)                     # 24 bandes horizontales
    return np.array([[t.mean() for t in np.array_split(b, n, axis=1)]  # 24 cases par bande
                     for b in lignes])

def carte_ecart(lab, gab):
    x = aligner(lab, gab)                          # étape 5
    d = np.abs(x - gab)                            # écart sur L, a, b
    dg = np.abs(gradient(x) - gradient(gab))       # écart des contours

    return np.stack([moyenne_tuiles(d[..., 0]),    # canal 0 : clarté
                     moyenne_tuiles(d[..., 1]),    # canal 1 : couleur a
                     moyenne_tuiles(d[..., 2]),    # canal 2 : couleur b
                     moyenne_tuiles(dg)],          # canal 3 : contours
                    axis=-1)




def resumer(z):
    v = []
    for k in range(4):                              # L, a, b, contours
        s = np.sort(z[..., k].ravel())[::-1]        # 576 scores, du plus grand au plus petit
        v += [s[0],                                 # la case la plus anormale
              s[:3].mean(),                         # moyenne des 3 plus anormales
              s[:10].mean(),                        # moyenne des 10 plus anormales
              (s > 3).mean(),                       # part des cases avec z > 3
              (s > 5).mean()]                       # part des cases avec z > 5
    return np.array(v)
