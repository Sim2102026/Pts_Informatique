"""Tests de la classe Arrivee."""
import unittest

import reglages  # pas de vraie fenêtre pendant les tests (voir reglages.py)

import pygame

from arrivee import Arrivee


class TestArrivee(unittest.TestCase):
    def test_arrivee_a_la_bonne_position(self):
        a = Arrivee(100, 200, pygame.Surface((64, 64)))
        self.assertEqual(a.rect.topleft, (100, 200))

    def test_arrivee_charge_le_drapeau_de_l_asset(self):
        a = Arrivee(0, 0)
        self.assertEqual(a.image.get_size(), (64, 64))


if __name__ == "__main__":
    unittest.main()
