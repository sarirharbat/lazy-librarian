# The Lazy Librarian

Projet Kaggle : recommander à chaque lecteur les 10 livres qu'il a le plus de chances d'emprunter ensuite.

- Equipe Kaggle : UNIL_Nestlé
- Membres : Adam Chahib (Tmax501), Mouhamed Sarira (sarirharbat), Elias Mounerat (eliassshh00)
- Score Kaggle retenu : 0.17395 (tentative 35)
- Vidéo :

## 1. Objectif

On doit prédire 10 livres par lecteur. Kaggle donne un score à chaque soumission. La baseline fait 0.15283, il faut au moins arriver à ça.

## 2. Données

- interactions.csv : les emprunts (lecteur, livre, date). Il y a 87 047 emprunts, 7 838 lecteurs et 15 109 livres.
- items.csv : les infos sur les livres (titre, auteur, sujets)
- sample_submission.csv : le format à rendre

## 3. EDA

La plupart des chiffres viennent de eda.py.

**Volume et sparsité**

- 87 047 emprunts, 7 838 lecteurs et 15 109 livres empruntés. Le catalogue (items.csv) a 15 291 livres, donc 182 livres n'ont jamais été empruntés.
- Les emprunts vont de janvier 2023 à octobre 2024.
- Si on fait un tableau lecteurs x livres, seulement 0.054 % des cases sont remplies (64 003 paires lecteur-livre différentes : un réemprunt ne remplit pas de nouvelle case). Les données sont donc très clairsemées : un lecteur a en moyenne 11 emprunts, pour 8 livres différents, sur plus de 15 000 livres.
- Dans items.csv, l'auteur manque pour 17 % des livres et les sujets pour 15 %.

**Emprunts par lecteur**

Chaque lecteur a au moins 3 emprunts. La moitié en a 6 ou moins, la moyenne est de 11 et le plus gros lecteur en a 385. 31 % des lecteurs ont exactement 3 emprunts.

![Emprunts par lecteur](images/emprunts_par_lecteur.png)

**Emprunts par livre**

La moitié des livres sont empruntés entre 3 et 6 fois. Le plus emprunté l'est 380 fois, mais les 100 livres les plus empruntés ne font que 9.6 % des emprunts. C'est pour ça que proposer les mêmes livres à tout le monde ne marche pas (tentative 1).

![Emprunts par livre](images/emprunts_par_livre.png)

**Cold start**

- 47.7 % des lecteurs ont 5 emprunts ou moins, on a donc peu d'infos sur eux. Le contenu des livres (tentative 10) aide ici, parce qu'il marche même avec un seul livre emprunté.
- 69.1 % des livres sont empruntés 5 fois ou moins et 4.6 % une seule fois. Pour ces livres, l'item-to-item trouve peu de lecteurs en commun.
- Les 182 livres jamais empruntés ne peuvent être proposés que par le contenu.

**Réemprunts**

26.5 % des emprunts sont des réemprunts, et 51.8 % des lecteurs ont réemprunté au moins un livre. C'est pour ça que nos modèles gardent les livres déjà empruntés (tentative 3).

**Les emprunts dans le temps**

![Emprunts par mois](images/emprunts_par_mois.png)

Les emprunts sont stables autour de 5 000 par mois en 2023, puis chutent à partir de février 2024, et le nombre de lecteurs actifs chute avec eux : 2 000 en février 2024, 116 en octobre. Une baisse aussi forte n'est pas saisonnière. On pense que les emprunts les plus récents de chaque lecteur ont été retirés pour construire le test de Kaggle : en 2024, il manque environ 2,8 emprunts par lecteur. Ça explique pourquoi donner plus de poids aux emprunts récents améliore le score (tentative 13).

## 4. Le schéma qu'on a suivi

On a gardé le même schéma pour toutes les tentatives, seul le modèle change :

1. On lit les emprunts et on les range par lecteur, du plus ancien au plus récent.
2. On entraîne le modèle sur les emprunts.
3. Le modèle propose 10 livres à chaque lecteur.
4. On écrit le fichier et on l'envoie sur Kaggle.

Ce schéma est dans src/lancement.py. Chaque tentative a son modèle dans le dossier src et un petit script pour la lancer.

## 5. Les tentatives

### Tentative 1 : la popularité

Pour commencer on voulait surtout vérifier que tout marchait : lire les données, sortir un fichier au bon format et avoir un score sur Kaggle. On a donc pris l'idée la plus simple possible : compter combien de fois chaque livre a été emprunté et proposer les 10 premiers à tout le monde.

Le score est très bas. C'est logique, dans une bibliothèque universitaire chacun emprunte les livres de son domaine, donc les mêmes 10 livres ne peuvent pas convenir à tout le monde.

