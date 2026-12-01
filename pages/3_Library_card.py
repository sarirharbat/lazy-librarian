import pandas as pd
import streamlit as st
from commun import preparer_page, charger_emprunts, charger_livres, carte, titre

preparer_page("Library card")

profils = {
    "Manga reader (#991)": 991,
    "Nursing student (#392)": 392,
    "New criminal law reader (#3089)": 3089,
    "Another reader": None,
}

emprunts = charger_emprunts()
livres = charger_livres()

st.title("🪪 Library card")
st.caption("Who you are as a reader, based on everything you borrowed.")

choix = st.selectbox("Who are you?", list(profils))
lecteur = profils[choix]
if lecteur is None:
    lecteur = st.number_input("Reader number", min_value=0, max_value=int(emprunts["u"].max()), step=1)

deja = emprunts[emprunts["u"] == lecteur]
if len(deja) == 0:
    st.warning("This reader does not exist.")
    st.stop()

# Badge
nombre = len(deja)
differents = deja["i"].nunique()
reemprunts = 1 - differents / nombre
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
    depuis = pd.to_datetime(deja["t"].min(), unit="s").strftime("%B %Y")
    st.metric("Member since", depuis)

# Subjects
st.header("🏷️ Favourite subjects")
sujets = []
for numero in deja["i"]:
    for sujet in str(livres.loc[numero, "Subjects"]).split(";"):
        sujet = sujet.split("--")[0].strip()
        if sujet != "":
            sujets.append(sujet)
if len(sujets) > 0:
    top_sujets = pd.Series(sujets).value_counts().head(5)
    etiquettes = ""
    for sujet, nombre_sujet in top_sujets.items():
        etiquettes += (
            '<span style="display:inline-block; margin:6px; padding:8px 18px; '
            'border:1px solid #D4A24C; border-radius:999px; background:#2A221C; font-size:1.05rem;">'
            + sujet + ' <span style="color:#D4A24C;">· ' + str(nombre_sujet) + '</span></span>'
        )
    st.markdown(etiquettes, unsafe_allow_html=True)
else:
    st.info("No subjects known for these books.")

# Authors
st.header("✍️ Favourite authors")
auteurs = [livres.loc[numero, "Author"] for numero in deja["i"]]
auteurs = pd.Series([a for a in auteurs if a != ""]).value_counts().head(3)
if len(auteurs) > 0:
    colonnes = st.columns(3)
    for k in range(len(auteurs)):
        colonnes[k].metric(auteurs.index[k], str(auteurs.iloc[k]) + " borrows")
else:
    st.info("No authors known for these books.")

# Last borrowed
st.header("📖 Last borrowed")
derniers = deja.sort_values("t", ascending=False).drop_duplicates("i").head(5)
colonnes = st.columns(5)
for k in range(len(derniers)):
    ligne = derniers.iloc[k]
    date = pd.to_datetime(ligne["t"], unit="s").strftime("%d %b %Y")
    with colonnes[k]:
        carte(int(ligne["i"]), date)

# Favourite book
st.header("❤️ Favourite book")
fetiche = deja["i"].value_counts().index[0]
fois = int(deja["i"].value_counts().iloc[0])
gauche, droite = st.columns([1, 4])
with gauche:
    carte(fetiche)
with droite:
    st.subheader(titre(fetiche))
    st.write("Borrowed " + str(fois) + " time" + ("s" if fois > 1 else "") + ".")