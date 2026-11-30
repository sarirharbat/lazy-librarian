import os
import json
import time
import urllib.request
import pandas as pd

livres = pd.read_csv("data/items.csv")
livres = livres.dropna(subset=["ISBN Valid"])
os.makedirs("couvertures", exist_ok=True)

adresses = {}
if os.path.exists("couvertures/adresses.csv"):
    tableau = pd.read_csv("couvertures/adresses.csv")
    for n in range(len(tableau)):
        adresses[tableau["livre"].values[n]] = tableau["adresse"].values[n]
else:
    livre_de_l_isbn = {}
    for n in range(len(livres)):
        for isbn in livres["ISBN Valid"].values[n].split("; "):
            livre_de_l_isbn[isbn] = livres["i"].values[n]

    isbns = list(livre_de_l_isbn)
    for debut in range(0, len(isbns), 100):
        cles = ",".join("ISBN:" + isbn for isbn in isbns[debut:debut + 100])
        url = "https://openlibrary.org/api/books?format=json&jscmd=data&bibkeys=" + cles
        try:
            reponse = json.loads(urllib.request.urlopen(url, timeout=60).read())
        except Exception:
            print("pas de réponse pour ce paquet d'ISBN, on passe au suivant")
            continue
        for cle in reponse:
            if "cover" in reponse[cle]:
                adresses[livre_de_l_isbn[cle[5:]]] = reponse[cle]["cover"]["medium"]
        print(min(debut + 100, len(isbns)), "ISBN sur", len(isbns), ":", len(adresses), "couvertures trouvées")
        time.sleep(1)

    tableau = pd.DataFrame({"livre": list(adresses), "adresse": [adresses[livre] for livre in adresses]})
    tableau.to_csv("couvertures/adresses.csv", index=False)

for livre in adresses:
    fichier = "couvertures/" + str(livre) + ".jpg"
    if not os.path.exists(fichier):
        try:
            image = urllib.request.urlopen(adresses[livre], timeout=60).read()
            open(fichier, "wb").write(image)
        except Exception:
            print("couverture du livre", livre, "pas téléchargée")
print(len(adresses), "couvertures dans le dossier couvertures")
