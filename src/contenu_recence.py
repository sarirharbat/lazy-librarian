import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from src.contenu import Contenu


class ContenuRecence(Contenu):
    """Tentative 20 : contenu où les livres récents du lecteur comptent plus."""

    def __init__(self, nb_candidats, recence):
        self.nb_candidats = nb_candidats
        self.recence = recence

    def points(self, lecteur):
        livres = self.historique[lecteur]
        lignes = [self.position[livre] for livre in livres]
        poids = np.array([self.recence ** (len(livres) - 1 - p) for p in range(len(livres))])
        similarite = (cosine_similarity(self.X[lignes], self.X) * poids.reshape(-1, 1)).sum(axis=0)
        meilleurs = np.argsort(-similarite, kind="stable")[:self.nb_candidats]
        return {self.numeros[n]: similarite[n] for n in meilleurs if similarite[n] > 0}