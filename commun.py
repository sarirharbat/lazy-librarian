import os
import textwrap
import re
from PIL import Image, ImageDraw, ImageFont
import pandas as pd
import streamlit as st
from src.lancement import charger_emprunts
from src.item_to_item import ItemToItem
from src.contenu import Contenu

profils = {
    "Manga reader (#991)": 991,
    "Nursing student (#392)": 392,
    "New criminal law reader (#3089)": 3089,
    "Another reader": None,
}


@st.cache_data
def charger_livres():
    livres = pd.read_csv("data/items.csv").fillna("")
    return livres.set_index("i")


@st.cache_data
def charger_interactions():
    return pd.read_csv("data/interactions.csv")


@st.cache_data
def charger_recommandations(nom):
    return pd.read_csv("recommandations/" + nom + ".csv")


@st.cache_resource
def charger_modeles():
    historique = charger_emprunts()
    item = ItemToItem()
    item.fit(historique)
    contenu = Contenu(300)
    contenu.fit(historique)
    return item, contenu


def preparer_page(titre_page):
    st.set_page_config(page_title=titre_page + " · The Lazy Librarian", layout="wide")


def choisir_lecteur(emprunts):
    choix = st.selectbox("Who are you?", list(profils))
    lecteur = profils[choix]
    if lecteur is None:
        lecteur = st.number_input("Reader number", min_value=0, max_value=int(emprunts["u"].max()), step=1)
    if len(emprunts[emprunts["u"] == lecteur]) == 0:
        st.warning("This reader does not exist.")
        st.stop()
    return lecteur


def titre(numero):
    return charger_livres().loc[numero, "Title"].rstrip(" /")


def titre_court(numero, longueur=60):
    texte = titre(numero)
    if len(texte) > longueur:
        texte = texte[:longueur].rsplit(" ", 1)[0] + "…"
    return texte


def auteur(numero):
    return charger_livres().loc[numero, "Author"]


def nom_du_livre(numero):
    if auteur(numero) == "":
        return titre(numero)
    return titre(numero) + " — " + auteur(numero)


def couverture(numero):
    fichier = "couvertures/" + str(numero) + ".jpg"
    if os.path.exists(fichier) and os.path.getsize(fichier) > 100:
        return fichier
    return ""

GENRES = [
    (["manga"], [(40, 40, 48), (58, 44, 52), (36, 52, 60), (52, 50, 40)],
     (236, 226, 205), ["🐉", "🌸", "🏯", "🦊", "🎐", "🗾", "🍙", "👺"]),
    (["bandes dessinées", "bd"], [(60, 78, 96), (88, 64, 60), (54, 82, 74)],
     (242, 228, 196), ["💬", "💥", "🦸", "🎨", "🤠"]),
    (["droit", "juridique", "pénal"], [(34, 48, 72), (60, 40, 44), (44, 56, 52)],
     (230, 220, 196), ["🏛", "📜", "🔏", "🖋"]),
    (["soins", "infirm", "médecine", "santé"], [(72, 98, 86), (64, 84, 100), (90, 96, 80)],
     (228, 236, 224), ["🩺", "💊", "🫀", "🧬", "🩹"]),
    (["histoire", "mythologie"], [(96, 68, 50), (80, 72, 52), (70, 56, 64)],
     (240, 226, 200), ["🏺", "🗿", "🏰", "🗺", "⚱"]),
    (["policier", "crime", "thriller"], [(38, 38, 38), (52, 36, 36), (32, 42, 50)],
     (214, 192, 150), ["🔍", "🔪", "🕵", "🗝", "🩸"]),
    (["enfant", "jeunesse", "album"], [(168, 112, 92), (110, 132, 150), (140, 150, 100)],
     (250, 238, 222), ["🎈", "🧸", "🦁", "🚂", "🪁"]),
    (["psycholog"], [(82, 72, 104), (70, 90, 104)],
     (234, 226, 240), ["🧠", "🌀", "🪞"]),
    (["cuisine"], [(120, 80, 56), (96, 104, 64)],
     (246, 232, 212), ["🍲", "🥖", "🧀", "🍷"]),
    (["roman", "fiction"], [(92, 54, 64), (54, 66, 92), (72, 84, 64), (100, 80, 56)],
     (242, 228, 216), ["📖", "🕯", "🪶", "✉", "🌙"]),
]
MOTS = {"feuille": "🍃", "vagabond": "🎒", "mer": "🌊", "amour": "💌",
        "nuit": "🌙", "soleil": "🌞", "chat": "🐈", "chien": "🐕",
        "fleur": "🌸", "étoile": "⭐", "coeur": "💗", "mort": "💀",
        "roi": "👑", "reine": "👑", "maison": "🏠", "forêt": "🌲",
        "voyage": "🧭", "argent": "💰", "dragon": "🐉", "musique": "🎵",
        "école": "🏫", "académie": "🏫", "sang": "🩸", "rêve": "💭",
        "temps": "⏳", "guerre": "🪖", "enfant": "🧒", "femme": "👩"}

