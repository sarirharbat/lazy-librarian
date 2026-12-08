from src.item_to_item import ItemToItem
from src.outils import classer


class Voisins(ItemToItem):
    """Tentative 4 : comme ItemToItem, mais chaque livre ne garde que ses k voisins les
    plus proches."""

    def __init__(self, k):
        self.k = k

    def fit(self, historique):
        ItemToItem.fit(self, historique)
        for livre in self.proches:
            gardes = classer(self.proches[livre], [])[:self.k]
            self.proches[livre] = {proche: self.proches[livre][proche] for proche in gardes}
