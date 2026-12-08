from src.popularity import Popularite
from src.outils import ajouter


class Reemprunts:
    """Tentative 21 (diagnostic) : repropose au lecteur ses propres livres, du plus récent
    au plus ancien, sans aucune similarité."""

    def __init__(self, recence=0.7):
        self.recence = recence

    def fit(self, historique):
        self.historique = historique
        self.populaires = Popularite()
        self.populaires.fit(historique)

    def points(self, lecteur):
        livres = self.historique[lecteur]
        points = {}
        for position in range(len(livres)):
            poids = self.recence ** (len(livres) - 1 - position)
            ajouter(points, livres[position], poids)
        return points

    def recommander(self, lecteur):
        recents = []
        for livre in reversed(self.historique[lecteur]):
            if livre not in recents:
                recents.append(livre)
        complement = [livre for livre in self.populaires.top_10 if livre not in recents]
        return (recents + complement)[:10]