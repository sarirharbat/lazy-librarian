import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

livres = pd.read_csv("data/items.csv")
livres = livres.fillna("")
textes = list(livres["Title"] + " " + livres["Author"] + " " + livres["Subjects"])

modele = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
vecteurs = modele.encode(textes, batch_size=64, show_progress_bar=True, normalize_embeddings=True)

np.save("data/embeddings.npy", vecteurs.astype(np.float32))
print("embeddings :", vecteurs.shape)