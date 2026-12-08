"""Tests de la classe Jeu."""
import unittest

import reglages  # pas de vraie fenêtre pendant les tests (voir reglages.py)

import pygame

import config
from jeu import Jeu
from joueur import Joueur
from niveau import Niveau
from menu import MenuAccueil, MenuFin


def appuyer(touche):
    """Simule l'appui sur une touche du clavier."""
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=touche))


class JeuDeTest(unittest.TestCase):
    """Classe mère des deux classes de test ci-dessous : elle prépare un jeu
    tout neuf. Son nom ne commence pas par "Test", et elle n'a aucun test."""

    def setUp(self):
        # setUp est lancée AVANT chaque test : chaque test a un jeu tout neuf.
        self.jeu = Jeu()

    def tearDown(self):
        # tearDown est lancée APRÈS chaque test : on ferme proprement pygame.
        pygame.quit()


class TestJeu(JeuDeTest):
    """Tests du jeu quand on est encore sur le menu d'accueil."""

    # ---------- Fenêtre et événements ----------
    def test_la_fenetre_a_la_bonne_taille(self):
        self.assertEqual(self.jeu.ecran.get_size(), (config.LARGEUR, config.HAUTEUR))

    def test_cliquer_sur_la_croix_arrete_le_jeu(self):
        pygame.event.post(pygame.event.Event(pygame.QUIT))
        self.jeu.gerer_evenements()
        self.assertFalse(self.jeu.en_cours)

    def test_echap_arrete_le_jeu(self):
        appuyer(pygame.K_ESCAPE)
        self.jeu.gerer_evenements()
        self.assertFalse(self.jeu.en_cours)

    # ---------- Menus ----------
    def test_le_jeu_commence_sur_le_menu_d_accueil(self):
        self.assertEqual(self.jeu.etat, "accueil")
        self.assertIsInstance(self.jeu.menu, MenuAccueil)

    def test_entree_sur_jouer_lance_la_partie(self):
        appuyer(pygame.K_RETURN)
        self.jeu.gerer_evenements()
        self.assertEqual(self.jeu.etat, "slots")
        appuyer(pygame.K_RETURN)
        self.jeu.gerer_evenements()
        self.assertEqual(self.jeu.etat, "jeu")

    def test_choisir_quitter_ferme_le_jeu(self):
        appuyer(pygame.K_DOWN)
        appuyer(pygame.K_DOWN)
        appuyer(pygame.K_RETURN)
        self.jeu.gerer_evenements()
        self.assertFalse(self.jeu.en_cours)

    def test_dans_le_menu_le_jeu_est_en_pause(self):
        avant = self.jeu.joueur.rect.topleft
        for _ in range(30):
            self.jeu.mettre_a_jour()
        self.assertEqual(self.jeu.joueur.rect.topleft, avant)

    def test_dessiner_ne_plante_pas_dans_chaque_etat(self):
        self.jeu.dessiner()                     # accueil
        self.jeu.executer_action("Jouer")
        self.jeu.dessiner()                     # jeu
        self.jeu.finir_partie(gagne=True)
        self.jeu.dessiner()                     # fin


class TestPartie(JeuDeTest):
    """Tests pendant une partie : en plus, on choisit tout de suite la sauvegarde 1."""

    def setUp(self):
        super().setUp()                     # crée le jeu (setUp de JeuDeTest)
        self.jeu.selectionner_sauvegarde(1)

    # ---------- Partie ----------
    def test_le_jeu_contient_un_niveau_et_un_joueur(self):
        self.assertIsInstance(self.jeu.niveau, Niveau)
        self.assertIsInstance(self.jeu.joueur, Joueur)

    def test_le_joueur_commence_a_la_case_depart(self):
        self.assertEqual(self.jeu.joueur.rect.topleft, self.jeu.niveau.position_depart)

    def test_le_joueur_finit_par_tomber_sur_le_sol(self):
        for _ in range(60):
            self.jeu.mettre_a_jour()
        self.assertTrue(self.jeu.joueur.au_sol)

    def test_espace_fait_sauter_le_joueur(self):
        for _ in range(60):
            self.jeu.mettre_a_jour()
        appuyer(pygame.K_SPACE)
        self.jeu.gerer_evenements()
        self.assertLess(self.jeu.joueur.vitesse_y, 0)

    def test_toucher_un_fruit_le_ramasse(self):
        piece = next(iter(self.jeu.niveau.pieces))
        nb_avant = len(self.jeu.niveau.pieces)
        self.jeu.joueur.rect.center = piece.rect.center
        self.jeu.verifier_collisions()
        self.assertEqual(len(self.jeu.niveau.pieces), nb_avant - 1)
        self.assertEqual(self.jeu.joueur.score, config.POINTS_FRUIT)

    def test_toucher_un_ennemi_de_cote_fait_perdre_une_vie(self):
        ennemi = next(iter(self.jeu.niveau.ennemis))
        self.jeu.joueur.vitesse_y = 0
        self.jeu.joueur.rect.center = ennemi.rect.center
        self.jeu.verifier_collisions()
        self.assertEqual(self.jeu.joueur.vies, config.VIES_DEPART - 1)

    def test_tomber_sur_un_ennemi_l_ecrase(self):
        ennemi = next(iter(self.jeu.niveau.ennemis))
        nb_avant = len(self.jeu.niveau.ennemis)
        self.jeu.joueur.vitesse_y = 5
        self.jeu.joueur.rect.midbottom = (ennemi.rect.centerx, ennemi.rect.top + 10)
        self.jeu.verifier_collisions()
        self.assertEqual(len(self.jeu.niveau.ennemis), nb_avant - 1)

    def test_tomber_dans_un_trou_fait_perdre_une_vie(self):
        self.jeu.joueur.rect.top = config.HAUTEUR + 10
        self.jeu.mettre_a_jour()
        self.assertEqual(self.jeu.joueur.vies, config.VIES_DEPART - 1)
        self.assertEqual(self.jeu.joueur.rect.topleft, self.jeu.niveau.position_depart)

    # ---------- Fin de partie ----------
    def test_toucher_le_trophee_fait_gagner(self):
        self.jeu.entrer_salle_boss()
        self.jeu.niveau.boss.vies = 0
        self.jeu.niveau.boss.changer_etat("vaincu")
        self.jeu.niveau.declenche = True
        self.jeu.niveau.reveler_trophee()
        trophee = next(iter(self.jeu.niveau.arrivee))
        self.jeu.joueur.rect.center = trophee.rect.center
        self.jeu.mettre_a_jour()
        self.assertEqual(self.jeu.etat, "fin")
        self.assertIsInstance(self.jeu.menu, MenuFin)
        self.assertTrue(self.jeu.menu.gagne)

    def test_plus_de_vies_fait_perdre(self):
        self.jeu.joueur.vies = 0
        self.jeu.mettre_a_jour()
        self.assertEqual(self.jeu.etat, "fin")
        self.assertFalse(self.jeu.menu.gagne)

    def test_rejouer_remet_tout_a_zero(self):
        self.jeu.joueur.score = 999
        self.jeu.finir_partie(gagne=False)
        self.jeu.executer_action("Rejouer")
        self.assertEqual(self.jeu.etat, "jeu")
        self.assertEqual(self.jeu.joueur.score, 0)
        self.assertEqual(self.jeu.joueur.vies, config.VIES_DEPART)


if __name__ == "__main__":
    unittest.main()
