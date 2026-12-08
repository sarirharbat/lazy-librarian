from src.item_to_item import ItemToItem
from src.user_to_user import UserToUser
from src.outils import ajouter, classer


class Melange:
    """Tentative 6 : additionne les points de l'item-to-item et du user-to-user, ramenés
    entre 0 et 1, avec un poids pour chacun."""

    def __init__(self, poids):
        self.poids = poids

    def fit(self, historique):
        self.livres = ItemToItem()
        self.livres.fit(historique)
        self.lecteurs = UserToUser()
        self.lecteurs.fit(historique)

    def recommander(self, lecteur):
        points_livres = self.livres.points(lecteur)
        points_lecteurs = self.lecteurs.points(lecteur)
        max_livres = points_livres[classer(points_livres, [])[0]]
        max_lecteurs = points_lecteurs[classer(points_lecteurs, [])[0]]

        points = {}
        for livre in points_livres:
            ajouter(points, livre, self.poids * points_livres[livre] / max_livres)
        for livre in points_lecteurs:
            ajouter(points, livre, (1 - self.poids) * points_lecteurs[livre] / max_lecteurs)
        return classer(points, self.livres.populaires.top_10)[:10]
