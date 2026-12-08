from src.user_to_user import UserToUser
from src.outils import ajouter


class UserToUserRecence(UserToUser):
    """User-to-user où les emprunts récents de chaque voisin comptent plus que ses anciens."""

    def __init__(self, recence):
        self.recence = recence

    def points(self, lecteur):
        points = {}
        for proche in self.proches[lecteur]:
            livres = self.historique[proche]
            for position in range(len(livres)):
                poids = self.recence ** (len(livres) - 1 - position)
                ajouter(points, livres[position], poids * self.proches[lecteur][proche])
        return points