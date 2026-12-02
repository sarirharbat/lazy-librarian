import random
import numpy as np
import streamlit as st
from sklearn.metrics.pairwise import cosine_similarity
from commun import preparer_page, charger_interactions, charger_modeles, carte, rangee, trier, titre_court
from src.item_to_item import ajouter

preparer_page("Match your book")

tours = 5

st.title("💘 Match your book")
st.caption("New here? Pick your favourite out of 3 books, " + str(tours) + " times, and we guess what you will love.")

emprunts = charger_interactions()
populaires = list(emprunts["i"].value_counts().index[:300])

with st.spinner("Loading the models (first time only)…"):
    item, contenu = charger_modeles()

if "choix" not in st.session_state:
    st.session_state.choix = []
    st.session_state.trio = random.sample(populaires, 3)

choix = st.session_state.choix

if len(choix) < tours:
    st.progress(len(choix) / tours, text="Round " + str(len(choix) + 1) + " of " + str(tours))
    colonnes = st.columns(3)
    for k in range(3):
        numero = st.session_state.trio[k]
        with colonnes[k]:
            carte(numero)
            if st.button("I pick this one", key="b" + str(k), width="stretch"):
                choix.append(numero)
                restants = [livre for livre in populaires if livre not in choix]
                st.session_state.trio = random.sample(restants, 3)
                st.rerun()
    st.stop()

scores = {}
meilleur_ajout = {}
raison = {}


def compter(livre, ajout, numero):
    ajouter(scores, livre, ajout)
    if livre not in meilleur_ajout:
        meilleur_ajout[livre] = 0
    if ajout > meilleur_ajout[livre]:
        meilleur_ajout[livre] = ajout
        raison[livre] = numero


for numero in choix:
    if numero in item.proches:
        proches = item.proches[numero]
        maximum = max(proches.values())
        for livre in proches:
            compter(livre, 0.5 * proches[livre] / maximum, numero)
    similarite = cosine_similarity(contenu.X[contenu.position[numero]], contenu.X)[0]
    for n in np.argsort(-similarite)[:50]:
        compter(contenu.numeros[n], 0.5 * similarite[n], numero)

meilleurs = [livre for livre in trier(scores) if livre not in choix][:5]

st.header("✨ Your matches")
st.caption("Item-to-item and content (TF-IDF), using your " + str(tours) + " picks as your history.")
rangee(meilleurs, ["Because you picked “" + titre_court(raison[livre], 40) + "”." for livre in meilleurs])

with st.expander("Your picks"):
    rangee(choix, [""] * len(choix))

if st.button("🔄 Play again"):
    del st.session_state["choix"]
    del st.session_state["trio"]
    st.rerun()
