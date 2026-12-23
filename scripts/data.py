"""Données fictives aléatoires."""
import random, datetime

NOMS = ["AKPOVI", "HOUNSA", "DEGBEY", "KOSSOU", "TOGBE", "ADJAHO", "SOSSOU", "GNONLONFOUN", "ZINSOU", "AHOUANSOU",
        "BOKO", "KPADE", "MENSAH", "OGOUBIYI", "TCHIBOZO", "YAYI", "DJOSSOU", "ASSOGBA", "HOUNGBO", "AGBOTON",
        "SALIFOU", "IMOROU", "BIO TCHANE", "OROU GANI", "SABI YERIMA", "KORA", "MAMA DJIMA", "SANNI", "AFFO", "TOKO",
        "KOUTON", "GANDAHO", "DOSSA", "VODOUNON", "ALLADAYE", "AMOUSSOU", "QUENUM", "FADONOUGBO", "LALEYE", "ODJO"]
PRENOMS_M = ["Sènan Brice", "Codjo Arnaud", "Kossi Prince", "Fiacre", "Gildas", "Rodrigue", "Mahougnon Eric", "Ulrich",
             "Abdou Rachid", "Moussa", "Ismaël", "Bienvenu", "Hervé Landry", "Romaric", "Dossou Félix", "Yannick",
             "Ibrahim", "Wilfried", "Fortuné", "Aristide"]
PRENOMS_F = ["Afiavi Grâce", "Sèna Prisca", "Mariam", "Rosine", "Hermione", "Bénédicta", "Fridaous", "Nafissatou",
             "Gisèle", "Ornella", "Yasmine", "Peace Délali", "Carmelle", "Edwige", "Josiane", "Akouavi", "Rachida",
             "Laetitia", "Faouziath", "Clarisse"]
VILLES = ["Lokossa-Nord", "Sakaro", "Doumbé", "Kalinda", "Tobassi", "Ouanga", "Mbara", "Kpéni", "Sémé-Lagune",
          "Banikoara-Est", "Talibé", "Agbanou", "Nordhaven", "Kétou-Ville", "Yorobé", "Zogbo"]
SPECIALITES = [("SCIENCES ÉCONOMIQUES ET DE GESTION", "SCIENCES ÉCONOMIQUES", "STATISTIQUE ET ÉCONOMÉTRIE"),
               ("SCIENCES ÉCONOMIQUES ET DE GESTION", "SCIENCES DE GESTION", "COMPTABILITÉ ET AUDIT"),
               ("SCIENCES ÉCONOMIQUES ET DE GESTION", "SCIENCES DE GESTION", "BANQUE, FINANCE ET ASSURANCE"),
               ("SCIENCES ET TECHNOLOGIES", "GÉNIE INFORMATIQUE", "SYSTÈMES INFORMATIQUES ET LOGICIELS"),
               ("SCIENCES ET TECHNOLOGIES", "GÉNIE INFORMATIQUE", "RÉSEAUX ET TÉLÉCOMMUNICATIONS"),
               ("SCIENCES ET TECHNOLOGIES", "GÉNIE CIVIL", "BÂTIMENT ET TRAVAUX PUBLICS"),
               ("SCIENCES DE LA SANTÉ", "SANTÉ PUBLIQUE", "ÉPIDÉMIOLOGIE"),
               ("LETTRES ET SCIENCES HUMAINES", "SOCIOLOGIE", "SOCIOLOGIE DU DÉVELOPPEMENT"),
               ("SCIENCES JURIDIQUES ET POLITIQUES", "DROIT PRIVÉ", "DROIT DES AFFAIRES"),
               ("SCIENCES AGRONOMIQUES", "PRODUCTION VÉGÉTALE", "AGROÉCONOMIE")]
SERIES_BAC = [("A1", "Lettres et Langues"), ("B", "Économie"), ("C", "Mathématiques et Physique"),
              ("D", "Biologie et Géologie"), ("G2", "Techniques Quantitatives de Gestion")]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
MOIS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def mention_from(note):
    if note >= 16: return "TRÈS BIEN"
    if note >= 14: return "BIEN"
    if note >= 12: return "ASSEZ-BIEN"
    return "PASSABLE"


def date_fr(d, long=True):
    return f"{d.day:02d} {MOIS[d.month - 1]} {d.year}" if long else d.strftime("%d/%m/%Y")


def person(rng):
    sexe = rng.choice("MF")
    prenom = rng.choice(PRENOMS_M if sexe == "M" else PRENOMS_F)
    nom = rng.choice(NOMS)
    annee_fin = rng.randint(2016, 2025)
    naiss = datetime.date(annee_fin - rng.randint(20, 27), rng.randint(1, 12), rng.randint(1, 28))
    delib = datetime.date(annee_fin, rng.choice([6, 7, 9, 10]), rng.randint(1, 28))
    deliv = delib + datetime.timedelta(days=rng.randint(20, 200))
    reg = deliv + datetime.timedelta(days=rng.randint(1, 15))
    note = round(rng.uniform(10.0, 17.5), 2)
    dom, men, spe = rng.choice(SPECIALITES)
    serie = rng.choice(SERIES_BAC)
    return dict(
        sexe=sexe, civ="Monsieur" if sexe == "M" else "Madame", civ_c="M." if sexe == "M" else "Mme",
        ne="né" if sexe == "M" else "née", inscrit="Inscrit" if sexe == "M" else "Inscrite",
        nom=nom, prenom=prenom, nom_complet=f"{nom} {prenom}", nom_inverse=f"{prenom} {nom}",
        naiss=naiss, lieu=rng.choice(VILLES), matricule=str(rng.randint(10_000_000, 29_999_999)),
        delib=delib, deliv=deliv, reg=reg, annee=annee_fin, note=note, note_s=f"{note:.2f}".replace(".", ","),
        mention=mention_from(note), domaine=dom, mention_dip=men, specialite=spe, serie=serie,
        num=f"{rng.randint(1, 9999):07d}", num2=f"{rng.randint(100, 2999):04d}", num3=str(rng.randint(100000, 999999)),
        session=f"{MOIS[delib.month - 1].capitalize()} {annee_fin}",
    )
