from src.item_to_item import ajouter, sans_doublons
from src.item_to_item_recence import ItemToItemRecence
from src.popularity import Popularite


class ItemToItemSequence(ItemToItemRecence):

    def __init__(self, recence, fenetre):
        self.recence = recence
        self.fenetre = fenetre

    def fit(self, historique):
        self.historique = historique
        self.populaires = Popularite()
        self.populaires.fit(historique)

        nb_lecteurs = {}
        suite = {}
        for lecteur in historique:
            livres = historique[lecteur]
            for a in sans_doublons(livres):
                ajouter(nb_lecteurs, a, 1)

            # paires (a, b) ou b est emprunte peu apres a
            paires = set()
            for i in range(len(livres)):
                for j in range(i, min(i + self.fenetre + 1, len(livres))):
                    paires.add((livres[i], livres[j]))
            for paire in paires:
                ajouter(suite, paire, 1)

        self.proches = {}
        for a, b in suite:
            if a not in self.proches:
                self.proches[a] = {}
            self.proches[a][b] = suite[(a, b)] / (nb_lecteurs[a] * nb_lecteurs[b]) ** 0.5