Code : src/popularity.py et tentative_1.py

### Tentative 2 : item-to-item

Le problème de la tentative 1 c'est qu'elle ne regarde pas ce que le lecteur a déjà emprunté. On est donc partis de l'idée "ceux qui ont emprunté ce livre ont aussi emprunté...".

- On compte pour chaque paire de livres combien de lecteurs ont emprunté les deux.
- On calcule la similarité cosinus : lecteurs en commun / racine(lecteurs du livre A x lecteurs du livre B). Diviser évite que les livres très populaires soient proches de tous les autres.
- Pour un lecteur, chaque livre qu'il a emprunté donne des points aux livres proches. On propose les 10 livres qui ont le plus de points.
- S'il n'y a pas assez de livres on complète avec les plus populaires.

Le score Kaggle passe de 0.010 à 0.164, au-dessus de la baseline.

Code : src/item_to_item.py et tentative_2.py

### Tentative 3 : sans les livres déjà empruntés

Dans la tentative 2 le modèle propose souvent des livres que le lecteur a déjà empruntés. On s'est demandé si c'était vraiment utile, donc on a refait la même chose en les enlevant.

Le score Kaggle tombe à 0.025. En regardant les données on a vu que 26.5 % des emprunts sont des réemprunts, les gens reprennent souvent le même livre. On a donc gardé les réemprunts.

Code : src/sans_reemprunts.py et tentative_3.py

### Tentative 4 : garder seulement les k livres les plus proches

Dans la tentative 2 un livre donne des points à tous les livres qui ont au moins un lecteur en commun avec lui. On a voulu voir si c'était mieux de garder seulement les k plus proches, comme pour les k plus proches voisins.

On a essayé avec 20, 50 et 100 voisins. Plus on en garde, mieux c'est, donc on n'a pas gardé de limite. Avec 100 voisins le score Kaggle est 0.163, presque pareil que la tentative 2.

Code : src/voisins.py et tentative_4.py

### Tentative 5 : user-to-user

Au lieu de chercher les livres proches on cherche les lecteurs proches. Deux lecteurs sont proches s'ils ont emprunté les mêmes livres, avec la même formule de similarité cosinus. Ensuite chaque lecteur proche donne des points aux livres qu'il a empruntés.

Le score Kaggle est 0.154, c'est moins bien que l'item-to-item.

Code : src/user_to_user.py et tentative_5.py

### Tentative 6 : mélange des deux

On s'est dit que les deux modèles pouvaient se compléter, donc on additionne leurs points. Comme les points des deux modèles ne sont pas à la même échelle, on divise d'abord par le maximum de chaque modèle pour que tout soit entre 0 et 1. Ensuite on donne un poids à chacun.

On a essayé plusieurs poids et on a gardé 0.8 pour l'item-to-item et 0.2 pour le user-to-user. Le score Kaggle est 0.166, c'est notre meilleur score de la première partie.

Code : src/melange.py et tentative_6.py

### Tentative 7 : clustering

$\color{red}{\textbf{Non retenu : non conforme aux consignes.}}$

On a regroupé les lecteurs avec k-means (11 groupes, choisis avec la méthode du coude) et proposé à chacun les livres les plus empruntés de son groupe. Score Kaggle : 0.02392. Le clustering n'est ni du user-to-user ni de l'item-to-item.

Code : dossier des tentatives non retenues

### Tentative 8 : règles d'association

$\color{red}{\textbf{Non retenu : non conforme aux consignes.}}$

On a cherché les livres souvent empruntés ensemble avec fpgrowth, du type "ceux qui empruntent A empruntent aussi B". Score Kaggle : 0.02721. Ce n'est ni du user-to-user ni de l'item-to-item, et ça utilise la librairie mlxtend.

Code : dossier des tentatives non retenues

### Tentative 9 : mélange complet

$\color{red}{\textbf{Non retenu : non conforme aux consignes.}}$

Mélange de l'item-to-item, du user-to-user, du clustering et des règles d'association. Score Kaggle : 0.16768. C'est plus que la tentative 6, mais le mélange contient les deux méthodes non conformes, c'était seulement un test.

Code : dossier des tentatives non retenues

### Tentative 10 : item-to-item avec le contenu des livres

Jusqu'ici l'item-to-item comparait les livres par leurs lecteurs. Ici on les compare par ce qu'ils contiennent, avec les infos de items.csv.

- Pour chaque livre on fait un texte avec le titre, l'auteur et les sujets, qu'on transforme en TF-IDF.
- On calcule la similarité cosinus entre les livres.
- Pour un lecteur, chaque livre qu'il a emprunté donne des points aux livres qui lui ressemblent. On garde les 300 meilleurs candidats, puis les 10 premiers.
- Un livre se ressemble à lui-même, donc les réemprunts restent proposés.

