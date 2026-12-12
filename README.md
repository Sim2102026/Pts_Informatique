# Platformer : jeu de plateforme 2D en Python

Projet Technique Spécialisé Informatique (ISEP, groupe GR02) : Samuel Huang, Simon Beilin Melseaux, Yulun Du, Zitong Zhu.

Le joueur incarne une grenouille ninja qui traverse un long niveau : il évite ou écrase des ennemis, ramasse des fruits et des cœurs, puis entre dans une porte pour affronter le boss, le Roi Slime. Quand le boss est vaincu, un trophée apparaît : le toucher gagne la partie.

## Installation

Il faut Python 3.10 ou plus récent. Dans un terminal ouvert dans le dossier du projet :

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt    # installe pygame-ce et psycopg
```

`unittest` n'a pas besoin d'être installé : il fait partie de Python.

Autre possibilité : `python3 lancer_jeu.py` crée l'environnement, installe les dépendances et lance le jeu tout seul.

## Lancer le jeu

```bash
python3 main.py
```

`python3 demo_boss.py` ouvre directement la salle du boss (pratique pour une démonstration).

## Commandes

| Touche | Action |
| --- | --- |
| Flèches gauche / droite | Courir |
| Espace ou flèche du haut | Sauter |
| Flèche du haut devant la porte | Entrer dans la salle du boss |
| Flèches haut / bas, puis Entrée | Choisir dans un menu |
| Échap | Quitter (la partie est sauvegardée) |

Le menu d'accueil propose : **Jouer**, **Sauvegardes** et **Quitter**.

## Règles

- Le joueur a 3 vies, affichées en cœurs en haut à droite ; le score est en haut à gauche.
- Un fruit rapporte 10 points, un ennemi écrasé 50 points, le boss 300 points.
- Toucher un ennemi par le côté ou tomber dans un trou fait perdre une vie. Un cœur ramassé rend une vie (3 au maximum).
- Le boss ne peut être touché que lorsqu'il est fatigué (il devient vert) : il faut lui sauter sur la tête 3 fois.

## Sauvegardes (PostgreSQL)

Le jeu propose 5 emplacements de sauvegarde. Pendant la partie, il sauvegarde automatiquement toutes les 5 secondes et quand on quitte.

Les sauvegardes sont stockées dans une base PostgreSQL, à laquelle le jeu se connecte avec la bibliothèque psycopg. Il faut indiquer l'adresse de la base dans la variable `DATABASE_URL` avant de lancer le jeu :

```bash
# Mac / Linux
export DATABASE_URL="postgresql://postgres:motdepasse@localhost:5432/platformer"
# Windows PowerShell
$env:DATABASE_URL="postgresql://postgres:motdepasse@localhost:5432/platformer"
```

La table est créée automatiquement au premier lancement (voir `schema.sql`). Sans base configurée, le jeu se lance quand même, mais rien n'est sauvegardé.

## Tests

```bash
python3 -m unittest discover tests
```

Les tests unitaires (module `unittest`) sont dans le dossier `tests/`, un fichier par classe. Ils s'exécutent sans ouvrir de fenêtre. Le scénario de test d'intégration, à suivre à la main, est décrit dans `Test_d'intégration.md`.

## Organisation du code

| Fichier | Rôle |
| --- | --- |
| `main.py` | Point d'entrée : crée le `Jeu` et le lance |
| `jeu.py` | Classe `Jeu` : boucle de jeu, états (accueil, sauvegardes, jeu, fin), collisions |
| `entite.py` | Classe mère `Entite` : gravité, déplacement, collisions, animation |
| `joueur.py`, `ennemi.py`, `piece.py` | Classes filles d'`Entite` |
| `menu.py` | Classe mère `Menu` et ses filles `MenuAccueil`, `MenuFin`, `MenuSauvegardes` |
| `niveau.py`, `carte_longue.py` | Construction du niveau à partir d'une carte en texte |
| `salle_boss.py`, `boss.py`, `porte.py` | Salle du boss (hérite de `Niveau`), boss et porte |
| `camera.py` | Caméra qui suit le joueur |
| `affichage_sante.py`, `soin.py` | Cœurs de vie affichés et cœurs à ramasser |
| `plateforme.py`, `arrivee.py` | Blocs de terrain et trophée |
| `db.py`, `schema.sql` | Sauvegardes PostgreSQL |
| `musique.py` | Fonctions pour jouer la musique de `Assets/Music` (pas encore appelées par le jeu) |
| `config.py`, `outils.py` | Réglages et chargement des images |

Le dossier `Objets/` contient une première version du code, qui n'est plus utilisée par le jeu.

## Images et sons

- [Pixel Adventure](https://pixelfrog-assets.itch.io/pixel-adventure-1) de Pixel Frog : personnages, fruits, terrain, trophée.
- Images [Kenney](https://kenney.nl) : cœurs, porte, Roi Slime.
