from src.melange_recence import MelangeRecence


class MelangeGroupes(MelangeRecence):
    """Tentative 14 : MelangeRecence avec d'autres poids pour les lecteurs qui ont 5
    emprunts ou moins."""

    def __init__(self, poids, poids_peu):
        self.poids_normaux = poids
        self.poids_peu = poids_peu

    def recommander(self, lecteur):
        if len(self.livres.historique[lecteur]) <= 5:
            self.poids = self.poids_peu
        else:
            self.poids = self.poids_normaux
        return MelangeRecence.recommander(self, lecteur)
