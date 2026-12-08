from src.item_to_item import ItemToItem
from src.outils import ajouter


class ItemToItemRecence(ItemToItem):
    """Item-to-item où les emprunts récents du lecteur comptent plus : le poids d'un
    emprunt vaut recence ** (nombre d'emprunts qui l'ont suivi)."""

    def __init__(self, recence):
        self.recence = recence

    def points(self, lecteur):
        livres = self.historique[lecteur]
        points = {}
        for position in range(len(livres)):
            poids = self.recence ** (len(livres) - 1 - position)
            for proche in self.proches[livres[position]]:
                ajouter(points, proche, poids * self.proches[livres[position]][proche])
        return points
