"""Fonctions utilitaires partagées par tous les modèles."""
import pandas as pd


def ajouter(compteur, cle, valeur):
    """Ajoute valeur au compteur de clé, en partant de 0 si la clé n'existe pas encore."""
    if cle not in compteur:
        compteur[cle] = 0
    compteur[cle] = compteur[cle] + valeur


def sans_doublons(livres):
    """Renvoie la liste des livres sans doublons, en gardant l'ordre du premier emprunt."""
    uniques = []
    for livre in livres:
        if livre not in uniques:
            uniques.append(livre)
    return uniques


def classer(points, a_ajouter):
    """Trie les livres du plus de points au moins de points, puis complète avec a_ajouter
    (les livres populaires) pour qu'il y en ait toujours assez."""
    tableau = pd.DataFrame({"livre": [livre for livre in points], "points": [points[livre] for livre in points]})
    tableau = tableau.sort_values(["points", "livre"], ascending=False)
    choix = [livre for livre in tableau["livre"]]
    return choix + [livre for livre in a_ajouter if livre not in choix]
