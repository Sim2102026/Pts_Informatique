# Test d'intégration

## 1. Objectif

Ce cahier valide, par des tests d'intégration, que les fonctionnalités principales visibles dans le projet s'enchaînent correctement.

L'application est un jeu vidéo développé en Python avec la bibliothèque pygame. Il dispose d'une interface graphique.
Pour le faire fonctionner, il faut installer le paquet `pygame` (`pygame-ce`). Les modules `os`, `sqlite3` (sauvegardes) et `unittest` sont déjà fournis avec Python : aucun serveur de base de données n'est à installer.

Avec un IDE, l'installation se fait plus facilement sur votre ordinateur.
Il faut ensuite lancer le jeu avec le fichier `main.py` (dans un IDE de préférence).
L'utilisateur contrôle le joueur avec les flèches directionnelles du clavier.
Nous avions indiqué dans nos spécifications qu'il serait possible de l'exécuter sur ordinateur. Le jeu s'exécute sous Windows et Mac (lanceurs fournis), et sous Linux avec `python main.py`.

Lorsque l'utilisateur lance `main.py`, celui-ci fait appel au fichier `jeu.py`. Le fichier `jeu.py` rassemble l'ensemble des fonctionnalités accessibles à l'utilisateur, dont les interactions passent par `niveau.py`, `joueur.py`, `camera.py`, les menus et les vies.

> Dans le projet, de nombreux tests unitaires ont été écrits par les concepteurs. Les classes principales en possèdent.

## 2. Tutoriel : fonctionnement attendu

### Étape 1 — Lancement
1. Installer les dépendances via votre IDE, ou saisir cette commande dans le terminal de votre environnement virtuel :
```bash
pip install -r requirements.txt
```
(ou directement : `pip install pygame-ce`)
2. Lancer `python main.py`.
3. Une fenêtre s'ouvre.
4. Le jeu affiche le menu d'accueil avec 3 options (Jouer, Sauvegardes, Quitter).

**Attendu :** le jeu affiche le menu avec les options « Jouer », « Sauvegardes » et « Quitter ».

### Étape 2 — Démarrer une partie
1. Dans le menu d'accueil, l'option « Jouer » est sélectionnée.
2. Appuyer sur Entrée ou Espace.
3. Le niveau est construit depuis `CARTE_LONGUE`.
4. Le joueur apparaît sur une case.

**Attendu :** l'état du jeu passe de `accueil` à `jeu`.

### Étape 3 — Se déplacer et sauter
1. Utiliser la flèche gauche pour aller à gauche.
2. Utiliser la flèche droite pour aller à droite.
3. Utiliser Espace ou la flèche du haut pour sauter.
4. Le joueur est soumis à la gravité (modifiable dans la classe `Joueur`).
5. Les plateformes empêchent le joueur de les traverser.
6. La caméra suit horizontalement le joueur.

**Attendu :** déplacement, saut, collisions et caméra fonctionnent ensemble.

### Étape 4 — Collecter un fruit et avoir un score
1. Repérer un fruit.
2. Le toucher pour gagner des points.
3. Le fruit disparaît.
4. Le score augmente de `POINTS_FRUIT` (10 dans `config.py`).

**Attendu :** collision, logique de score et suppression du sprite sont cohérentes.

### Étape 5 — Gérer les ennemis
1. Toucher un ennemi par le côté.
2. Le joueur perd une vie.
3. Après un coup, une période d'invincibilité est active.
4. Si le joueur tombe sur l'ennemi, l'ennemi disparaît et le joueur rebondit.
5. Le score augmente de `POINTS_ENNEMI` (50 dans `config.py`).

**Attendu :** les deux types de collision produisent des résultats différents.

### Étape 6 — Gérer les soins
1. Le joueur perd une vie.
2. Il atteint un cœur.
3. Une vie est restaurée si le joueur n'est pas déjà au maximum.
4. Le cœur disparaît seulement si le soin a réellement été appliqué.

**Attendu :** la vie ne dépasse jamais 3.

### Étape 7 — Chute et réapparition
1. Faire tomber le joueur dans un trou.
2. Une vie est retirée.
3. Le joueur revient à la position initiale.

**Attendu :** la chute est traitée comme une perte de vie et non comme une fermeture du jeu.

### Étape 8 — Victoire
1. Atteindre le trophée d'arrivée.
2. Le jeu passe à l'état `fin`.
3. Le menu de fin indique la victoire.
4. Le score final est affiché.

**Attendu :** le parcours se termine normalement.

### Étape 9 — Le boss
1. À la fin du niveau, une porte apparaît.
2. Entrer en appuyant sur la flèche du haut.
3. Fondu au noir.
4. La salle du boss s'affiche.
5. Le boss a des points de vie et se déplace.
6. Quand le boss est fatigué, le joueur peut lui sauter sur la tête.
7. Le boss perd de la vie jusqu'à 0.
8. Le jeu se termine quand le boss est vaincu.

**Attendu :** le combat se déroule dans la salle du boss et la victoire sur le boss termine la partie.

### Étape 10 — Emplacements, sauvegarde, reprise et effacement
1. Depuis le menu principal, choisir « Jouer » ou « Sauvegardes ».
2. Le sélecteur affiche les cinq emplacements (1 à 5), avec le niveau et le score pour les slots occupés.
3. Choisir un slot vide pour démarrer une nouvelle partie, ou un slot occupé pour reprendre cette partie.
4. Pendant la partie, le jeu enregistre automatiquement toutes les 5 secondes dans le seul slot actif. Aucune configuration n'est nécessaire : le fichier de sauvegarde `platformer.db` (SQLite) est créé automatiquement au premier lancement.
5. Pendant la partie, la touche **S** ouvre la liste des slots : **Entrée** charge le slot choisi, **S** sauvegarde la partie dans le slot choisi, **Échap** ou « Retour » reprend la partie.
6. Revenir au menu et sélectionner « Sauvegardes » pour choisir une autre partie.
7. Dans la liste des slots, sélectionner un slot occupé et appuyer deux fois sur **Suppr** (ou **Retour arrière** sur Mac) : un message demande de confirmer, puis le slot est effacé et affiché « Vide ». Une autre touche annule la demande.

**Attendu :** les cinq emplacements sont indépendants. Le chargement d'un slot restaure la position, les vies et le score ; l'écriture ou l'effacement d'un slot ne modifie pas les quatre autres.

### Étape 11 — Défaite et rejouer
1. Amener les vies à zéro.
2. Le jeu passe à l'écran de défaite.
3. Choisir « Rejouer ».
4. Un nouveau niveau et un nouveau joueur sont créés.
5. Le score revient à 0 et les vies à 3.

**Attendu :** une nouvelle partie est indépendante de la précédente.

### Étape 12 — Musique
1. Au lancement d'une partie, la musique du niveau démarre.
2. À l'entrée dans la salle du boss, la musique change.
3. La touche **M** coupe ou remet la musique.

**Attendu :** le jeu reste jouable même si le son n'est pas disponible.
