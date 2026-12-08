from src.melange_trois import MelangeTrois
from src.item_to_item_recence import ItemToItemRecence
from src.user_to_user_recence import UserToUserRecence
from src.contenu import Contenu


class MelangeRecenceDouble(MelangeTrois):
    """Tentatives 15 à 41 : MelangeTrois avec la récence sur l'item-to-item et sur
    le user-to-user."""

    def __init__(self, poids, recence=0.4):
        MelangeTrois.__init__(self, poids)
        self.recence = recence

    def fit(self, historique):
        self.livres = ItemToItemRecence(self.recence)
        self.lecteurs = UserToUserRecence(self.recence)
        self.modeles = [self.livres, self.lecteurs, Contenu(300)]
        for modele in self.modeles:
            modele.fit(historique)
