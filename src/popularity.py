from src.outils import ajouter, classer


class Popularite:
    """Tentative 1 : propose à tout le monde les 10 livres les plus empruntés. Sert aussi
    de complément quand un autre modèle a moins de 10 livres à proposer."""

    def fit(self, historique):
        nb_emprunts = {}
        for lecteur in historique:
            for livre in historique[lecteur]:
                ajouter(nb_emprunts, livre, 1)
        self.top_10 = classer(nb_emprunts, [])[:10]

    def recommander(self, lecteur):
        return self.top_10
