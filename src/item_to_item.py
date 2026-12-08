from src.popularity import Popularite
from src.outils import ajouter, sans_doublons, classer


class ItemToItem:
    """Tentative 2 : deux livres sont proches s'ils ont été empruntés par les mêmes
    lecteurs (similarité cosinus). Un lecteur reçoit les voisins des livres qu'il a
    empruntés."""

    def fit(self, historique):
        self.historique = historique
        self.populaires = Popularite()
        self.populaires.fit(historique)

        nb_lecteurs = {}
        ensemble = {}
        for lecteur in historique:
            livres = sans_doublons(historique[lecteur])
            for a in livres:
                ajouter(nb_lecteurs, a, 1)
                for b in livres:
                    ajouter(ensemble, (a, b), 1)

        self.proches = {}
        for a, b in ensemble:
            if a not in self.proches:
                self.proches[a] = {}
            self.proches[a][b] = ensemble[(a, b)] / (nb_lecteurs[a] * nb_lecteurs[b]) ** 0.5

    def points(self, lecteur):
        points = {}
        for livre in self.historique[lecteur]:
            for proche in self.proches[livre]:
                ajouter(points, proche, self.proches[livre][proche])
        return points

    def recommander(self, lecteur):
        return classer(self.points(lecteur), self.populaires.top_10)[:10]
