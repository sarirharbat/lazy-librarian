import random
import numpy as np
import streamlit as st
from sklearn.metrics.pairwise import cosine_similarity
from commun import preparer_page, charger_emprunts, carte, titre_court
from src.lancement import charger_emprunts as historique_par_lecteur
from src.item_to_item import ItemToItem
from src.contenu import Contenu

preparer_page("Match your book")

TOURS = 5


@st.cache_resource
def modeles():
    historique = historique_par_lecteur()
    item = ItemToItem()
    item.fit(historique)
    contenu = Contenu(300)
    contenu.fit(historique)
    return item, contenu


st.title("💘 Match your book")
st.caption("New here? Pick your favourite out of 3 books, " + str(TOURS) + " times, and we guess what you will love.")

emprunts = charger_emprunts()
populaires = list(emprunts["i"].value_counts().index[:300])

with st.spinner("Loading the models (first time only)…"):
    item, contenu = modeles()

if "choix" not in st.session_state:
    st.session_state.choix = []
    st.session_state.trio = random.sample(populaires, 3)


def choisir(numero):
    st.session_state.choix.append(numero)
    restants = [n for n in populaires if n not in st.session_state.choix]
    st.session_state.trio = random.sample(restants, 3)


def recommencer():
    del st.session_state["choix"]
    del st.session_state["trio"]


choix = st.session_state.choix

if len(choix) < TOURS:
    st.progress(len(choix) / TOURS, text="Round " + str(len(choix) + 1) + " of " + str(TOURS))
    colonnes = st.columns(3)
    for k in range(3):
        numero = st.session_state.trio[k]
        with colonnes[k]:
            carte(numero)
            st.button("I pick this one", key="b" + str(k), on_click=choisir, args=(numero,), width="stretch")
    st.stop()

# Recommendations from the picks
scores = {}
raisons = {}
for numero in choix:
    proches = item.proches.get(numero, {})
    maximum = max(proches.values()) if len(proches) > 0 else 1
    for livre, valeur in proches.items():
        ajout = 0.5 * valeur / maximum
        scores[livre] = scores.get(livre, 0) + ajout
        if ajout > raisons.get(livre, (None, 0))[1]:
            raisons[livre] = (numero, ajout)
    similarite = cosine_similarity(contenu.X[contenu.position[numero]], contenu.X).ravel()
    for n in np.argsort(-similarite)[:50]:
        livre = contenu.numeros[n]
        ajout = 0.5 * similarite[n]
        scores[livre] = scores.get(livre, 0) + ajout
        if ajout > raisons.get(livre, (None, 0))[1]:
            raisons[livre] = (numero, ajout)

meilleurs = [livre for livre in sorted(scores, key=lambda b: -scores[b]) if livre not in choix][:5]

st.header("✨ Your matches")
st.caption("Item-to-item and content (TF-IDF), using your " + str(TOURS) + " picks as your history.")
colonnes = st.columns(5)
for k in range(len(meilleurs)):
    livre = meilleurs[k]
    with colonnes[k]:
        carte(livre, "Because you picked “" + titre_court(raisons[livre][0], 40) + "”.")

with st.expander("Your picks"):
    colonnes = st.columns(TOURS)
    for k in range(TOURS):
        with colonnes[k]:
            carte(choix[k])

st.button("🔄 Play again", on_click=recommencer)