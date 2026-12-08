from src.item_to_item import ajouter
from src.item_to_item_recence import ItemToItemRecence
from src.user_to_user_recence import UserToUserRecence
from src.melange_trois import MelangeTrois
from src.contenu import Contenu


class ItemToItemAmplifie(ItemToItemRecence):

    def __init__(self, recence, amplification):
        self.recence = recence
        self.amplification = amplification

    def points(self, lecteur):
        livres = self.historique[lecteur]
        points = {}
        for position in range(len(livres)):
            poids = self.recence ** (len(livres) - 1 - position)
            for proche in self.proches[livres[position]]:
                similarite = self.proches[livres[position]][proche] ** self.amplification
                ajouter(points, proche, poids * similarite)
        return points


class UserToUserAmplifie(UserToUserRecence):

    def __init__(self, recence, amplification):
        self.recence = recence
        self.amplification = amplification

    def points(self, lecteur):
        points = {}
        for proche in self.proches[lecteur]:
            similarite = self.proches[lecteur][proche] ** self.amplification
            livres = self.historique[proche]
            for position in range(len(livres)):
                poids = self.recence ** (len(livres) - 1 - position)
                ajouter(points, livres[position], poids * similarite)
        return points


class MelangeAmplifie(MelangeTrois):

    def fit(self, historique):
        self.livres = ItemToItemAmplifie(0.9, 1)
        self.lecteurs = UserToUserAmplifie(0.6, 1)
        self.modeles = [self.livres, self.lecteurs, Contenu(300)]
        for modele in self.modeles:
            modele.fit(historique)