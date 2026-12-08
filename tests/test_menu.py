"""Tests des classes Menu, MenuAccueil et MenuFin."""
import unittest

import reglages  # pas de vraie fenêtre pendant les tests (voir reglages.py)

import pygame

from menu import Menu, MenuAccueil, MenuFin


class TestMenu(unittest.TestCase):
    def test_la_premiere_option_est_selectionnee_au_depart(self):
        self.assertEqual(Menu("Titre", ["A", "B"]).selection, 0)

    def test_fleche_bas_passe_a_l_option_suivante(self):
        m = Menu("Titre", ["A", "B", "C"])
        m.gerer_touche(pygame.K_DOWN)
        self.assertEqual(m.selection, 1)

    def test_apres_la_derniere_option_on_revient_au_debut(self):
        m = Menu("Titre", ["A", "B"])
        m.gerer_touche(pygame.K_DOWN)
        m.gerer_touche(pygame.K_DOWN)
        self.assertEqual(m.selection, 0)

    def test_fleche_haut_depuis_le_debut_va_a_la_fin(self):
        m = Menu("Titre", ["A", "B", "C"])
        m.gerer_touche(pygame.K_UP)
        self.assertEqual(m.selection, 2)

    def test_entree_renvoie_l_option_choisie(self):
        m = Menu("Titre", ["A", "B"])
        m.gerer_touche(pygame.K_DOWN)
        self.assertEqual(m.gerer_touche(pygame.K_RETURN), "B")

    def test_une_autre_touche_ne_choisit_rien(self):
        self.assertIsNone(Menu("Titre", ["A"]).gerer_touche(pygame.K_a))

    def test_menu_accueil_est_un_menu(self):
        m = MenuAccueil()
        self.assertIsInstance(m, Menu)
        self.assertEqual(m.options, ["Jouer", "Sauvegardes", "Quitter"])
        self.assertGreater(len(m.lignes_infos()), 0)      # redéfinie : affiche les commandes

    def test_menu_fin_victoire(self):
        m = MenuFin(gagne=True, score=120)
        self.assertIsInstance(m, Menu)
        self.assertIn("gagné", m.titre)
        self.assertEqual(m.lignes_infos(), ["Score : 120"])

    def test_menu_fin_defaite(self):
        self.assertEqual(MenuFin(gagne=False, score=0).titre, "Perdu...")

    def test_dessiner_ne_plante_pas(self):
        pygame.init()
        ecran = pygame.Surface((960, 640))
        MenuFin(True, 50).dessiner(ecran)     # si ça plante, le test échoue


if __name__ == "__main__":
    unittest.main()
