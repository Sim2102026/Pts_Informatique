"""Tests de la classe Plateforme."""
import unittest

import reglages  # pas de vraie fenêtre pendant les tests (voir reglages.py)

import pygame

from plateforme import Plateforme


class TestPlateforme(unittest.TestCase):
    def test_plateforme_a_la_bonne_position(self):
        p = Plateforme(96, 48, pygame.Surface((48, 48)))
        self.assertEqual(p.rect.topleft, (96, 48))

    def test_plateforme_a_la_taille_de_son_image(self):
        p = Plateforme(0, 0, pygame.Surface((48, 48)))
        self.assertEqual(p.rect.size, (48, 48))


if __name__ == "__main__":
    unittest.main()
