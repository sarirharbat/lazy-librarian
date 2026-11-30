from src.item_to_item import ItemToItem, ajouter


class ItemToItemRecence(ItemToItem):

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