L'avantage c'est que ça marche aussi pour les livres peu empruntés, et que ça trouve les suites d'une série ou les autres livres d'un même auteur. Par contre le modèle ne sait pas ce que les gens empruntent vraiment ensemble.

Le score Kaggle est 0.14480. C'est un peu sous la baseline, mais pas très loin, alors que le modèle ne regarde jamais les autres lecteurs.

Code : src/contenu.py et tentative_10.py

### Tentative 11 : mélange complet avec le contenu

$\color{red}{\textbf{Non retenu : non conforme aux consignes.}}$

Mélange de la tentative 9 avec le contenu de la tentative 10. Score Kaggle : 0.16828. C'était notre score le plus haut à ce moment-là, mais on ne le retient pas pour la même raison que la tentative 9.

Code : dossier des tentatives non retenues

### Tentative 12 : mélange item-to-item, user-to-user et contenu

Comme les tentatives 9 et 11 ne sont pas conformes, on a refait le mélange seulement avec les modèles autorisés : l'item-to-item sur les emprunts, le user-to-user et l'item-to-item sur le contenu de la tentative 10.

- Comme pour la tentative 6, les points de chaque modèle sont divisés par leur maximum pour être entre 0 et 1.
- Poids : 0.64 pour l'item-to-item, 0.16 pour le user-to-user (les poids de la tentative 6 multipliés par 0.8) et 0.2 pour le contenu.

Le score Kaggle est 0.16800. C'est presque autant que la tentative 11 (0.16828), alors qu'on utilise seulement de l'item-to-item et du user-to-user.

Code : src/melange_trois.py et tentative_12.py

### Tentative 13 : les emprunts récents comptent plus

Jusqu'ici, chaque livre emprunté donnait ses points aux livres proches avec le même poids, qu'il ait été emprunté la semaine dernière ou un an plus tôt. Or ce qu'un lecteur emprunte ensuite ressemble surtout à ce qu'il a emprunté récemment.

- Dans l'item-to-item, le dernier emprunt compte 1, l'avant-dernier 0.6, celui d'avant 0.36, et ainsi de suite (0.6 puissance le nombre d'emprunts plus récents).
- Le user-to-user et le contenu ne changent pas.
- Poids du mélange : 0.56 pour l'item-to-item, 0.14 pour le user-to-user et 0.3 pour le contenu.

Pour choisir 0.6, on a caché les 20 % derniers emprunts de chaque lecteur, comme au lab 6, et on a comparé 0.9, 0.8, 0.7, 0.6, 0.5, 0.4 et 0.3. C'est 0.6 qui retrouvait le mieux les emprunts cachés.

Le score Kaggle est 0.17259, c'était notre meilleur score à ce moment-là.

Code : src/item_to_item_recence.py, src/melange_recence.py et tentative_13.py

### Tentative 14 : plus de contenu pour les nouveaux lecteurs

