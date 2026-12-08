import pandas as pd
from src.lancement import charger_emprunts
from src.amplification import MelangeAmplifie

historique = charger_emprunts()
modele = MelangeAmplifie([0.45, 0.25, 0.3])
modele.fit(historique)

reglages = {
    "controle": (1, 1),
    "42": (2, 1),
    "43": (1, 2),
    "44": (2, 2),
    "45": (3, 1),
}

soumission = pd.read_csv("data/sample_submission.csv")
for numero in reglages:
    amp_livres, amp_lecteurs = reglages[numero]
    modele.livres.amplification = amp_livres
    modele.lecteurs.amplification = amp_lecteurs
    soumission["recommendation"] = [" ".join(str(livre) for livre in modele.recommander(lecteur)) for lecteur in soumission["user_id"]]
    soumission.to_csv("submissions/tentative_" + numero + ".csv", index=False)
    print("submissions/tentative_" + numero + ".csv cree")