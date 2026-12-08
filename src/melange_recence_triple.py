from src.melange_trois import MelangeTrois
from src.item_to_item_recence import ItemToItemRecence
from src.user_to_user_recence import UserToUserRecence
from src.contenu_recence import ContenuRecence


class MelangeRecenceTriple(MelangeTrois):
    """Tentative 20 : MelangeTrois avec la récence sur les trois modèles."""

    def __init__(self, poids, recence=0.7):
        MelangeTrois.__init__(self, poids)
        self.recence = recence

    def fit(self, historique):
        self.livres = ItemToItemRecence(self.recence)
        self.lecteurs = UserToUserRecence(self.recence)
        self.contenu = ContenuRecence(300, self.recence)
        self.modeles = [self.livres, self.lecteurs, self.contenu]
        for modele in self.modeles:
            modele.fit(historique)