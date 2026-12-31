import streamlit as st
import numpy as np
import cv2
import joblib
from pathlib import Path
from fonction import redresser, taille_fixe, en_lab, retirer_eclairage, aligner, carte_ecart, resumer

DOSSIER = Path(__file__).parent          # dossier de app.py : marche en local comme en ligne

st.set_page_config(page_title="Détection de falsification", layout="wide")
st.title("Détection de falsification de diplômes")

@st.cache_resource                      # chargé une seule fois, pas à chaque clic
def charger(nom):
    return joblib.load(DOSSIER / nom)

@st.cache_resource
def charger_resnet():
    from tensorflow import keras
    from tensorflow.keras.applications import ResNet50
    base = ResNet50(weights="imagenet", include_top=False, input_shape=(224, 320, 3), pooling="avg")
    tete = keras.models.load_model(DOSSIER / "resnet_tete.keras")
    return base, tete

FICHIER_SVM = "svm_fraude_corrige.joblib"   # SVM + la normalisation oubliée dans svm_fraude.joblib
INFOS = {"SVM": "exactitude 80 %", "Random Forest": "exactitude 80 %", "ResNet50": "exactitude 53 %, peu fiable"}
SEUIL_RESNET = 0.517                    # seuil de Youden calculé sur la validation (notebook CNN)

NOMS = {
    "m01": "Attestation de Licence, UNS",
    "m02": "Diplôme, UNS",
    "m03": "Attestation de succès, OKEC",
    "m04": "Diplôme d'État",
    "m05": "Attestation, ENAS",
    "m06": "Certificat, Institut Lumen",
    "m07": "Diplôme, Académie de Nordhaven",
    "m08": "Diplôme, ESCIT",
    "m09": "Attestation, IPM",
    "m10": "Attestation du Baccalauréat, OBK",
}

def deviner_modele(img, stats):
    x = retirer_eclairage(en_lab(taille_fixe(redresser(img))))
    ecarts = {}
    for m, s in stats.items():
        g = s["gabarit"]
        xm = x if x.shape[:2] == g.shape[:2] else cv2.resize(x, (g.shape[1], g.shape[0]))
        ecarts[m] = np.abs(aligner(xm, g) - g)[..., 0].mean()   # écart moyen sur la clarté L
    return min(ecarts, key=ecarts.get)                           # le plus petit écart

@st.cache_data                          # même photo : on ne recalcule pas à chaque clic
def deviner_depuis_octets(octets):
    img = cv2.imdecode(np.frombuffer(octets, np.uint8), cv2.IMREAD_COLOR)
    return deviner_modele(img, charger(FICHIER_SVM)["stats"])

def vecteur_gabarit(img, s):
    x = retirer_eclairage(en_lab(taille_fixe(redresser(img))))   # comme canonique()
    h, w = s["gabarit"].shape[:2]
    if x.shape[:2] != (h, w):
        x = cv2.resize(x, (w, h))
    z = (carte_ecart(x, s["gabarit"]) - s["mu"]) / s["sd"]
    return resumer(z).reshape(1, -1)                              # les 20 nombres

def image_resnet(img):
    doc = redresser(img)
    if doc.shape[0] > doc.shape[1]:                               # portrait -> paysage
        doc = cv2.rotate(doc, cv2.ROTATE_90_CLOCKWISE)            # même sens que preparer_cnn
    doc = cv2.resize(doc, (320, 224), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(doc, cv2.COLOR_BGR2RGB).astype("float32")[None]   # forme (1, 224, 320, 3)

def calculer(choix, img, modele_doc):
    if choix == "SVM":
        p = charger(FICHIER_SVM)
        v = vecteur_gabarit(img, p["stats"][modele_doc])
        return float(p["svm"].decision_function(v)[0]), float(p["seuil"])

    if choix == "Random Forest":
        p = charger("rf_fraude.joblib")
        v = vecteur_gabarit(img, p["stats"][modele_doc])
        return float(p["rf"].predict_proba(v)[0, 1]), float(p["seuil"])

    from tensorflow.keras.applications.resnet50 import preprocess_input
    base, tete = charger_resnet()
    f = base.predict(preprocess_input(image_resnet(img)), verbose=0)
    return float(tete.predict(f, verbose=0)[0, 0]), SEUIL_RESNET

def bandeau(titre, detail, couleur):
    st.markdown(
        f"<div style='background:{couleur}; color:white; border-radius:12px; padding:18px 24px; text-align:center'>"
        f"<div style='font-size:42px; font-weight:800; line-height:1.2'>{titre}</div>"
        f"<div style='font-size:16px'>{detail}</div></div>",
        unsafe_allow_html=True)

# ---------- Barre de gauche : les réglages ----------
with st.sidebar:
    st.header("Réglages")
    choix = st.radio("Modèle de prédiction", list(INFOS), format_func=lambda c: f"{c} ({INFOS[c]})")
    st.caption("Exactitude mesurée sur les 60 images de test. Le SVM et le Random Forest sont les plus fiables.")
    fichier = st.file_uploader("Photo du document", type=["jpg", "jpeg", "png"])

    img, modele_doc = None, None
    if fichier is not None:
        octets = fichier.getvalue()
        img = cv2.imdecode(np.frombuffer(octets, np.uint8), cv2.IMREAD_COLOR)
        if choix != "ResNet50":                 # le ResNet n'a pas besoin du type de document
            liste = list(NOMS)
            modele_doc = st.selectbox("Type de document (détecté automatiquement)", liste,
                                      index=liste.index(deviner_depuis_octets(octets)),
                                      format_func=lambda m: NOMS[m])

# ---------- En haut : le bouton et le résultat ----------
gauche, droite = st.columns([1, 3], vertical_alignment="center")

with gauche:
    clic = st.button("Analyser", type="primary", use_container_width=True, disabled=img is None)

cle = (fichier.file_id, choix, modele_doc) if fichier is not None else None   # ce qui a été analysé
if clic:
    with droite:
        with st.spinner("Analyse en cours..."):
            st.session_state["resultat"] = (cle, *calculer(choix, img, modele_doc))

with droite:
    resultat = st.session_state.get("resultat")
    if img is None:
        bandeau("En attente", "Envoyez une photo dans la barre de gauche", "#6b7280")
    elif resultat is None or resultat[0] != cle:    # photo, modèle ou type changé depuis
        bandeau("Prêt", "Cliquez sur Analyser", "#6b7280")
    else:
        _, score, seuil = resultat
        detail = f"{choix} | score {score:.3f} | seuil {seuil:.3f}"
        if score > seuil:
            bandeau("FALSIFIÉ", detail, "#c62828")
        else:
            bandeau("AUTHENTIQUE", detail, "#2e7d32")

# ---------- En dessous : la photo ----------
if img is not None:
    st.image(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), caption="Image reçue", width=700)
