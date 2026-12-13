"""Tests des classes Menu, MenuAccueil et MenuFin."""
import unittest
from datetime import datetime

import reglages  # pas de vraie fenêtre pendant les tests (voir reglages.py)

import pygame

from menu import Menu, MenuAccueil, MenuFin, MenuSauvegardes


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


def slots_de_test():
    """Slot 2 occupé, les quatre autres vides."""
    return {
        1: None,
        2: {"slot": 2, "x": 96, "y": 300, "vies": 3, "score": 120,
            "niveau": "niveau_1", "gagne": False,
            "updated_at": datetime(2026, 12, 13, 15, 30)},
        3: None, 4: None, 5: None,
    }


class TestMenuSauvegardes(unittest.TestCase):
    def test_menu_sauvegardes_est_un_menu(self):
        self.assertIsInstance(MenuSauvegardes(slots_de_test()), Menu)

    def test_six_options_cinq_slots_et_retour(self):
        m = MenuSauvegardes(slots_de_test())
        self.assertEqual(len(m.options), 6)
        self.assertEqual(m.options[-1], "Retour")

    def test_un_slot_vide_affiche_vide(self):
        m = MenuSauvegardes(slots_de_test())
        self.assertIn("Vide", m.options[0])

    def test_un_slot_occupe_affiche_niveau_score_et_date(self):
        texte = MenuSauvegardes(slots_de_test()).options[1]
        self.assertIn("Slot 2", texte)
        self.assertIn("niveau_1", texte)
        self.assertIn("120 pts", texte)
        self.assertIn("13/12 15:30", texte)

    def test_la_selection_de_depart_est_modifiable(self):
        self.assertEqual(MenuSauvegardes(slots_de_test()).selection, 0)
        self.assertEqual(MenuSauvegardes(slots_de_test(), selection=3).selection, 3)

    def test_la_selection_de_depart_ne_depasse_pas_la_liste(self):
        self.assertEqual(MenuSauvegardes(slots_de_test(), selection=99).selection, 5)

    def test_entree_renvoie_le_texte_du_slot(self):
        m = MenuSauvegardes(slots_de_test())
        m.gerer_touche(pygame.K_DOWN)
        self.assertTrue(m.gerer_touche(pygame.K_RETURN).startswith("Slot 2"))

    def test_ligne_d_aide_par_defaut(self):
        lignes = MenuSauvegardes(slots_de_test()).lignes_infos()
        self.assertEqual(len(lignes), 1)
        self.assertIn("Entrée", lignes[0])

    def test_le_message_remplace_la_ligne_d_aide(self):
        m = MenuSauvegardes(slots_de_test(), message="Slot 2 effacé")
        self.assertEqual(m.lignes_infos(), ["Slot 2 effacé"])

    def test_dessiner_ne_plante_pas(self):
        pygame.init()
        ecran = pygame.Surface((960, 640))
        MenuSauvegardes(slots_de_test()).dessiner(ecran)
        MenuSauvegardes(slots_de_test(), 1, "Message").dessiner(ecran)


if __name__ == "__main__":
    unittest.main()
