import pandas as pd
import matplotlib.pyplot as plt
import os

# lecture les emprunts 
emprunts = pd.read_csv("data/interactions.csv")

print(emprunts.head())
emprunts.info()


#bloc 1 : volume et sparsite
nb_emprunts =len(emprunts)
nb_lecteurs = emprunts['u'].nunique()
nb_livres = emprunts['i'].nunique()
nb_paires = len(emprunts[['u', 'i']].drop_duplicates())

remplissage = nb_paires / (nb_lecteurs * nb_livres) *100

print("Emprunts : ", nb_emprunts)
print("Lecteurs : ", nb_lecteurs)
print("Livres : ", nb_livres)
print("Paires lecteur-livre : ", nb_paires)
print("Remplissage : ", round (remplissage, 3), "%")



# bloc 2 : emprunt par lecteur
par_lecteur = emprunts.groupby('u').size()

print(par_lecteur.describe())

print("Lecteur a 5 emprunts ou moins : ", (par_lecteur <= 5).sum())
print("soit", round((par_lecteur <= 5).mean() * 100, 1), "%")


#bloc 3 : emprunt par livre
par_livre = emprunts.groupby('i').size()

print(par_livre.describe())

print("Livre empruntes une seule fois : ", (par_livre == 1).sum())
print("soit", round((par_livre == 1).mean() * 100, 1), "%")

print("Livre empruntes 5 fois ou moins : ", (par_livre <= 5).sum())
print("soit", round((par_livre <= 5).mean() * 100, 1), "%")
top_100 = par_livre.sort_values(ascending=False).head(100)
print("Part des emprunts captee par le top 100: ", round(top_100.sum() / nb_emprunts * 100, 1), "%")


# bloc 4 : les reemprunts
reemprunts = emprunts.duplicated(subset=['u', 'i'])

print("Lignes qui sont un reemprunt : ", reemprunts.sum())
print("soit", round(reemprunts.mean() * 100, 1), "%")

livres_differents = emprunts.groupby('u')['i'].nunique()
print("Lecteurs ayant au moins un reemprunt : ", (par_lecteur > livres_differents).sum())
print("soit", round((par_lecteur > livres_differents).mean() * 100, 1), "%")

# bloc 5 : les emprunts dans le temps

dates = pd.to_datetime(emprunts['t'], unit='s')

par_mois_detail = emprunts.groupby(dates.dt.to_period('M')).agg(
    emprunts=('u', 'size'),
    lecteurs_actifs=('u', 'nunique'),
)

print(par_mois_detail.tail(12))

os.makedirs("images", exist_ok=True)

#graphique 1 : emprunts par lecteur
plt.figure()
plt.hist(par_lecteur, bins=100)
plt.yscale("log")
plt.xlabel("Nombre d'emprunts")
plt.ylabel("Nombre de lecteurs")
plt.title("Distribution du nombre d'emprunts par lecteur")
plt.savefig("images/emprunts_par_lecteur.png", dpi=150, bbox_inches="tight")
plt.close()

#graphique 2 : emprunts par livre
plt.figure()
plt.hist(par_livre, bins=100)
plt.yscale("log")
plt.xlabel("Nombre d'emprunts")
plt.ylabel("Nombre de livres")
plt.title("Distribution du nombre d'emprunts par livre")
plt.savefig("images/emprunts_par_livre.png", dpi=150, bbox_inches="tight")
plt.close()

#graphique 3 : emprunt par mois
par_mois = dates.dt.to_period('M').value_counts().sort_index()

plt.figure()
plt.plot(par_mois.index.astype(str), par_mois.values)
plt.xticks(rotation=45)
plt.xlabel("Mois")
plt.ylabel("Nombre d'emprunts")
plt.title("Emprunts par mois")
plt.savefig("images/emprunts_par_mois.png", dpi=150, bbox_inches="tight")
plt.close()

print("3 graphiques generes dans le dossier images")