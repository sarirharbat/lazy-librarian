import numpy as np
import pandas as pd
from src.contenu import Contenu
from src.popularity import Popularite


class ContenuEmbeddings(Contenu):
    """Tentative 23 : contenu avec des embeddings multilingues (calculés par
    calculer_embeddings.py) à la place du TF-IDF."""

    def fit(self, historique):
        self.historique = historique
        self.populaires = Popularite()
        self.populaires.fit(historique)

        livres = pd.read_csv("data/items.csv")
        self.X = np.load("data/embeddings.npy")

        self.numeros = list(livres["i"])
        self.position = {}
        for n in range(len(self.numeros)):
            self.position[self.numeros[n]] = n