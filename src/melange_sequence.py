from src.melange_trois import MelangeTrois
from src.item_to_item_sequence import ItemToItemSequence
from src.user_to_user_recence import UserToUserRecence
from src.contenu import Contenu


class MelangeSequence(MelangeTrois):
    """Tentative 19 : MelangeTrois avec l'item-to-item séquentiel."""

    def __init__(self, poids, recence=0.7, fenetre=10):
        MelangeTrois.__init__(self, poids)
        self.recence = recence
        self.fenetre = fenetre

    def fit(self, historique):
        self.livres = ItemToItemSequence(self.recence, self.fenetre)
        self.lecteurs = UserToUserRecence(self.recence)
        self.modeles = [self.livres, self.lecteurs, Contenu(300)]
        for modele in self.modeles:
            modele.fit(historique)