from src.user_to_user import UserToUser, ajouter


class UserToUserRecence(UserToUser):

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