import os
import json
import time
import urllib.request
import pandas as pd

cle = open("data/cle_google.txt").read().strip()

livres = pd.read_csv("data/items.csv").dropna(subset=["ISBN Valid"]).set_index("i")
emprunts = pd.read_csv("data/interactions.csv")
populaires = []
for nom in ["melange", "user_to_user", "item_to_item", "contenu"]:
    recos = pd.read_csv("recommandations/" + nom + ".csv")
    populaires += list(recos[recos["lecteur"].isin([991, 392, 3089])]["livre"])
populaires = set(populaires)
a_chercher = []
for livre in populaires:
    if livre in livres.index and not os.path.exists("couvertures/" + str(livre) + ".jpg"):
        a_chercher.append(livre)
a_chercher = a_chercher[:800]

trouvees = 0
for n, livre in enumerate(a_chercher):
    for isbn in livres.loc[livre, "ISBN Valid"].split("; ")[:2]:
        url = "https://www.googleapis.com/books/v1/volumes?q=isbn:" + isbn + "&key=" + cle 
        try:
            reponse = json.loads(urllib.request.urlopen(url, timeout=30).read())
            adresse = reponse["items"][0]["volumeInfo"]["imageLinks"]["thumbnail"]
            image = urllib.request.urlopen(adresse.replace("http://", "https://"), timeout=30).read()
            open("couvertures/" + str(livre) + ".jpg", "wb").write(image)
            trouvees += 1
            break
        except Exception:
            pass
        time.sleep(0.5)
    print(n + 1, "livres sur", len(a_chercher), ":", trouvees, "couvertures trouvées")