Pour les lecteurs qui ont 5 emprunts ou moins (47.7 % des lecteurs, voir l'EDA), on a peu d'infos sur ce qu'ils empruntent. On a gardé la tentative 13, mais pour eux les poids passent à 0.45 pour l'item-to-item, 0.1 pour le user-to-user et 0.45 pour le contenu.

Le score Kaggle est 0.17195, un peu moins bien que la tentative 13. Donner plus de poids au contenu pour ces lecteurs n'aide pas, on garde donc la tentative 13.

Code : src/melange_groupes.py et tentative_14.py

### Validation locale

Pour régler les paramètres sans dépenser de soumissions, on a écrit validation.py : on retire les derniers emprunts de chaque lecteur, on entraîne sur le reste, et on calcule le MAP@10 sur les emprunts retirés.

La première version ne retirait qu'un emprunt par lecteur. Elle conseillait une récence de 0.2, qui a fait baisser le score sur Kaggle (tentative 15). En retirant 3 emprunts par lecteur, plus proche du vrai test, elle classe bien les grosses différences : 0.15923 en local contre 0.15865 sur Kaggle pour la tentative 21, et 0.17912 contre 0.17311 pour la tentative 18. Mais elle ne sait pas trancher des écarts de l'ordre de 0.002 : elle s'est trompée sur le lissage (tentative 22). Pour les petits réglages, on a donc testé directement sur Kaggle.

Code : validation.py

### Tentatives 15 à 18 : la récence sur le user-to-user

On a ajouté la récence au user-to-user : les livres récents d'un lecteur proche comptent plus que ses anciens. Avec une récence de 0.2 le score baisse, mais avec 0.6, la valeur de la tentative 13, il monte. C'était donc la valeur 0.2 qui posait problème, pas l'idée. Ensuite 0.7 fait un peu mieux, et donner plus de poids au user-to-user (0.2 au lieu de 0.14) aussi, puisqu'il est meilleur depuis qu'il a la récence.

Code : src/user_to_user_recence.py, src/melange_recence_double.py et tentative_15.py à tentative_18.py

### Tentative 19 : l'ordre des emprunts

On a essayé un item-to-item où deux livres sont proches seulement si l'un est emprunté dans les 10 emprunts qui suivent l'autre. Le score baisse. Dans une bibliothèque universitaire, ce qui relie deux livres semble être le domaine d'études plutôt que l'ordre des emprunts.

Code : src/item_to_item_sequence.py, src/melange_sequence.py et tentative_19.py

### Tentative 20 : la récence sur le contenu

On a aussi ajouté la récence au modèle de contenu. Le score ne bouge pas. Le contenu mesure le domaine d'études du lecteur à travers les titres et les sujets, et ce domaine ne change pas avec le temps : ses anciens livres en disent autant que les récents.

Code : src/contenu_recence.py, src/melange_recence_triple.py et tentative_20.py

### Tentative 21 : d'où vient notre score ?

Pour comprendre pourquoi nos essais ne progressaient plus, on a soumis un modèle qui repropose seulement à chaque lecteur ses propres livres, du plus récent au plus ancien, sans aucune similarité. Il fait 0.15865 : à lui seul il bat la baseline (0.15283), et il représente environ 92 % du score de notre meilleur modèle. Les réemprunts font donc l'essentiel du score.

On a ensuite essayé, en local, d'ajouter un quatrième composant qui ne note que les livres déjà empruntés (fréquence et récence) : le score baisse dès qu'on lui donne du poids. Le modèle 18 traite déjà les réemprunts au mieux, puisque dans l'item-to-item chaque livre est son propre voisin.

Code : src/reemprunts.py, src/melange_quatre.py et tentative_21.py

### Tentative 22 : le lissage des similarités

La similarité cosinus donne la note maximale à deux livres empruntés une seule fois, par le même lecteur. On a ajouté un terme de lissage au dénominateur (shrinkage) pour pénaliser les rapprochements fondés sur peu de lecteurs, sans toucher à la similarité d'un livre avec lui-même. En local le score montait (0.17912 à 0.18133 avec un lissage de 10), mais sur Kaggle il baisse.

Code : src/item_to_item_lissage.py, src/melange_lissage.py et tentative_22.py

### Tentative 23 : les embeddings

On a remplacé le TF-IDF par des embeddings multilingues (modèle paraphrase-multilingual-MiniLM-L12-v2 avec sentence-transformers), calculés une seule fois et enregistrés dans un fichier. Le modèle relie les livres par le sens, même d'une langue à l'autre : pour un lecteur de procédure pénale suisse, il propose aussi un manuel allemand sur le même sujet. Mais le score baisse. Dans une bibliothèque, les mots exacts (même auteur, même série, même rubrique) prédisent mieux le prochain emprunt que le sens, et les lecteurs ne passent pas d'une langue à l'autre. On garde donc le TF-IDF.

Code : calculer_embeddings.py, src/contenu_embeddings.py, src/melange_embeddings.py et tentative_23.py

### Tentatives 24 à 29 : le réglage fin

Les poids et la récence ne servent qu'au moment de recommander, pas pendant l'entraînement. balayage_kaggle.py entraîne donc le modèle une seule fois et écrit plusieurs soumissions. Un poids de 0.25 pour le user-to-user et une récence entre 0.7 et 0.8 donnent notre meilleur score, 0.17359. Au-delà (0.3 pour le user-to-user, récence 0.9), le score baisse, et les deux réglages ne s'additionnent pas : on est sur un plateau.

Code : balayage_kaggle.py (les réglages de chaque tentative sont dans le tableau de progression)

### Tentatives 30 à 35 : deux récences différentes et moins de contenu

Jusque-là, l'item-to-item et le user-to-user avaient toujours la même récence. En les séparant, on a vu qu'ils veulent des valeurs opposées : l'item-to-item est meilleur avec une récence haute (0.9), qui garde la mémoire de tout l'historique du lecteur, et le user-to-user avec une récence basse (0.6), qui ne fait que garder les emprunts récents des voisins. Tout l'historique d'un lecteur permet de dire quel est son domaine, mais chez un voisin non : seuls ses emprunts récents disent ce qu'il lit maintenant. Cela explique aussi la baisse des tentatives 28 et 29 : avec 0.9 partout, on avait cassé le user-to-user. Enfin, le score monte régulièrement quand on baisse le poids du contenu de 0.35 à 0.2.

Code : balayage_kaggle.py

### Tentatives 36 à 40 : les réglages ne s'additionnent pas

En combinant la récence séparée de la tentative 35 avec un contenu plus faible (0.2 ou 0.15), le score baisse : un contenu à 0.2 n'aidait que lorsque les deux récences étaient égales. Une récence des livres à 0.95, ou une récence des lecteurs à 0.5, font aussi moins bien. La tentative 35 est donc le meilleur réglage de nos cinq paramètres.

Code : balayage_kaggle.py

### Tentatives 42 à 45 : l'amplification des similarités

Le lissage (tentative 22), qui affaiblit les rapprochements entre livres rares, faisait baisser le score. On a donc essayé l'inverse : renforcer les similarités fortes en les élevant à une puissance avant de les additionner (case amplification). Les vrais voisins dominent, les rapprochements vagues deviennent négligeables, et les réemprunts ne sont pas touchés puisque 1 au carré fait toujours 1. Sur l'item-to-item, le score baisse, au carré comme au cube ; sur le user-to-user, il ne bouge presque pas. Affaiblir ou renforcer les similarités fait baisser le score dans les deux cas : le cosinus simple est déjà au bon équilibre.

Avant de soumettre, on a vérifié qu'avec une amplification de 1, le code redonnait exactement le fichier de la tentative 35.

Code : src/amplification.py et balayage_kaggle.py

### Limite de notre démarche

On a réglé des paramètres directement sur le classement de Kaggle. Seulement, le risque est d'adapter le modèle à ce test précis plutôt qu'aux lecteurs en général : c'est du surapprentissage du leaderboard. Nous avons essayé de limiter ce risque : nous avons d'abord construit notre propre validation. Problème : elle ne savait pas trancher les petits écarts. Il a donc fallu se limiter à cinq paramètres (trois poids et deux récences), et on n'a gardé que les changements qui suivent une tendance régulière que l'on sait expliquer.

## 6. Progression

| Date | Tentative | Score Kaggle |
|------|-----------|--------------|
| 18/11 | 1. Popularité | 0.01044 |
| 21/11 | 2. Item-to-item | 0.16373 |
| 21/11 | 3. Sans les livres déjà empruntés | 0.02541 |
| 21/11 | 4. Item-to-item avec 100 voisins | 0.16349 |
| 21/11 | 5. User-to-user | 0.15366 |
| 21/11 | 6. Mélange 0.8 / 0.2 | 0.16644 |
| 24/11 | 7. Clustering (11 groupes), $\color{red}{\textbf{non retenu}}$ | 0.02392 |
| 25/11 | 8. Règles d'association, $\color{red}{\textbf{non retenu}}$ | 0.02721 |
| 25/11 | 9. Mélange complet, $\color{red}{\textbf{non retenu}}$ | 0.16768 |
| 25/11 | 10. Contenu (titre, auteur, sujets) | 0.14480 |
| 25/11 | 11. Mélange complet + contenu, $\color{red}{\textbf{non retenu}}$ | 0.16828 |
| 25/11 | 12. Mélange item-to-item, user-to-user et contenu | 0.16800 |
| 30/11 | 13. Mélange avec les emprunts récents qui comptent plus | 0.17259 |
| 30/11 | 14. Tentative 13 + plus de contenu pour les nouveaux lecteurs | 0.17195 |
| 03/12 | 15. Récence sur item-to-item et user-to-user (0.2) | 0.17074 |
| 03/12 | 16. Même mélange, récence 0.6 | 0.17291 |
| 03/12 | 17. Récence 0.7 | 0.17300 |
| 03/12 | 18. Plus de poids pour le user-to-user (0.5 / 0.2 / 0.3) | 0.17311 |
| 03/12 | 19. Item-to-item séquentiel (fenêtre de 10 emprunts) | 0.17171 |
| 03/12 | 20. Récence sur le contenu | 0.17300 |
| 04/12 | 21. Uniquement les livres déjà empruntés (diagnostic) | 0.15865 |
| 05/12 | 22. Lissage des similarités (10) | 0.17104 |
| 06/12 | 23. Contenu par embeddings multilingues | 0.16807 |
| 06/12 | 24. Poids 0.45 / 0.25 / 0.3, récence 0.7 | 0.17359 |
| 06/12 | 25. Poids 0.4 / 0.3 / 0.3, récence 0.7 | 0.17333 |
| 06/12 | 26. Poids 0.5 / 0.2 / 0.3, récence 0.8 | 0.17358 |
| 06/12 | 27. Poids 0.45 / 0.25 / 0.3, récence 0.8 | 0.17359 |
| 06/12 | 28. Poids 0.45 / 0.25 / 0.3, récence 0.9 | 0.17236 |
| 06/12 | 29. Poids 0.5 / 0.2 / 0.3, récence 0.9 | 0.17246 |
| 07/12 | 30. Poids 0.45 / 0.25 / 0.2, récence 0.75 | 0.17378 |
| 07/12 | 31. Poids 0.45 / 0.25 / 0.25, récence 0.75 | 0.17365 |
| 07/12 | 32. Poids 0.45 / 0.25 / 0.35, récence 0.75 | 0.17343 |
| 07/12 | 33. Poids 0.45 / 0.25 / 0.3, récence 0.75 | 0.17359 |
| 07/12 | 34. Poids 0.45 / 0.25 / 0.3, récence livres 0.6 et lecteurs 0.9 | 0.17343 |
| 07/12 | 35. Poids 0.45 / 0.25 / 0.3, récence livres 0.9 et lecteurs 0.6 | 0.17395 |
| 07/12 | 36. Poids 0.45 / 0.25 / 0.2, récence livres 0.9 et lecteurs 0.6 | 0.17366 |
| 07/12 | 37. Poids 0.45 / 0.25 / 0.15, récence livres 0.9 et lecteurs 0.6 | 0.17372 |
| 07/12 | 38. Poids 0.45 / 0.25 / 0.2, récence livres 0.95 et lecteurs 0.6 | 0.17341 |
| 08/12 | 39. Poids 0.45 / 0.25 / 0.2, récence livres 0.9 et lecteurs 0.5 | 0.17351 |
| 08/12 | 40. Poids 0.45 / 0.25 / 0.2, récence livres 0.95 et lecteurs 0.5 | 0.17352 |
| 08/12 | 42. Tentative 35 + amplification de l'item-to-item (au carré) | 0.17314 |
| 08/12 | 43. Tentative 35 + amplification du user-to-user (au carré) | 0.17388 |
| 08/12 | 44. Tentative 35 + amplification des deux (au carré) | 0.17309 |
| 08/12 | 45. Tentative 35 + amplification de l'item-to-item (au cube) | 0.17208 |
| | Baseline | 0.15283 |

## 7. Gain par rapport à la baseline

Notre meilleur score Kaggle retenu est 0.17395 avec la tentative 35, contre 0.15283 pour la baseline. Ça fait 0.02112 de plus, soit environ 14 %. Les réemprunts seuls (tentative 21) font déjà 0.15865 : nos trois modèles ajoutent environ 0.015 par-dessus. Les tentatives non retenues (9 et 11) font moins bien.

## 8. Exemples de recommandations

Les exemples viennent du mélange de la tentative 35. On donne le numéro de chaque lecteur pour pouvoir le retrouver sur le site.

**Bon exemple : lecteur 991 (mangas)**

Il a 20 emprunts, dont 16 fois le manga *L'académie Alice*. Le modèle lui repropose ce manga en premier, puis 9 autres mangas (*UQ Holder !*, *Fruits basket*, *Tsubaki love*, *GTO*...). Ils viennent tous de l'item-to-item : ce sont des mangas que les autres lecteurs de *L'académie Alice* ont aussi empruntés.

**Bon exemple : lecteur 3089 (nouveau lecteur en droit pénal)**

Il n'a que 3 emprunts, tous sur la procédure pénale suisse. Le modèle lui repropose ses 3 livres, puis des codes et des traités de procédure pénale (*CPP : Code de procédure pénale*, *Traité de procédure pénale suisse*...). Même avec très peu d'emprunts, les propositions restent dans son domaine.

**Mauvais exemple : lecteur 947**

Il a emprunté 20 fois le même livre en latin, les œuvres de Duns Scot. Personne d'autre ne l'a emprunté et il n'a pas de sujets dans items.csv, donc l'item-to-item et le user-to-user n'ont rien à proposer. Le contenu trouve deux livres proches (les œuvres d'Érasme et de saint Ambroise), mais aussi *Opera negra*, une bande dessinée qui ressort seulement à cause du mot « opera ». Le reste est complété avec les livres les plus populaires : un dictionnaire et des mangas (*Demon slayer*, *Spy x Family*...), qui ne correspondent pas du tout à ce lecteur.

