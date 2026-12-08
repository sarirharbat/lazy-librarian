from src.item_to_item import ItemToItem
from src.user_to_user import UserToUser
from src.contenu import Contenu
from src.outils import ajouter, classer


class MelangeTrois:
    """Tentative 12 : mélange pondéré de l'item-to-item, du user-to-user et du contenu. Les
    points de chaque modèle sont divisés par leur maximum avant d'être additionnés."""

    def __init__(self, poids):
        self.poids = poids

    def fit(self, historique):
        self.livres = ItemToItem()
        self.modeles = [self.livres, UserToUser(), Contenu(300)]
        for modele in self.modeles:
            modele.fit(historique)

    def recommander(self, lecteur):
        points = {}
        for n in range(len(self.modeles)):
            points_modele = self.modeles[n].points(lecteur)
            if len(points_modele) > 0:
                maximum = points_modele[classer(points_modele, [])[0]]
                for livre in points_modele:
                    ajouter(points, livre, self.poids[n] * points_modele[livre] / maximum)
        return classer(points, self.livres.populaires.top_10)[:10]
