"""Tests de la classe fille Joueur."""
import unittest

import reglages  # pas de vraie fenêtre pendant les tests (voir reglages.py)

import pygame

import config
from entite import Entite
from joueur import Joueur, charger_animations_personnage
from aides import fausses_animations, sol, FauxClavier
from piece import Piece
from ennemi import Ennemi


def creer_joueur(x=100, y=0):
    return Joueur(x, y, fausses_animations())


class TestJoueur(unittest.TestCase):
    def test_joueur_est_une_entite(self):
        # C'est LE test de l'héritage : un Joueur EST une Entite.
        self.assertIsInstance(creer_joueur(), Entite)

    def test_fleche_droite_fait_aller_a_droite(self):
        j = creer_joueur()
        j.lire_clavier(FauxClavier({pygame.K_RIGHT: True}))
        self.assertEqual(j.vitesse_x, config.VITESSE_JOUEUR)

    def test_fleche_gauche_fait_aller_a_gauche(self):
        j = creer_joueur()
        j.lire_clavier(FauxClavier({pygame.K_LEFT: True}))
        self.assertEqual(j.vitesse_x, -config.VITESSE_JOUEUR)

    def test_aucune_touche_le_joueur_s_arrete(self):
        j = creer_joueur()
        j.vitesse_x = 5
        j.lire_clavier(FauxClavier())
        self.assertEqual(j.vitesse_x, 0)

    def test_sauter_depuis_le_sol(self):
        j = creer_joueur()
        j.au_sol = True
        j.sauter()
        self.assertEqual(j.vitesse_y, -config.FORCE_SAUT)

    def test_pas_de_saut_en_l_air(self):
        j = creer_joueur()
        j.au_sol = False
        j.sauter()
        self.assertEqual(j.vitesse_y, 0)

    def test_choix_des_animations(self):
        j = creer_joueur()
        j.vitesse_x, j.vitesse_y = 0, 0
        self.assertEqual(j.choisir_animation(), "idle")
        j.vitesse_x = 5
        self.assertEqual(j.choisir_animation(), "run")
        j.vitesse_y = -10
        self.assertEqual(j.choisir_animation(), "jump")
        j.vitesse_y = 10
        self.assertEqual(j.choisir_animation(), "fall")

    def test_le_joueur_ne_sort_pas_de_l_ecran(self):
        j = creer_joueur(x=0, y=400)
        j.vitesse_x = -10
        j.update(sol())
        self.assertEqual(j.rect.left, 0)

    def test_charger_les_vraies_animations(self):
        animations = charger_animations_personnage("Ninja Frog")
        self.assertEqual(len(animations["run"]), 12)          # 384 / 32
        self.assertEqual(animations["idle"][0].get_size(), (64, 64))   # 32 x ECHELLE

    # ---------- Étape 3 : vies, score, ennemis ----------

    def test_le_joueur_commence_avec_3_vies_et_0_point(self):
        j = creer_joueur()
        self.assertEqual(j.vies, config.VIES_DEPART)
        self.assertEqual(j.score, 0)

    def test_ramasser_un_fruit_donne_des_points(self):
        j = creer_joueur()
        j.ramasser(Piece(0, 0, fausses_animations(noms=("idle",))))
        self.assertEqual(j.score, config.POINTS_FRUIT)

    def test_prendre_un_coup_enleve_une_vie(self):
        j = creer_joueur()
        j.prendre_un_coup()
        self.assertEqual(j.vies, config.VIES_DEPART - 1)

    def test_invincible_juste_apres_un_coup(self):
        j = creer_joueur()
        j.prendre_un_coup()
        j.prendre_un_coup()             # tout de suite après : ne compte pas
        self.assertEqual(j.vies, config.VIES_DEPART - 1)

    def test_l_invincibilite_finit_par_s_arreter(self):
        j = creer_joueur(y=400)
        j.prendre_un_coup()
        for _ in range(config.DUREE_INVINCIBLE):
            j.update(sol())
        self.assertEqual(j.invincible, 0)

    def test_ecraser_un_ennemi(self):
        j = creer_joueur()
        ennemi = Ennemi(0, 0, fausses_animations())
        groupe = pygame.sprite.Group(ennemi)
        j.ecraser(ennemi)
        self.assertEqual(len(groupe), 0)                         # l'ennemi a disparu
        self.assertEqual(j.score, config.POINTS_ENNEMI)
        self.assertLess(j.vitesse_y, 0)                          # le joueur rebondit

    def test_mort_quand_plus_de_vies(self):
        j = creer_joueur()
        j.vies = 0
        self.assertTrue(j.est_mort())

    # ---------- Étape 4 ----------
    def test_reapparaitre_apres_une_chute(self):
        j = creer_joueur(x=500, y=900)
        j.vitesse_y = 15
        j.reapparaitre(48, 100)
        self.assertEqual(j.rect.topleft, (48, 100))
        self.assertEqual(j.vies, config.VIES_DEPART - 1)
        self.assertEqual(j.vitesse_y, 0)


if __name__ == "__main__":
    unittest.main()
