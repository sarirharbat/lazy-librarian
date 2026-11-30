import os
import pandas as pd
import streamlit as st

st.set_page_config(page_title="The Lazy Librarian", layout="wide")

livres = pd.read_csv("data/items.csv")
livres = livres.fillna("")
emprunts = pd.read_csv("data/interactions.csv")


def titre(numero):
    livre = livres[livres["i"] == numero]
    return livre["Title"].values[0].rstrip(" /")


def auteur(numero):
    livre = livres[livres["i"] == numero]
    return livre["Author"].values[0]


def couverture(numero):
    fichier = "couvertures/" + str(numero) + ".jpg"
    if os.path.exists(fichier):
        return fichier
    return "images/sans_couverture.png"


def pourquoi(raison, source):
    if raison == "deja" and source == 1:
        return "Tu l'as déjà emprunté."
    if raison == "deja":
        return "Tu l'as déjà emprunté " + str(source) + " fois."
    if raison == "livre":
        return "Souvent emprunté avec « " + titre(source) + " », que tu as emprunté."
    if raison == "contenu":
        return "Ressemble à « " + titre(source) + " », que tu as emprunté."
    if raison == "lecteurs" and source == 1:
        return "Emprunté par 1 lecteur qui a des livres en commun avec toi."
    if raison == "lecteurs":
        return "Emprunté par " + str(source) + " lecteurs qui ont des livres en commun avec toi."
    return "Un des livres les plus empruntés de la bibliothèque."


profils = {
    "Lecteur de mangas (n° 991)": 991,
    "Lecteur en soins infirmiers (n° 392)": 392,
    "Nouveau lecteur en droit pénal, 3 emprunts (n° 3089)": 3089,
}

modeles = {
    "Mélange (tentative 13)": ["melange", "0.17259", "item-to-item, user-to-user et contenu"],
    "Item-to-item (tentative 2)": ["item_to_item", "0.16373", "livres empruntés par les mêmes lecteurs"],
    "User-to-user (tentative 5)": ["user_to_user", "0.15366", "lecteurs qui empruntent les mêmes livres"],
    "Contenu (tentative 10)": ["contenu", "0.14480", "titre, auteur et sujets des livres"],
}

st.sidebar.title("The Lazy Librarian")
choix = st.sidebar.radio("Lecteur", list(profils) + ["Autre lecteur"])
if choix == "Autre lecteur":
    lecteur = st.sidebar.number_input("Numéro du lecteur", min_value=0, max_value=int(emprunts["u"].max()), step=1)
else:
    lecteur = profils[choix]
nom = st.sidebar.selectbox("Modèle", list(modeles))

recommandations = {}
for cle in modeles:
    tableau = pd.read_csv("recommandations/" + modeles[cle][0] + ".csv")
    recommandations[cle] = tableau[tableau["lecteur"] == lecteur]

deja = emprunts[emprunts["u"] == lecteur]
deja = pd.merge(deja, livres, on="i", how="left")
deja = deja.sort_values("t", ascending=False)

st.title("Lecteur n° " + str(lecteur))
nombre, differents, reemprunts = st.columns(3)
nombre.metric("Emprunts", len(deja))
differents.metric("Livres différents", deja["i"].nunique())
reemprunts.metric("Réemprunts", len(deja) - deja["i"].nunique())

onglet_recommandations, onglet_historique, onglet_comparaison = st.tabs(["Recommandations", "Déjà empruntés", "Comparer les modèles"])

with onglet_recommandations:
    st.write("Modèle utilisé : **" + nom + "**, " + modeles[nom][2] + " (score Kaggle " + modeles[nom][1] + ")")
    top = recommandations[nom]
    for debut in [0, 5]:
        colonnes = st.columns(5)
        for k in range(5):
            n = debut + k
            numero = top["livre"].values[n]
            with colonnes[k]:
                st.image(couverture(numero), width=140)
                st.write(str(n + 1) + ". **" + titre(numero) + "**")
                st.caption(auteur(numero))
                st.caption("Pourquoi : " + pourquoi(top["raison"].values[n], top["source"].values[n]))

with onglet_historique:
    historique = pd.DataFrame({
        "Date": pd.to_datetime(deja["t"], unit="s"),
        "Titre": [titre(numero) for numero in deja["i"]],
        "Auteur": deja["Author"],
        "Sujets": ["; ".join(sujets.split("; ")[:3]) for sujets in deja["Subjects"]],
    })
    st.dataframe(historique, hide_index=True)

with onglet_comparaison:
    st.write("Les 10 livres proposés par chaque modèle à ce lecteur. Un livre proposé par plusieurs modèles est un choix plus sûr.")
    compte = {}
    for cle in modeles:
        for livre in recommandations[cle]["livre"]:
            if livre not in compte:
                compte[livre] = 0
            compte[livre] = compte[livre] + 1
    noms = list(modeles)
    colonnes = st.columns(len(noms))
    for k in range(len(noms)):
        with colonnes[k]:
            st.subheader(noms[k])
            st.caption(modeles[noms[k]][2] + ", score Kaggle " + modeles[noms[k]][1])
            for livre in recommandations[noms[k]]["livre"]:
                if compte[livre] > 1:
                    st.write("**" + titre(livre) + "** (" + str(compte[livre]) + " modèles)")
                else:
                    st.write(titre(livre))
