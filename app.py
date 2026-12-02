import datetime
import streamlit as st
from commun import preparer_page, charger_livres, charger_interactions, carte, rangee, titre, auteur

preparer_page("Home")

livres = charger_livres()
emprunts = charger_interactions()
compte = emprunts["i"].value_counts()

st.title("📖 The Lazy Librarian")
st.subheader("The librarian who already knows what you will read next.")
st.write(
    "Based on **" + format(len(emprunts), ",") + " borrows** from a university library, "
    "our model suggests to every reader the 10 books they are most likely to borrow next."
)

bouton1, bouton2 = st.columns(2)
bouton1.page_link("pages/1_My_recommendations.py", label="I am a reader: show my recommendations", icon="📚")
bouton2.page_link("pages/2_Similar_books.py", label="I liked a book: find similar books", icon="🔎")

st.divider()

colonne1, colonne2, colonne3, colonne4 = st.columns(4)
colonne1.metric("Borrows", format(len(emprunts), ","))
colonne2.metric("Books", format(len(livres), ","))
colonne3.metric("Readers", format(emprunts["u"].nunique(), ","))
reemprunts = 1 - len(emprunts.drop_duplicates(["u", "i"])) / len(emprunts)
colonne4.metric("Re-borrows", str(round(100 * reemprunts, 1)) + "%")

st.header("⚙️ How does it work?")
etape1, etape2, etape3 = st.columns(3)
with etape1:
    st.markdown("#### 👥 Readers")
    st.write("**User-to-user**: we find readers who borrowed the same books as you, and look at what else they read.")
with etape2:
    st.markdown("#### 📚 Books")
    st.write("**Item-to-item**: “people who borrowed this book also borrowed…”. Your recent borrows count more than older ones.")
with etape3:
    st.markdown("#### 📝 Content")
    st.write("**Content**: we compare titles, authors and subjects (TF-IDF) to find books about the same topic, even rarely borrowed ones.")

st.header("🏆 Most borrowed")
top = list(compte.index[:5])
rangee(top, [str(compte[livre]) + " borrows" for livre in top])

st.header("🌟 Book of the day")
candidats = list(compte.index[:300])
du_jour = candidats[datetime.date.today().toordinal() % len(candidats)]
gauche, droite = st.columns([1, 4])
with gauche:
    carte(du_jour)
with droite:
    st.subheader(titre(du_jour))
    st.write(auteur(du_jour))
    sujets = livres.loc[du_jour, "Subjects"]
    if sujets != "":
        st.caption(sujets)