**Mauvais exemple : peu de nouveaux livres**

Comme les réemprunts sont fréquents, le modèle met souvent en premier les livres déjà empruntés. Pour 1 685 lecteurs (21,5 %), les 10 propositions sont toutes des livres qu'ils ont déjà empruntés. Ça aide le score, mais ça ne leur fait découvrir aucun nouveau livre.

## 9. Outils

| Outil | Utilisation | Coût |
|-------|-------------|------|
| Python | boucles et dictionnaires pour les modèles | gratuit |
| VS Code | écrire et lancer le code | gratuit |
| pandas | lecture des données et écriture des soumissions | gratuit |
| numpy | tri des livres les plus proches | gratuit |
| scikit-learn | TF-IDF et similarité cosinus (k-means seulement pour un test non retenu) | gratuit |
| matplotlib | graphiques de l'EDA, et graphique du coude (test non retenu) | gratuit |
| mlxtend | règles d'association (test non retenu) | gratuit |
| Streamlit | site | gratuit |
| Open Library | couvertures des livres, téléchargées une seule fois avant | gratuit |
| GitHub | partage du code | gratuit |
| Kaggle | données et soumissions | gratuit |
| sentence-transformers | embeddings multilingues des livres (tentative 23, non retenue) | gratuit |
| Hugging Face | téléchargement du modèle paraphrase-multilingual-MiniLM-L12-v2, une seule fois | gratuit |
| API Kaggle | soumissions et suivi des scores depuis le terminal | gratuit |

