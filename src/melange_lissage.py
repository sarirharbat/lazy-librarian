from src.melange_trois import MelangeTrois
from src.item_to_item_lissage import ItemToItemLissage
from src.user_to_user_recence import UserToUserRecence
from src.contenu import Contenu


class MelangeLissage(MelangeTrois):
    """Tentative 22 : MelangeTrois avec l'item-to-item lissé."""

    def __init__(self, poids, recence=0.7, lissage=0):
        MelangeTrois.__init__(self, poids)
        self.recence = recence
        self.lissage = lissage

    def fit(self, historique):
        self.livres = ItemToItemLissage(self.recence, self.lissage)
        self.lecteurs = UserToUserRecence(self.recence)
        self.modeles = [self.livres, self.lecteurs, Contenu(300)]
        for modele in self.modeles:
            modele.fit(historique)