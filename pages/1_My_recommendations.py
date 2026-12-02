import pandas as pd
import streamlit as st
from commun import preparer_page, charger_interactions, charger_recommandations, choisir_lecteur, rangee, titre, auteur, pourquoi

preparer_page("My recommendations")

modeles = {
    "Hybrid (best)": ["melange", "Blend of user-to-user, item-to-item and content. Our best Kaggle model (MAP@10 = 0.17259)."],
    "User-to-user": ["user_to_user", "Books borrowed by readers with a similar history."],
    "Item-to-item": ["item_to_item", "Books often borrowed together with the ones you read."],
    "Content (TF-IDF)": ["contenu", "Books whose title and subjects are close to the ones you read."],
}

emprunts = charger_interactions()

st.title("📚 My recommendations")
st.caption("The 10 books you are most likely to borrow next.")

lecteur = choisir_lecteur(emprunts)
deja = emprunts[emprunts["u"] == lecteur].sort_values("t", ascending=False)

nom_modele = st.radio("Model", list(modeles), horizontal=True)
fichier = modeles[nom_modele][0]
description = modeles[nom_modele][1]
recommandations = charger_recommandations(fichier)
st.info("🤖 Model: **" + nom_modele + "**. " + description)



top = recommandations[recommandations["lecteur"] == lecteur].sort_values("rang")
decouvertes = top[top["raison"] != "deja"]
relire = top[top["raison"] == "deja"]

st.header("✨ New for you")
if len(decouvertes) > 0:
    rangee(list(decouvertes["livre"]), [pourquoi(raison, source) for raison, source in zip(decouvertes["raison"], decouvertes["source"])])
else:
    st.info("For this reader, the model mostly expects re-borrows.")

if len(relire) > 0:
    st.header("🔁 Read again")
    st.caption("Many readers come back to the same books: 26.5% of all borrows are re-borrows.")
    rangee(list(relire["livre"]), [pourquoi(raison, source) for raison, source in zip(relire["raison"], relire["source"])])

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