Tous les outils sont gratuits, le projet n'a rien coûté. Tout tourne en local, sans serveur ni service payant : le calcul des recommandations pour le site prend 5 à 10 minutes selon la machine.

## 10. Collaborations et sources

- L'équipe : Adam Chahib (Tmax501), Mouhamed Sarira (sarirharbat) et Elias Mounerat (eliassshh00). Mouhamed a écrit les tentatives 1 à 14, la structure du code et la première version du site ; Elias a refait le site (thème, pages, couvertures) ; Adam a fait l'EDA (eda.py, avec les graphiques), la validation locale (validation.py) et les tentatives 15 à 45.
- Les cours : Recommender Systems (item-to-item, user-to-user, similarité, moyenne pondérée, évaluation par précision@k et NDCG), Text Analytics (TF-IDF, similarité cosinus) et Text Embeddings.
- Les labs du cours : filtrage collaboratif et similarité cosinus (lab 6), TF-IDF pour le texte (lab 5), k-means et règles d'association (lab 9, seulement pour les tests non retenus).
- Le modèle paraphrase-multilingual-MiniLM-L12-v2 (sentence-transformers, Hugging Face) pour les embeddings de la tentative 23.
- Les données de la compétition Kaggle The Lazy Librarian.
- Open Library pour les couvertures des livres.
- Les documentations de pandas, scikit-learn et Streamlit.