TEINTES = [(30, 70, 140), (0, 120, 130), (70, 140, 90), (190, 90, 60),
           (130, 60, 130), (200, 150, 30), (200, 80, 90), (80, 100, 180),
           (120, 130, 40), (60, 130, 170)]
def police(taille):
    try:
        return ImageFont.truetype("/System/Library/Fonts/Supplemental/Georgia.ttf", taille)
    except OSError:
        return ImageFont.load_default(size=taille)


def coller_emoji(image, emoji, x, y, taille):
    try:
        police_emoji = ImageFont.truetype("/System/Library/Fonts/Apple Color Emoji.ttc", 160)
    except OSError:
        return
    calque = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
    ImageDraw.Draw(calque).text((20, 20), emoji, font=police_emoji, embedded_color=True)
    if calque.getbbox() is None:
        return
    calque = calque.crop(calque.getbbox()).resize((taille, taille))
    image.paste(calque, (x, y), calque)

def recadrer(fichier):
    image = Image.open(fichier)
    largeur, hauteur = image.size
    if hauteur > largeur * 1.5:
        nouvelle_hauteur = int(largeur * 1.5)
        haut = (hauteur - nouvelle_hauteur) // 2
        image = image.crop((0, haut, largeur, haut + nouvelle_hauteur))
    else:
        nouvelle_largeur = int(hauteur / 1.5)
        gauche = (largeur - nouvelle_largeur) // 2
        image = image.crop((gauche, 0, gauche + nouvelle_largeur, hauteur))
    return image


@st.cache_data
def couverture_fictive(numero):
    titre_livre = titre_court(numero, 90)
    texte = (titre_livre + " " + str(charger_livres().loc[numero, "Subjects"])).lower()

    fond, encre, emoji = (74, 78, 90), (232, 226, 214), "📚"
    for mots_cles, fonds, e, emojis in GENRES:
        if any(mot in texte for mot in mots_cles):
            fond = fonds[int(numero) // 2 % len(fonds)]
            encre = e
            emoji = emojis[int(numero) // 3 % len(emojis)]
            break
    mots_du_titre = set(re.findall(r"\w+", titre_livre.lower()))
    for mot in MOTS:
        if mot in mots_du_titre or mot + "s" in mots_du_titre:
            emoji = MOTS[mot]
            break
    sombre = TEINTES[int(numero) % len(TEINTES)]    
    fond = tuple(int(c + (255 - c) * 0.8) for c in sombre)
    encre = tuple(int(c * 0.55) for c in sombre)
    image = Image.new("RGB", (300, 450), fond)
    dessin = ImageDraw.Draw(image)
    lignes = textwrap.wrap(titre_livre, 15)[:5]
    hauteur = len(lignes) * 36

    style = int(numero) % 3
    if style == 0:
        y_titre, y_image = 50, 280
    elif style == 1:
        y_titre, y_image = 185, 45
    else:
        y_titre, y_image = 370 - hauteur, 50

    coller_emoji(image, emoji, 95, y_image, 110)
    dessin.line((30, y_titre - 15, 110, y_titre - 15), fill=encre, width=2)
    for ligne in lignes:
        dessin.text((30, y_titre), ligne, fill=encre, font=police(30))
        y_titre = y_titre + 36
    dessin.text((30, 410), auteur(numero)[:28], fill=encre, font=police(18))
    return image


def carte(numero, texte=""):
    image = couverture(numero)
    if image != "":
        st.image(recadrer(image), width="stretch")    
    else:
        st.image(couverture_fictive(numero), width="stretch")
    st.markdown("**" + titre_court(numero, 80) + "**")
    st.caption(auteur(numero))
    if texte != "":
        st.caption(texte)


def rangee(livres, textes):
    for debut in range(0, len(livres), 5):
        colonnes = st.columns(5)
        for k in range(5):
            if debut + k < len(livres):
                with colonnes[k]:
                    carte(livres[debut + k], textes[debut + k])


def trier(points):
    tableau = pd.DataFrame({"livre": list(points), "points": list(points.values())})
    tableau = tableau.sort_values("points", ascending=False, kind="stable")
    return list(tableau["livre"])


def pourquoi(raison, source):
    if raison == "deja" and source == 1:
        return "You already borrowed it."
    if raison == "deja":
        return "You borrowed it " + str(source) + " times."
    if raison == "livre":
        return "Often borrowed with “" + titre_court(source, 50) + "”."
    if raison == "contenu":
        return "Similar to “" + titre_court(source, 50) + "”."
    if raison == "lecteurs":
        return "Liked by " + str(source) + " readers like you."
    return "One of the most borrowed books."
