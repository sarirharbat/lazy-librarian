from src.lancement import charger_emprunts
from src.melange_recence_double import MelangeRecenceDouble


def preparer():
    historique = charger_emprunts()

    # on met de cote le dernier emprunt de chaque lecteur
    tronque = {}
    cible = {}
    for lecteur in historique:
        livres = historique[lecteur]
        tronque[lecteur] = livres[:-1]
        cible[lecteur] = livres[-1]

    return tronque, cible


def noter(modele, tronque, cible):
    total = 0
    for lecteur in tronque:
        propositions = modele.recommander(lecteur)
        score = 0
        for rang in range(len(propositions)):
            if propositions[rang] == cible[lecteur]:
                score = 1 / (rang + 1)
                break
        total = total + score

    return total / len(tronque)


tronque, cible = preparer()

modele = MelangeRecenceDouble([0.56, 0.14, 0.3])
modele.fit(tronque)

for recence in [0.2, 0.3, 0.4, 0.5]:
    modele.livres.recence = recence
    modele.lecteurs.recence = recence
    print("recence", recence, "->", round(noter(modele, tronque, cible), 5))