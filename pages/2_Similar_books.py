import numpy as np
import streamlit as st
from sklearn.metrics.pairwise import cosine_similarity
from commun import preparer_page, charger_livres, charger_interactions, charger_modeles, carte, rangee, trier, titre, auteur, nom_du_livre

preparer_page("Similar books")

st.title("🔎 Similar books")
st.caption("Pick a book you liked, we find books close to it.")

livres = charger_livres()
emprunts = charger_interactions()
populaires = emprunts["i"].value_counts().index[:200]

with st.spinner("Loading the models (first time only)…"):
    item, contenu = charger_modeles()

recherche = st.text_input("Search a title or an author", placeholder="e.g. Fullmetal, Sattouf, nursing…")
if recherche != "":
    texte = livres["Title"] + " " + livres["Author"]
    trouves = livres[texte.str.contains(recherche, case=False, regex=False)].index[:50]
else:
    trouves = populaires

if len(trouves) == 0:
    st.warning("No book found.")
    st.stop()

choix = st.selectbox("Book", list(trouves), format_func=nom_du_livre)

gauche, droite = st.columns([1, 4])
with gauche:
    carte(choix)
with droite:
    st.subheader(titre(choix))
    st.write(auteur(choix))
    st.caption(livres.loc[choix, "Subjects"])
    st.metric("Borrows", int((emprunts["i"] == choix).sum()))

st.header("👥 Borrowed by the same readers")
st.caption("Item-to-item: books that readers of this book also borrowed.")
voisins = []
if choix in item.proches:
    voisins = [livre for livre in trier(item.proches[choix]) if livre != choix][:10]
if len(voisins) > 0:
    rangee(voisins, [""] * len(voisins))
else:
    st.info("This book was never borrowed, so other readers cannot help here.")

st.header("📝 About the same topic")
st.caption("Content: closest title, author and subjects (TF-IDF).")
similarite = cosine_similarity(contenu.X[contenu.position[choix]], contenu.X)[0]
meilleurs = [contenu.numeros[n] for n in np.argsort(-similarite) if contenu.numeros[n] != choix][:10]
rangee(meilleurs, [""] * len(meilleurs))
