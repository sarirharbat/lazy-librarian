from src.melange_trois import MelangeTrois
from src.item_to_item_recence import ItemToItemRecence
from src.user_to_user import UserToUser
from src.contenu import Contenu


class MelangeRecence(MelangeTrois):
    """Tentative 13 : MelangeTrois avec la récence sur l'item-to-item."""

    def fit(self, historique):
        self.livres = ItemToItemRecence(0.6)
        self.modeles = [self.livres, UserToUser(), Contenu(300)]
        for modele in self.modeles:
            modele.fit(historique)