## 11. Lancer le projet

```
pip install -r requirements.txt
```

Pour refaire la tentative 23 (embeddings, non retenue), il faut aussi `pip install sentence-transformers`, puis `python calculer_embeddings.py` qui télécharge le modèle une fois et écrit `data/embeddings.npy`. Le reste du projet n'en a pas besoin.

Mettre les 3 fichiers de Kaggle dans le dossier data puis lancer la tentative voulue, par exemple :

```
python tentative_2.py
```

Le fichier pour Kaggle est écrit dans le dossier submissions.

Les tentatives non retenues sont dans le dossier tentatives_non_retenues_pour_non_conformite_aux_consignes. Il faut les lancer avec -m, par exemple :

```
python -m tentatives_non_retenues_pour_non_conformite_aux_consignes.tentative_7
```

Pour le site, il faut d'abord calculer les recommandations de chaque modèle (5 à 10 minutes selon la machine, à refaire seulement si un modèle change), puis lancer le site :

```
python calculer_recommandations.py
streamlit run app.py
```

Le site marche sans internet : tout est lu depuis les fichiers du projet. Il a 5 pages :

- Home : les chiffres de la bibliothèque, les livres les plus empruntés et un livre du jour.
- My recommendations : on choisit un lecteur et un modèle, et on voit ses 10 livres avec la couverture, le titre et pourquoi le livre est proposé.
- Similar books : on choisit un livre et on voit les livres proches, par item-to-item et par contenu.
- Library card : le profil d'un lecteur, avec ses sujets et auteurs préférés et ses derniers emprunts.
- Match your book : un nouveau lecteur choisit 5 fois un livre parmi 3, puis on lui propose des livres avec l'item-to-item et le contenu.

Les couvertures sont déjà dans le dossier couvertures. Elles ont été téléchargées une seule fois avant, avec internet, par ce script :

```
python telecharger_couvertures.py
```

Le script cherche les couvertures sur Open Library grâce aux ISBN de items.csv. Open Library n'a une couverture que pour environ 3 600 des 15 291 livres. Quand un livre n'a pas de couverture, le site affiche une carte avec son titre et son auteur.

## 12. Structure du projet

