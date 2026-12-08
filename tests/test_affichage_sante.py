"""Tests de la classe AffichageSante (les coeurs de vie)."""
import unittest

import reglages  # pas de vraie fenêtre pendant les tests (voir reglages.py)

import pygame

import config
from affichage_sante import AffichageSante
from joueur import Joueur
from aides import fausses_animations


def creer_joueur():
    return Joueur(0, 0, fausses_animations())


class TestAffichageSante(unittest.TestCase):
    def test_charge_les_images_des_coeurs(self):
        pygame.init()
        affichage = AffichageSante(maximum=3, taille=48)
        self.assertEqual(affichage.coeur.get_size(), (48, 48))
        self.assertEqual(affichage.coeur_vide.get_size(), (48, 48))

    def test_dessiner_ne_plante_pas(self):
        pygame.init()
        ecran = pygame.Surface((config.LARGEUR, config.HAUTEUR))
        AffichageSante().dessiner(ecran, creer_joueur())

    def test_perdre_une_vie_lance_l_animation_du_coeur(self):
        pygame.init()
        ecran = pygame.Surface((config.LARGEUR, config.HAUTEUR))
        affichage = AffichageSante(maximum=3)
        joueur = creer_joueur()
        affichage.dessiner(ecran, joueur)   # 3 vies : aucune animation
        joueur.vies = 2
        affichage.dessiner(ecran, joueur)   # 1 vie perdue : le 3e coeur clignote
        self.assertIn(2, affichage.animations)

    def test_un_nouveau_joueur_efface_les_animations(self):
        pygame.init()
        ecran = pygame.Surface((config.LARGEUR, config.HAUTEUR))
        affichage = AffichageSante(maximum=3)
        joueur = creer_joueur()
        affichage.dessiner(ecran, joueur)
        joueur.vies = 1
        affichage.dessiner(ecran, joueur)
        affichage.dessiner(ecran, creer_joueur())   # "Rejouer" = nouveau Joueur
        self.assertEqual(affichage.animations, {})


if __name__ == "__main__":
    unittest.main()
