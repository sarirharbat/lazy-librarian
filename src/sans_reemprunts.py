from src.item_to_item import ItemToItem


class SansReemprunts(ItemToItem):
    """Tentative 3 : comme ItemToItem, mais sans reproposer les livres que le lecteur a
    déjà empruntés."""

    def points(self, lecteur):
        points = ItemToItem.points(self, lecteur)
        return {livre: points[livre] for livre in points if livre not in self.historique[lecteur]}
