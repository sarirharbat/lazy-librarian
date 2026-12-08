from src.popularity import Popularite
from src.outils import ajouter, sans_doublons, classer


class UserToUser:
    """Tentative 5 : deux lecteurs sont proches s'ils ont emprunté les mêmes livres
    (similarité cosinus). Un lecteur reçoit les livres empruntés par ses voisins."""

    def fit(self, historique):
        self.historique = historique
        self.populaires = Popularite()
        self.populaires.fit(historique)

        nb_livres = {}
        lecteurs_du_livre = {}
        for lecteur in historique:
            for livre in sans_doublons(historique[lecteur]):
                ajouter(nb_livres, lecteur, 1)
                if livre not in lecteurs_du_livre:
                    lecteurs_du_livre[livre] = []
                lecteurs_du_livre[livre].append(lecteur)

        ensemble = {}
        for livre in lecteurs_du_livre:
            for a in lecteurs_du_livre[livre]:
                for b in lecteurs_du_livre[livre]:
                    ajouter(ensemble, (a, b), 1)

        self.proches = {}
        for a, b in ensemble:
            if a not in self.proches:
                self.proches[a] = {}
            self.proches[a][b] = ensemble[(a, b)] / (nb_livres[a] * nb_livres[b]) ** 0.5

    def points(self, lecteur):
        points = {}
        for proche in self.proches[lecteur]:
            for livre in self.historique[proche]:
                ajouter(points, livre, self.proches[lecteur][proche])
        return points

    def recommander(self, lecteur):
        return classer(self.points(lecteur), self.populaires.top_10)[:10]