```
app.py                         le site (page d'accueil)
pages/                         les 4 autres pages du site
commun.py                      les fonctions communes aux pages du site
calculer_recommandations.py    calcule les recommandations du site
telecharger_couvertures.py     télécharge les couvertures des livres (une seule fois)
eda.py                         les chiffres de l'EDA
tentative_1.py à tentative_14.py   une tentative Kaggle par fichier (sauf 7, 8, 9 et 11)
src/
    lancement.py               le schéma commun à toutes les tentatives
    popularity.py              tentative 1
    item_to_item.py            tentative 2
    sans_reemprunts.py         tentative 3
    voisins.py                 tentative 4
    user_to_user.py            tentative 5
    melange.py                 tentative 6
    contenu.py                 tentative 10
    melange_trois.py           tentative 12
    item_to_item_recence.py    tentative 13
    melange_recence.py         tentative 13
    melange_groupes.py         tentative 14
    explications.py            le « pourquoi » de chaque recommandation du site
tentatives_non_retenues_pour_non_conformite_aux_consignes/   tentatives 7, 8, 9 et 11
data/                          les 3 fichiers de Kaggle (pas sur GitHub)
submissions/                   les fichiers envoyés sur Kaggle (pas sur GitHub)
recommandations/               les recommandations calculées pour le site (pas sur GitHub)
couvertures/                   les couvertures des livres
.streamlit/config.toml         le thème du site, et pas de connexion à internet
requirements.txt               les librairies à installer
```

## AI-Assisted Coding

**Adam** : j'ai utilisé un assistant IA (Claude, d'Anthropic) pendant le projet :
- pour comprendre et expliquer le code des modèles écrit par l'équipe ;
- pour les graphiques de l'EDA, validation.py, les modèles des tentatives 15 à 45 et balayage_kaggle.py. Comprendre et m’assurer que ce que je faisais était bon ou non, et m’expliquer mes erreurs ; ;
- pour corriger des erreurs (imports, indentation, conditions incohérentes dans les statistiques) ;
- pour vérifier que nos tentatives respectaient les règles de la compétition et que le modèle final n'utilise que des méthodes vues en cours ;
- pour le README : Synthétiser nos données et les résultats de nos tentatives, corriger l’orthographe et la syntaxe, vérifier la méthodologie et retracer la chronologie des essais, ainsi qu’obtenir, après un ou deux jours d’absence, un récapitulatif des modifications poussées sur le dépôt par les autres membres de l’équipe.

Les idées d'expériences venaient de discussions avec l'assistant, et chacune a été testée sur Kaggle : on n'a gardé que ce qui faisait monter le score.

**Mouhamed** : nous avons utilisé un assistant IA :
- pour trouver les meilleurs poids entre l'item-to-item, le user-to-user et le contenu, ainsi que la récence. On savait par exemple que l'item-to-item devait compter pour plus de la moitié, parce que c'était le modèle le plus fort, mais pas combien exactement. L'IA a testé de nombreuses combinaisons de poids pour trouver celle qui donnait le meilleur score, ce qui nous aurait pris beaucoup plus de temps à la main. Pour ces tests, nous avons construit avec elle une validation locale, comme au lab 6 : on cache les emprunts les plus récents de chaque lecteur et on vérifie si le modèle les retrouve ;
- pour le code : il repose sur les méthodes vues en cours (filtrage collaboratif du lab 6, TF-IDF du lab 5), et l'IA nous a aidés à l'écrire et à corriger les erreurs pour qu'il fonctionne.

**Elias** : [à compléter]

## Conclusion

Notre meilleur modèle est le mélange de la tentative 35 : item-to-item, user-to-user et contenu (TF-IDF), avec des poids de 0.45, 0.25 et 0.3, et une récence différente pour chaque modèle (0.9 pour l'item-to-item, 0.6 pour le user-to-user). Il fait 0.17395 sur Kaggle, environ 14 % au-dessus de la baseline (0.15283).

Ce qu'on a appris :
- l'essentiel du score vient des réemprunts : reproposer à chaque lecteur ses propres livres fait déjà 0.15865, mieux que la baseline ;
- les emprunts récents comptent plus, mais pas de la même façon : tout l'historique d'un lecteur dit son domaine, alors que chez un voisin seuls les emprunts récents comptent ;
- dans une bibliothèque, les mots exacts (auteur, série, sujet) comptent plus que le sens : les embeddings font moins bien que le TF-IDF ;
- l'ordre des emprunts, le lissage et l'amplification des similarités n'aident pas : la similarité cosinus simple est déjà au bon équilibre.

Les tentatives avec le clustering et les règles d'association (jusqu'à 0.16828) ne sont pas retenues parce qu'elles ne respectent pas les consignes.

Les limites : le modèle propose surtout des livres déjà empruntés (pour 21,5 % des lecteurs, ses 10 propositions le sont toutes), et pour les lecteurs avec des livres rares il se rabat sur les livres populaires. Enfin, nos derniers réglages ont été faits directement sur le classement de Kaggle, avec le risque de s'adapter à ce test plutôt qu'aux lecteurs en général.
