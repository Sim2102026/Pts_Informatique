"""Tests de la classe Jeu."""
import unittest

import reglages  # pas de vraie fenêtre pendant les tests (voir reglages.py)

import pygame

import base_test            # base SQLite temporaire (jamais les vraies sauvegardes)
import config
import db
from jeu import Jeu
from joueur import Joueur
from niveau import Niveau
from menu import MenuAccueil, MenuFin, MenuSauvegardes
from types import SimpleNamespace


def appuyer(touche):
    """Simule l'appui sur une touche du clavier."""
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=touche))


class JeuDeTest(unittest.TestCase):
    """Classe mère des deux classes de test ci-dessous : elle prépare un jeu
    tout neuf. Son nom ne commence pas par "Test", et elle n'a aucun test."""

    def setUp(self):
        # setUp est lancée AVANT chaque test : chaque test a un jeu tout neuf
        # et une base de sauvegardes vide.
        base_test.base_vierge()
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


def sauver(slot, score=50, niveau="niveau_1"):
    """Écrit directement une sauvegarde dans la base de test."""
    joueur = SimpleNamespace(rect=pygame.Rect(96, 300, 64, 64), vies=3, score=score)
    db.sauvegarder(slot, joueur, niveau=niveau)


class TestSauvegardes(JeuDeTest):
    """Liste des slots : ouverture, chargement, effacement avec Suppr."""

    def ouvrir_liste(self):
        self.jeu.executer_action("Sauvegardes")

    def presser(self, touche):
        appuyer(touche)
        self.jeu.gerer_evenements()

    # ---------- Ouverture ----------
    def test_la_base_est_disponible_sans_configuration(self):
        self.assertTrue(self.jeu.sauvegarde_disponible)

    def test_ouvrir_la_liste_affiche_les_cinq_slots(self):
        sauver(2)
        self.ouvrir_liste()
        self.assertEqual(self.jeu.etat, "slots")
        self.assertIsInstance(self.jeu.menu, MenuSauvegardes)
        self.assertIn("Vide", self.jeu.menu.options[0])
        self.assertIn("Slot 2", self.jeu.menu.options[1])
        self.assertNotIn("Vide", self.jeu.menu.options[1])

    def test_charger_un_slot_restaure_le_score(self):
        sauver(3, score=250)
        self.jeu.selectionner_sauvegarde(3)
        self.assertEqual(self.jeu.etat, "jeu")
        self.assertEqual(self.jeu.slot_actif, 3)
        self.assertEqual(self.jeu.joueur.score, 250)

    def test_la_sauvegarde_automatique_n_ecrit_que_le_slot_actif(self):
        sauver(1, score=10)
        sauver(2, score=20)
        self.jeu.selectionner_sauvegarde(2)
        self.jeu.joueur.score = 999
        self.assertTrue(self.jeu.sauvegarder_automatiquement())
        self.assertEqual(db.charger_sauvegarde(2)["score"], 999)
        self.assertEqual(db.charger_sauvegarde(1)["score"], 10)

    # ---------- Effacement ----------
    def test_suppr_demande_d_abord_une_confirmation(self):
        sauver(2)
        self.ouvrir_liste()
        self.jeu.menu.selection = 1
        self.presser(pygame.K_DELETE)
        self.assertIsNotNone(db.charger_sauvegarde(2))        # pas encore effacé
        self.assertIn("encore", self.jeu.menu.message)
        self.assertEqual(self.jeu.slot_a_effacer, 2)

    def test_deux_pressions_sur_suppr_effacent_le_slot(self):
        sauver(2)
        self.ouvrir_liste()
        self.jeu.menu.selection = 1
        self.presser(pygame.K_DELETE)
        self.presser(pygame.K_DELETE)
        self.assertIsNone(db.charger_sauvegarde(2))
        self.assertIn("Vide", self.jeu.menu.options[1])       # liste rafraîchie
        self.assertIn("effacé", self.jeu.menu.message)
        self.assertEqual(self.jeu.menu.selection, 1)          # la sélection reste
        self.assertEqual(self.jeu.etat, "slots")

    def test_retour_arriere_efface_aussi(self):
        sauver(4)
        self.ouvrir_liste()
        self.jeu.menu.selection = 3
        self.presser(pygame.K_BACKSPACE)
        self.presser(pygame.K_BACKSPACE)
        self.assertIsNone(db.charger_sauvegarde(4))

    def test_une_autre_touche_annule_la_demande(self):
        sauver(2)
        self.ouvrir_liste()
        self.jeu.menu.selection = 1
        self.presser(pygame.K_DELETE)
        self.presser(pygame.K_DOWN)                           # annule
        self.assertIsNone(self.jeu.slot_a_effacer)
        self.assertEqual(self.jeu.menu.message, "")
        self.jeu.menu.selection = 1
        self.presser(pygame.K_DELETE)                         # demande à nouveau
        self.assertIsNotNone(db.charger_sauvegarde(2))

    def test_changer_de_slot_entre_les_deux_pressions_n_efface_rien(self):
        sauver(1)
        sauver(2)
        self.ouvrir_liste()
        self.jeu.menu.selection = 0
        self.presser(pygame.K_DELETE)                         # demande pour le slot 1
        self.jeu.menu.selection = 1                           # on change de slot
        self.presser(pygame.K_DELETE)                         # simple nouvelle demande
        self.assertIsNotNone(db.charger_sauvegarde(1))
        self.assertIsNotNone(db.charger_sauvegarde(2))

    def test_effacer_un_slot_ne_touche_pas_les_autres(self):
        for slot in (1, 2, 3):
            sauver(slot, score=slot)
        self.ouvrir_liste()
        self.jeu.menu.selection = 1
        self.presser(pygame.K_DELETE)
        self.presser(pygame.K_DELETE)
        self.assertEqual(db.charger_sauvegarde(1)["score"], 1)
        self.assertEqual(db.charger_sauvegarde(3)["score"], 3)

    def test_effacer_un_slot_vide_ne_fait_rien(self):
        self.ouvrir_liste()
        self.jeu.menu.selection = 0
        self.presser(pygame.K_DELETE)
        self.assertIn("vide", self.jeu.menu.message)
        self.assertIsNone(self.jeu.slot_a_effacer)

    def test_suppr_sur_retour_ne_fait_rien(self):
        sauver(1)
        self.ouvrir_liste()
        self.jeu.menu.selection = 5                           # la ligne "Retour"
        self.presser(pygame.K_DELETE)
        self.presser(pygame.K_DELETE)
        self.assertIsNotNone(db.charger_sauvegarde(1))
        self.assertEqual(self.jeu.etat, "slots")

    def test_effacer_le_slot_actif_empeche_sa_recreation(self):
        sauver(2, score=40)
        self.jeu.selectionner_sauvegarde(2)                   # on joue dans le slot 2
        self.assertTrue(self.jeu.ouvrir_menu_sauvegardes(depuis_jeu=True))
        self.jeu.menu.selection = 1
        self.presser(pygame.K_DELETE)
        self.presser(pygame.K_DELETE)
        self.assertIsNone(self.jeu.slot_actif)
        self.assertIn("S :", self.jeu.menu.message)           # conseil pour sauvegarder ailleurs
        self.jeu.reprendre_partie()
        self.assertFalse(self.jeu.sauvegarder_automatiquement())
        self.assertIsNone(db.charger_sauvegarde(2))           # pas recréé

    def test_on_peut_sauvegarder_dans_un_autre_slot_apres_l_effacement(self):
        sauver(2)
        self.jeu.selectionner_sauvegarde(2)
        self.jeu.ouvrir_menu_sauvegardes(depuis_jeu=True)
        self.jeu.menu.selection = 1
        self.presser(pygame.K_DELETE)
        self.presser(pygame.K_DELETE)
        self.jeu.menu.selection = 4                           # slot 5
        self.presser(pygame.K_s)                              # S : sauvegarder ici
        self.assertIsNotNone(db.charger_sauvegarde(5))
        self.assertIsNone(db.charger_sauvegarde(2))
        self.assertEqual(self.jeu.etat, "jeu")

    def test_dessiner_la_liste_avec_un_message(self):
        sauver(2)
        self.ouvrir_liste()
        self.jeu.menu.selection = 1
        self.presser(pygame.K_DELETE)
        self.jeu.dessiner()


if __name__ == "__main__":
    unittest.main()
