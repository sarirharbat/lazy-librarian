import pandas as pd
import streamlit as st
from commun import preparer_page, charger_emprunts, charger_recommandations, carte, titre, auteur, pourquoi

preparer_page("My recommendations")

profils = {
    "Manga reader (#991)": 991,
    "Nursing student (#392)": 392,
    "New criminal law reader (#3089)": 3089,
    "Another reader": None,
}

emprunts = charger_emprunts()
recommandations = charger_recommandations("melange")

st.title("📚 My recommendations")
st.caption("The 10 books you are most likely to borrow next.")

choix = st.selectbox("Who are you?", list(profils))
lecteur = profils[choix]
if lecteur is None:
    lecteur = st.number_input("Reader number", min_value=0, max_value=int(emprunts["u"].max()), step=1)

deja = emprunts[emprunts["u"] == lecteur].sort_values("t", ascending=False)
if len(deja) == 0:
    st.warning("This reader does not exist.")
    st.stop()

colonne1, colonne2, colonne3 = st.columns(3)
colonne1.metric("Borrows", len(deja))
colonne2.metric("Different books", deja["i"].nunique())
colonne3.metric("Reader since", pd.to_datetime(deja["t"].min(), unit="s").strftime("%m/%Y"))

with st.expander("📖 My history (" + str(len(deja)) + " borrows)"):
    historique = pd.DataFrame({
        "Date": pd.to_datetime(deja["t"], unit="s").dt.strftime("%Y-%m-%d"),
        "Title": [titre(numero) for numero in deja["i"]],
        "Author": [auteur(numero) for numero in deja["i"]],
    })
    st.dataframe(historique, hide_index=True, width="stretch")

top = recommandations[recommandations["lecteur"] == lecteur].sort_values("rang")
decouvertes = top[top["raison"] != "deja"]
relire = top[top["raison"] == "deja"]


def rangee(tableau):
    lignes = list(tableau.itertuples())
    for debut in range(0, len(lignes), 5):
        colonnes = st.columns(5)
        for k in range(5):
            if debut + k < len(lignes):
                ligne = lignes[debut + k]
                with colonnes[k]:
                    carte(ligne.livre, pourquoi(ligne.raison, ligne.source))


st.header("✨ New for you")
if len(decouvertes) > 0:
    rangee(decouvertes)
else:
    st.info("For this reader, the model mostly expects re-borrows.")

if len(relire) > 0:
    st.header("🔁 Read again")
    st.caption("Many readers come back to the same books: 26.5% of all borrows are re-borrows.")
    rangee(relire)