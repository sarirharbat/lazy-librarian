from src.melange_trois import MelangeTrois
from src.item_to_item_recence import ItemToItemRecence
from src.user_to_user_recence import UserToUserRecence
from src.contenu import Contenu
from src.reemprunts import Reemprunts


class MelangeQuatre(MelangeTrois):
    """Essai local : MelangeRecenceDouble avec un quatrième composant qui ne note que les
    livres déjà empruntés."""

    def __init__(self, poids, recence=0.7):
        MelangeTrois.__init__(self, poids)
        self.recence = recence

    def fit(self, historique):
        self.livres = ItemToItemRecence(self.recence)
        self.lecteurs = UserToUserRecence(self.recence)
        self.reemprunts = Reemprunts(self.recence)
        self.modeles = [self.livres, self.lecteurs, Contenu(300), self.reemprunts]
        for modele in self.modeles:
            modele.fit(historique)