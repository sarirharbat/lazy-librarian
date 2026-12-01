import os
import pandas as pd
import streamlit as st

COULEURS = [
    ("#3B2A20", "#8C5A2B"),
    ("#1F2E2A", "#3F7A62"),
    ("#2A1F33", "#6B4A8C"),
    ("#33201F", "#9C3D36"),
    ("#1F2633", "#3D5E8C"),
]

STYLE = "<" + "style>" + """
h1, h2, h3 { font-family: Georgia, serif; }
.carte-vide {
    height: 230px; border-radius: 10px; padding: 18px;
    display: flex; flex-direction: column; justify-content: center;
    text-align: center; color: #F3EBDD; font-family: Georgia, serif;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.4); overflow: hidden;
}
.carte-vide .titre { font-size: 15px; font-weight: bold; }
.carte-vide .auteur { font-size: 12px; opacity: 0.8; margin-top: 10px; }
.raison { font-size: 13px; color: #D4A24C; }
""" + "</" + "style>"


@st.cache_data
def charger_livres():
    livres = pd.read_csv("data/items.csv").fillna("")
    return livres.set_index("i")


@st.cache_data
def charger_emprunts():
    return pd.read_csv("data/interactions.csv")


@st.cache_data
def charger_recommandations(nom):
    return pd.read_csv("recommandations/" + nom + ".csv")


def preparer_page(titre_page):
    st.set_page_config(page_title=titre_page + " · The Lazy Librarian", layout="wide")
    st.markdown(STYLE, unsafe_allow_html=True)


def titre(numero):
    return charger_livres().loc[numero, "Title"].rstrip(" /")


def titre_court(numero, longueur=60):
    texte = titre(numero)
    if len(texte) > longueur:
        texte = texte[:longueur].rsplit(" ", 1)[0] + "…"
    return texte


def auteur(numero):
    return charger_livres().loc[numero, "Author"]


def couverture(numero):
    fichier = "couvertures/" + str(numero) + ".jpg"
    if os.path.exists(fichier):
        return fichier
    return None


def carte(numero, texte_dessous=""):
    image = couverture(numero)
    if image is not None:
        st.image(image, width="stretch")
    else:
        debut, fin = COULEURS[numero % len(COULEURS)]
        st.markdown(
            '<div class="carte-vide" style="background: linear-gradient(135deg, ' + debut + ', ' + fin + ');">'
            + '<div class="titre">' + titre_court(numero) + '</div>'
            + '<div class="auteur">' + auteur(numero) + '</div></div>',
            unsafe_allow_html=True,
        )
    st.markdown("**" + titre_court(numero, 80) + "**")
    if texte_dessous != "":
        st.markdown('<div class="raison">' + texte_dessous + '</div>', unsafe_allow_html=True)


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