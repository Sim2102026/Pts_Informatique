"""Tests de la classe Niveau."""
import unittest

import reglages  # pas de vraie fenêtre pendant les tests (voir reglages.py)

import config
from niveau import Niveau, CARTE

# Une toute petite carte pour les tests : facile à compter à la main
PETITE_CARTE = [
    "P..F.D",
    "..E...",
    "XXXXXX",
]


class TestNiveau(unittest.TestCase):
    def test_compte_les_blocs(self):
        self.assertEqual(len(Niveau(PETITE_CARTE).plateformes), 6)

    def test_compte_les_ennemis_fruits_et_arrivee(self):
        n = Niveau(PETITE_CARTE)
        self.assertEqual(len(n.ennemis), 1)
        self.assertEqual(len(n.pieces), 1)
        self.assertEqual(len(n.arrivee), 1)

    def test_le_niveau_est_colle_en_bas_de_l_ecran(self):
        n = Niveau(PETITE_CARTE)
        plus_bas = max(bloc.rect.bottom for bloc in n.plateformes)
        self.assertEqual(plus_bas, config.HAUTEUR)

    def test_position_des_blocs(self):
        n = Niveau(PETITE_CARTE)
        t = config.TAILLE_TUILE
        xs = sorted(bloc.rect.x for bloc in n.plateformes)
        self.assertEqual(xs, [0, t, 2 * t, 3 * t, 4 * t, 5 * t])

    def test_l_ennemi_est_pose_sur_le_sol(self):
        n = Niveau(PETITE_CARTE)
        ennemi = next(iter(n.ennemis))
        sol = min(bloc.rect.top for bloc in n.plateformes)
        self.assertEqual(ennemi.rect.bottom, sol)

    def test_position_de_depart_du_joueur(self):
        n = Niveau(PETITE_CARTE)
        t = config.TAILLE_TUILE
        decalage = config.HAUTEUR - 3 * t
        self.assertEqual(n.position_depart, (0, decalage + t - 64))

    def test_la_vraie_carte_est_rectangulaire(self):
        # Toutes les lignes ont la largeur du monde, independante de la fenetre.
        for ligne in CARTE:
            self.assertEqual(len(ligne), len(CARTE[0]))
        self.assertGreater(len(CARTE[0]) * config.TAILLE_TUILE, config.LARGEUR)

    def test_la_vraie_carte_a_un_depart_et_une_arrivee(self):
        texte = "".join(CARTE)
        self.assertEqual(texte.count("P"), 1)
        self.assertEqual(texte.count("T"), 1)
        self.assertEqual(texte.count("D"), 0)


if __name__ == "__main__":
    unittest.main()
