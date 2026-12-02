import os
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


def carte(numero, texte=""):
    image = couverture(numero)
    if image != "":
        st.image(image, width="stretch")
    else:
        with st.container(height=230, border=True):
            st.markdown("**" + titre_court(numero) + "**")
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
