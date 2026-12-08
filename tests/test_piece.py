"""Tests de la classe fille Piece."""
import unittest

import reglages  # pas de vraie fenêtre pendant les tests (voir reglages.py)

import config
from entite import Entite
from piece import Piece, charger_animation_fruit
from aides import fausses_animations


def creer_piece():
    return Piece(100, 100, fausses_animations(noms=("idle",)))


class TestPiece(unittest.TestCase):
    def test_piece_est_une_entite(self):
        self.assertIsInstance(creer_piece(), Entite)

    def test_la_piece_ne_tombe_pas(self):
        # update() est redéfinie : pas de gravité
        p = creer_piece()
        for _ in range(60):
            p.update()
        self.assertEqual(p.rect.topleft, (100, 100))

    def test_la_piece_est_animee(self):
        p = creer_piece()
        p.update()
        self.assertEqual(p.index_image, 1)

    def test_la_piece_a_une_valeur(self):
        self.assertEqual(creer_piece().valeur, config.POINTS_FRUIT)

    def test_charger_le_vrai_fruit(self):
        animations = charger_animation_fruit("Apple")
        self.assertEqual(len(animations["idle"]), 17)      # 544 / 32


if __name__ == "__main__":
    unittest.main()
