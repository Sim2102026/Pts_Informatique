"""Tests du défilement et de la séparation monde/écran."""
import unittest

import reglages  # pas de vraie fenêtre pendant les tests (voir reglages.py)

import pygame
import base_test            # base SQLite temporaire (jamais les vraies sauvegardes)
import config
from camera import Camera
from niveau import Niveau
from jeu import Jeu


class TestCameraLongue(unittest.TestCase):
    def setUp(self):
        base_test.base_vierge()      # aucune ancienne sauvegarde ne perturbe le test

    def test_camera_seuil_centre_et_bords(self):
        cible = type("Cible", (), {"rect": pygame.Rect(0, 0, 64, 64)})()
        camera = Camera(960, 7680)
        cible.rect.centerx = 480
        camera.update(cible)
        self.assertEqual(camera.offset_x, 0)
        cible.rect.centerx = 1200
        camera.update(cible)
        self.assertEqual(camera.offset_x, 720)
        self.assertEqual(camera.appliquer(cible.rect).centerx, 480)
        cible.rect.centerx = 7680
        camera.update(cible)
        self.assertEqual(camera.offset_x, 6720)
        cible.rect.centerx = 200
        camera.update(cible)
        self.assertEqual(camera.offset_x, 0)

    def test_camera_ne_modifie_pas_les_collisions(self):
        camera = Camera(960, 7680)
        camera.offset_x = 1500
        rect = pygame.Rect(1800, 300, 50, 50)
        avant = rect.copy()
        self.assertEqual(camera.appliquer(rect).x, 300)
        self.assertEqual(rect, avant)

    def test_carte_plus_courte_que_ecran(self):
        camera = Camera(960, 400)
        cible = type("Cible", (), {"rect": pygame.Rect(350, 0, 50, 50)})()
        camera.update(cible)
        self.assertEqual(camera.offset_x, 0)

    def test_joueur_et_ennemis_peuvent_depasser_le_premier_ecran(self):
        jeu = Jeu()
        jeu.selectionner_sauvegarde(1)
        jeu.joueur.rect.x = 2000
        jeu.joueur.update(jeu.niveau.plateformes)
        self.assertEqual(jeu.joueur.rect.x, 2000)
        ennemi = next(iter(jeu.niveau.ennemis))
        ennemi.rect.x = 2000
        ennemi.vitesse_x = 2
        ennemi.update(pygame.sprite.Group())
        self.assertEqual(ennemi.vitesse_x, 2)

    def test_largeur_arrivee_et_reset_camera(self):
        jeu = Jeu()
        jeu.selectionner_sauvegarde(1)
        self.assertEqual(jeu.niveau.largeur, 7680)
        self.assertEqual(len(jeu.niveau.portes), 1)
        self.assertEqual(len(jeu.niveau.arrivee), 0)
        jeu.joueur.rect.x = 4000
        jeu.camera.update(jeu.joueur)
        self.assertGreater(jeu.camera.offset_x, 0)
        jeu.executer_action("Rejouer")
        self.assertEqual(jeu.camera.offset_x, 0)

    def test_chute_revient_au_depart_avec_camera(self):
        jeu = Jeu()
        jeu.selectionner_sauvegarde(1)
        jeu.joueur.rect.topleft = (4000, config.HAUTEUR + 50)
        jeu.camera.update(jeu.joueur)
        jeu.mettre_a_jour()
        self.assertEqual(jeu.joueur.vies, 2)
        self.assertEqual(jeu.joueur.rect.topleft, jeu.niveau.position_depart)
        self.assertEqual(jeu.camera.offset_x, 0)

    def test_la_porte_ne_fait_pas_gagner_automatiquement(self):
        jeu = Jeu()
        jeu.selectionner_sauvegarde(1)
        porte = next(iter(jeu.niveau.portes))
        jeu.joueur.rect.midbottom = porte.rect.midbottom
        jeu.mettre_a_jour()
        self.assertTrue(jeu.etat == "jeu" and jeu.scene == "niveau_1")
        self.assertGreater(jeu.camera.offset_x, 0)

    def test_dessin_apres_defilement_garde_les_rects(self):
        jeu = Jeu()
        jeu.selectionner_sauvegarde(1)
        jeu.joueur.rect.x = 3500
        jeu.camera.update(jeu.joueur)
        rects = [s.rect.copy() for s in jeu.niveau.plateformes]
        jeu.dessiner()
        self.assertEqual(rects, [s.rect for s in jeu.niveau.plateformes])

    def test_soin_hors_premier_ecran_et_plein_de_vies(self):
        jeu = Jeu()
        jeu.selectionner_sauvegarde(1)
        soin = next(iter(jeu.niveau.soins))
        self.assertGreater(soin.rect.x, config.LARGEUR)
        jeu.joueur.rect.center = soin.rect.center
        jeu.camera.update(jeu.joueur)
        jeu.verifier_collisions()
        self.assertTrue(soin.alive() and jeu.joueur.vies == 3)
        jeu.joueur.vies = 2
        jeu.verifier_collisions()
        self.assertTrue(jeu.joueur.vies == 3 and not soin.alive())
        jeu.verifier_collisions()
        self.assertEqual(jeu.joueur.vies, 3)

    def test_soin_ne_ressuscite_pas_et_reapparait_au_rejeu(self):
        jeu = Jeu()
        jeu.selectionner_sauvegarde(1)
        self.assertEqual(len(jeu.niveau.soins), 5)
        soin = next(iter(jeu.niveau.soins))
        jeu.joueur.vies = 0
        self.assertTrue(not soin.ramasser(jeu.joueur) and soin.alive())
        jeu.joueur.vies = 1
        self.assertTrue(soin.ramasser(jeu.joueur) and jeu.joueur.vies == 2)
        jeu.executer_action("Rejouer")
        self.assertTrue(len(jeu.niveau.soins) == 5 and jeu.joueur.vies == 3)

    def test_soin_flottant_et_collision_reste_dans_le_monde(self):
        jeu = Jeu()
        soin = next(iter(jeu.niveau.soins))
        avant = soin.rect.copy()
        soin.update(0.4)
        self.assertNotEqual(soin.rect.centery, avant.centery)
        self.assertEqual(soin.rect.centerx, avant.centerx)
        jeu.camera.offset_x = 1000
        jeu.niveau.dessiner(jeu.ecran, jeu.camera)
        self.assertEqual(soin.rect.centerx, avant.centerx)

    def test_parcours_complet_sans_ennemis_avec_physique_reelle(self):
        # Vérifie les distances de saut ; les ennemis sont couverts séparément.
        jeu = Jeu()
        joueur = jeu.joueur
        for _ in range(2200):
            if joueur.au_sol:
                obstacle = pygame.Rect(joueur.rect.right + 1, joueur.rect.top,
                                       20, joueur.rect.height - 2)
                sol_devant = pygame.Rect(joueur.rect.right + 20, joueur.rect.bottom, 1, 4)
                mur = any(obstacle.colliderect(b.rect) for b in jeu.niveau.plateformes)
                trou = not any(sol_devant.colliderect(b.rect) for b in jeu.niveau.plateformes)
                if mur or trou:
                    joueur.sauter()
            joueur.vitesse_x = config.VITESSE_JOUEUR
            joueur.update(jeu.niveau.plateformes)
            self.assertLessEqual(joueur.rect.top, config.HAUTEUR)
            if joueur.rect.x > 7500:
                return
        raise AssertionError("Le parcours automatique n'a pas atteint l'arrivee")


if __name__ == "__main__":
    unittest.main()
