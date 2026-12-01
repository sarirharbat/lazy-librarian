import numpy as np
import streamlit as st
from sklearn.metrics.pairwise import cosine_similarity
from commun import preparer_page, charger_livres, charger_emprunts, carte, titre, auteur
from src.lancement import charger_emprunts as historique_par_lecteur
from src.item_to_item import ItemToItem
from src.contenu import Contenu

preparer_page("Similar books")


@st.cache_resource
def modeles():
    historique = historique_par_lecteur()
    item = ItemToItem()
    item.fit(historique)
    contenu = Contenu(300)
    contenu.fit(historique)
    return item, contenu


st.title("🔎 Similar books")
st.caption("Pick a book you liked, we find books close to it.")

livres = charger_livres()
emprunts = charger_emprunts()
populaires = emprunts["i"].value_counts().index[:200]

with st.spinner("Loading the models (first time only)…"):
    item, contenu = modeles()

recherche = st.text_input("Search a title or an author", placeholder="e.g. Fullmetal, Sattouf, nursing…")
if recherche != "":
    texte = livres["Title"] + " " + livres["Author"]
    trouves = livres[texte.str.contains(recherche, case=False, regex=False)].index[:50]
else:
    trouves = populaires

if len(trouves) == 0:
    st.warning("No book found.")
    st.stop()

choix = st.selectbox("Book", list(trouves), format_func=lambda numero: titre(numero) + (" — " + auteur(numero) if auteur(numero) != "" else ""))

gauche, droite = st.columns([1, 4])
with gauche:
    carte(choix)
with droite:
    st.subheader(titre(choix))
    st.write(auteur(choix))
    st.caption(livres.loc[choix, "Subjects"])
    st.metric("Borrows", int((emprunts["i"] == choix).sum()))


def rangee(numeros, texte):
    colonnes = st.columns(5)
    for k in range(min(5, len(numeros))):
        with colonnes[k]:
            carte(numeros[k], texte)


st.header("👥 Borrowed by the same readers")
st.caption("Item-to-item: books that readers of this book also borrowed.")
proches = item.proches.get(choix, {})
voisins = sorted([b for b in proches if b != choix], key=lambda b: -proches[b])[:10]
if len(voisins) > 0:
    rangee(voisins[:5], "")
    rangee(voisins[5:], "")
else:
    st.info("This book was never borrowed, so other readers cannot help here.")

st.header("📝 About the same topic")
st.caption("Content: closest title, author and subjects (TF-IDF).")
similarite = cosine_similarity(contenu.X[contenu.position[choix]], contenu.X).ravel()
meilleurs = [contenu.numeros[n] for n in np.argsort(-similarite) if contenu.numeros[n] != choix][:10]
rangee(meilleurs[:5], "")
rangee(meilleurs[5:], "")