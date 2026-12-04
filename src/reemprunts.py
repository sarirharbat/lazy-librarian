from src.popularity import Popularite


class Reemprunts:

    def fit(self, historique):
        self.historique = historique
        self.populaires = Popularite()
        self.populaires.fit(historique)

    def recommander(self, lecteur):
        recents = []
        for livre in reversed(self.historique[lecteur]):
            if livre not in recents:
                recents.append(livre)
        complement = [livre for livre in self.populaires.top_10 if livre not in recents]
        return (recents + complement)[:10]