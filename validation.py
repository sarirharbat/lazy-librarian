from src.lancement import charger_emprunts
from src.melange_lissage import MelangeLissage


def preparer():
    historique = charger_emprunts()

    # on met de cote les 3 derniers emprunts de chaque lecteur
    tronque = {}
    cible = {}
    for lecteur in historique:
        livres = historique[lecteur]
        k = min(3, len(livres) - 1)
        tronque[lecteur] = livres[:-k]
        cible[lecteur] = set(livres[-k:])

    return tronque, cible


def noter(modele, tronque, cible):
    total = 0
    for lecteur in tronque:
        propositions = modele.recommander(lecteur)[:10]
        trouves = 0
        score = 0
        for rang in range(len(propositions)):
            if propositions[rang] in cible[lecteur] and propositions[rang] not in propositions[:rang]:
                trouves = trouves + 1
                score = score + trouves / (rang + 1)
        total = total + score / min(len(cible[lecteur]), 10)

    return total / len(tronque)


tronque, cible = preparer()

modele = MelangeLissage([0.5, 0.2, 0.3], 0.7, 0)
modele.fit(tronque)

for lissage in [0, 1, 3, 10]:
    modele.livres.lissage = lissage
    modele.livres.calculer()
    print("lissage", lissage, "->", round(noter(modele, tronque, cible), 5))