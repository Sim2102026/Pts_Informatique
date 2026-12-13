"""Réglages communs à tous les tests.

Chaque fichier de test commence par "import reglages", ce qui lance ce code.
"""
import os
import sys
import os, sys
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RACINE not in sys.path:
    sys.path.insert(0, RACINE)
# Pendant les tests, on ne veut pas de vraie fenêtre qui s'ouvre :
# le pilote "dummy" fait semblant d'avoir un écran et des haut-parleurs.
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

# Permet aux tests de faire "import jeu", "import joueur"... depuis le dossier
# du projet (le dossier parent de tests), quel que soit l'endroit d'où on lance.
DOSSIER_PROJET = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if DOSSIER_PROJET not in sys.path:
    sys.path.insert(0, DOSSIER_PROJET)
