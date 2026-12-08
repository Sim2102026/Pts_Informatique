"""Tests de la classe fille Ennemi."""
import unittest

import reglages  # pas de vraie fenêtre pendant les tests (voir reglages.py)

import pygame

import config
from entite import Entite
from ennemi import Ennemi
from plateforme import Plateforme
from aides import fausses_animations, sol


def creer_ennemi(x=100, y=0):
    return Ennemi(x, y, fausses_animations())


class TestEnnemi(unittest.TestCase):
    def test_ennemi_est_une_entite(self):
        self.assertIsInstance(creer_ennemi(), Entite)

    def test_l_ennemi_avance_tout_seul(self):
        e = creer_ennemi(x=100, y=436)        # posé sur le sol (436 + 64 = 500)
        e.update(sol(y=500))
        self.assertGreater(e.rect.x, 100)

    def test_toucher_un_mur_fait_demi_tour(self):
        e = creer_ennemi()
        e.toucher_mur()
        self.assertEqual(e.vitesse_x, -config.VITESSE_ENNEMI)

    def test_l_ennemi_fait_demi_tour_contre_un_bloc(self):
        e = creer_ennemi(x=0, y=0)
        mur = pygame.sprite.Group(Plateforme(65, 0, pygame.Surface((48, 48))))
        e.deplacer(mur)                       # avance de 2 : son bord droit passe de 64 à 66, il rentre dans le mur (x=65)
        self.assertLess(e.vitesse_x, 0)

    def test_l_ennemi_ne_tombe_pas_dans_le_vide(self):
        # Une petite plateforme de 0 à 100 : l'ennemi doit rester dessus.
        plateformes = pygame.sprite.Group(Plateforme(0, 500, pygame.Surface((100, 48))))
        e = creer_ennemi(x=10, y=436)
        for _ in range(300):
            e.update(plateformes)
        self.assertEqual(e.rect.bottom, 500)           # toujours sur la plateforme
        self.assertTrue(e.au_sol)

    def test_l_ennemi_ne_sort_pas_de_l_ecran(self):
        e = creer_ennemi(x=config.LARGEUR - 64, y=436)
        for _ in range(10):
            e.update(sol(y=500, largeur=config.LARGEUR + 200))
        self.assertLess(e.vitesse_x, 0)

    def test_l_ennemi_joue_l_animation_run(self):
        self.assertEqual(creer_ennemi().choisir_animation(), "run")


if __name__ == "__main__":
    unittest.main()
