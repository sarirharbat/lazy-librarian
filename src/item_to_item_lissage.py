from src.item_to_item_recence import ItemToItemRecence
from src.popularity import Popularite
from src.outils import ajouter, sans_doublons


class ItemToItemLissage(ItemToItemRecence):
    """Tentative 22 : item-to-item avec un terme de lissage au dénominateur de la
    similarité, qui pénalise les rapprochements fondés sur peu de lecteurs."""

    def __init__(self, recence, lissage):
        self.recence = recence
        self.lissage = lissage

    def fit(self, historique):
        self.historique = historique
        self.populaires = Popularite()
        self.populaires.fit(historique)

        self.nb_lecteurs = {}
        self.ensemble = {}
        for lecteur in historique:
            livres = sans_doublons(historique[lecteur])
            for a in livres:
                ajouter(self.nb_lecteurs, a, 1)
                for b in livres:
                    ajouter(self.ensemble, (a, b), 1)
        self.calculer()

    def calculer(self):
        self.proches = {}
        for a, b in self.ensemble:
            if a not in self.proches:
                self.proches[a] = {}
            if a == b:
                self.proches[a][b] = 1
            else:
                racine = (self.nb_lecteurs[a] * self.nb_lecteurs[b]) ** 0.5
                self.proches[a][b] = self.ensemble[(a, b)] / (racine + self.lissage)