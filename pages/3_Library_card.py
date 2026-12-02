import pandas as pd
import streamlit as st
from commun import preparer_page, charger_interactions, charger_livres, choisir_lecteur, carte, rangee, titre

preparer_page("Library card")

emprunts = charger_interactions()
livres = charger_livres()

st.title("🪪 Library card")
st.caption("Who you are as a reader, based on everything you borrowed.")

lecteur = choisir_lecteur(emprunts)
deja = emprunts[emprunts["u"] == lecteur]

nombre = len(deja)
reemprunts = 1 - deja["i"].nunique() / nombre
if nombre <= 5:
    badge = "🌱 Newcomer"
    phrase = "Just getting started at the library."
elif reemprunts >= 0.5:
    badge = "🔁 Loyal re-reader"
    phrase = "Keeps coming back to the same favourite books."
else:
    badge = "🧭 Explorer"
    phrase = "Always looking for something new to read."
gauche, droite = st.columns([3, 1])
with gauche:
    st.header(badge)
    st.write(phrase)
with droite:
    st.metric("Member since", pd.to_datetime(deja["t"].min(), unit="s").strftime("%B %Y"))

st.header("🏷️ Favourite subjects")
sujets = []
for numero in deja["i"]:
    for sujet in str(livres.loc[numero, "Subjects"]).split(";"):
        sujet = sujet.split("--")[0].strip()
        if sujet != "":
            sujets.append(sujet)
if len(sujets) > 0:
    top_sujets = pd.Series(sujets).value_counts().head(5)
    colonnes = st.columns(5)
    for k in range(len(top_sujets)):
        colonnes[k].badge(top_sujets.index[k] + " · " + str(top_sujets.iloc[k]), color="orange")
else:
    st.info("No subjects known for these books.")

st.header("✍️ Favourite authors")
auteurs = [livres.loc[numero, "Author"] for numero in deja["i"]]
auteurs = pd.Series([a for a in auteurs if a != ""]).value_counts().head(3)
if len(auteurs) > 0:
    colonnes = st.columns(3)
    for k in range(len(auteurs)):
        colonnes[k].metric(auteurs.index[k], str(auteurs.iloc[k]) + " borrows")
else:
    st.info("No authors known for these books.")

st.header("📖 Last borrowed")
derniers = deja.sort_values("t", ascending=False).drop_duplicates("i").head(5)
dates = [pd.to_datetime(t, unit="s").strftime("%d %b %Y") for t in derniers["t"]]
rangee(list(derniers["i"]), dates)

st.header("❤️ Favourite book")
compte = deja["i"].value_counts()
fetiche = compte.index[0]
gauche, droite = st.columns([1, 4])
with gauche:
    carte(fetiche)
with droite:
    st.subheader(titre(fetiche))
    if compte.iloc[0] > 1:
        st.write("Borrowed " + str(compte.iloc[0]) + " times.")
    else:
        st.write("Borrowed 1 time.")
