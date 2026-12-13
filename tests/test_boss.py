"""Entrée réelle, combat, checkpoint et séparation des scènes."""
import unittest

import reglages  # pas de vraie fenêtre pendant les tests (voir reglages.py)

import pygame
import base_test            # base SQLite temporaire (jamais les vraies sauvegardes)
import config
import db
from jeu import Jeu
from salle_boss import SalleBoss


def tomber_sur_tete(jeu):
    boss = jeu.niveau.boss
    avant = jeu.joueur.rect.copy()
    avant.midbottom = (boss.rect.centerx, boss.rect.top - 2)
    jeu.joueur.rect.midbottom = (boss.rect.centerx, boss.rect.top + 5)
    jeu.joueur.vitesse_y = 7
    return boss.toucher_joueur(jeu.joueur, avant)


class TestBoss(unittest.TestCase):
    def setUp(self):
        # Lancée AVANT chaque test. Le jeu utilise une base SQLite temporaire,
        # vide au départ : les vraies sauvegardes ne sont jamais touchées.
        base_test.base_vierge()
        self.vraies_fonctions = []        # pour tout remettre en place après
        self.vrai_get_pressed = pygame.key.get_pressed
        self.jeu = Jeu()
        self.jeu.etat = "jeu"

    def tearDown(self):
        # Lancée APRÈS chaque test : on remet tout comme avant.
        pygame.key.get_pressed = self.vrai_get_pressed
        for module, nom, fonction in self.vraies_fonctions:
            setattr(module, nom, fonction)
        pygame.quit()

    def remplacer(self, module, nom, fausse_fonction):
        """Remplace une fonction (par ex. db.sauvegarder) par une fausse pendant
        un test, pour observer les appels sans écrire dans la base."""
        self.vraies_fonctions.append((module, nom, getattr(module, nom)))
        setattr(module, nom, fausse_fonction)

    def test_porte_exige_proximite_sol_et_touche_haut(self):
        self.assertFalse(self.jeu.commencer_entree())
        porte = next(iter(self.jeu.niveau.portes))
        self.jeu.joueur.rect.midbottom = porte.rect.midbottom
        self.jeu.joueur.au_sol = False
        self.assertFalse(self.jeu.commencer_entree())
        self.jeu.joueur.au_sol = True
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP))
        self.jeu.gerer_evenements()
        self.assertEqual(self.jeu.transition, 0)
        self.assertEqual(self.jeu.joueur.vitesse_y, 0)
        self.assertIs(porte.image, porte.images["open"])
        for _ in range(50):
            self.jeu.mettre_a_jour()
        self.assertIsInstance(self.jeu.niveau, SalleBoss)
        self.assertIsNone(self.jeu.transition)
        self.assertEqual(self.jeu.camera.offset_x, 0)

    def test_entree_conserve_score_et_vies_et_attend_le_joueur(self):
        self.jeu.joueur.score, self.jeu.joueur.vies = 120, 2
        self.jeu.entrer_salle_boss()
        self.assertEqual((self.jeu.joueur.score, self.jeu.joueur.vies), (120, 2))
        for _ in range(100):
            self.jeu.mettre_a_jour()
        self.assertEqual(self.jeu.niveau.boss.etat, "attente")
        self.jeu.joueur.rect.centerx = 330
        self.jeu.mettre_a_jour()
        self.assertTrue(self.jeu.niveau.declenche)
        self.assertEqual(self.jeu.niveau.boss.etat, "patrouille")
        self.assertFalse(self.jeu.niveau.arrivee)

    def test_cycle_attaque_borne_et_direction_verrouillee(self):
        self.jeu.entrer_salle_boss()
        boss = self.jeu.niveau.boss
        boss.activer()
        boss.update(0.91, self.jeu.joueur)
        self.assertTrue(boss.etat == "charge" and boss.direction == -1)
        self.jeu.joueur.rect.x = 850
        boss.update(0.66, self.jeu.joueur)
        self.assertTrue(boss.etat == "attaque" and boss.direction == -1)
        boss.update(0.71, self.jeu.joueur)
        self.assertTrue(boss.vulnerable)
        self.assertTrue(48 <= boss.rect.left and boss.rect.right <= 912)

    def test_corps_blesse_mais_invincibilite_evite_degats_en_chaine(self):
        self.jeu.entrer_salle_boss()
        boss = self.jeu.niveau.boss
        boss.activer()
        self.jeu.joueur.invincible = 0
        self.jeu.joueur.rect.center = boss.rect.center
        self.jeu.joueur.vitesse_y = 0
        for _ in range(10):
            boss.toucher_joueur(self.jeu.joueur, self.jeu.joueur.rect.copy())
        self.assertEqual(self.jeu.joueur.vies, 2)
        self.assertEqual(boss.vies, 3)

    def test_coup_valide_rebond_et_un_seul_point_de_vie(self):
        self.jeu.entrer_salle_boss()
        boss = self.jeu.niveau.boss
        boss.changer_etat("fatigue")
        self.assertTrue(tomber_sur_tete(self.jeu))
        self.assertTrue(boss.vies == 2 and boss.etat == "blesse")
        self.assertLess(self.jeu.joueur.vitesse_y, 0)
        self.assertFalse(tomber_sur_tete(self.jeu))
        self.assertEqual(boss.vies, 2)

    def test_pas_de_coup_en_remontant_ou_pendant_charge(self):
        self.jeu.entrer_salle_boss()
        boss = self.jeu.niveau.boss
        boss.changer_etat("charge")
        self.assertFalse(tomber_sur_tete(self.jeu))
        boss.changer_etat("fatigue")
        self.jeu.joueur.vitesse_y = -4
        self.assertFalse(boss.toucher_joueur(self.jeu.joueur, self.jeu.joueur.rect.copy()))
        self.assertEqual(boss.vies, 3)

    def test_un_vrai_saut_permet_de_toucher_la_tete(self):
        self.jeu.entrer_salle_boss()
        boss = self.jeu.niveau.boss
        self.jeu.niveau.declenche = True
        boss.changer_etat("fatigue")
        self.jeu.joueur.rect.midbottom = (boss.rect.centerx - 130, self.jeu.niveau.sol_y)
        self.jeu.joueur.au_sol = True
        self.jeu.joueur.invincible = 0
        self.jeu.joueur.sauter()
        for frame in range(60):
            touches = {pygame.K_LEFT: False, pygame.K_RIGHT: frame < 20}
            pygame.key.get_pressed = lambda: touches   # faux clavier (remis en place par tearDown)
            self.jeu.mettre_a_jour()
            if boss.vies == 2:
                self.assertEqual(self.jeu.joueur.vies, 3)
                self.assertLess(self.jeu.joueur.vitesse_y, 0)
                return
        self.fail("Le saut réel n'a pas atteint la tête du boss")

    def test_trois_coups_trophee_et_victoire(self):
        self.jeu.entrer_salle_boss()
        salle = self.jeu.niveau
        salle.declenche = True
        for _ in range(3):
            salle.boss.changer_etat("fatigue")
            self.assertTrue(tomber_sur_tete(self.jeu))
        self.assertEqual(salle.boss.vies, 0)
        self.assertFalse(salle.arrivee)
        salle.mettre_a_jour_boss(0.71, self.jeu.joueur, self.jeu.joueur.rect.copy())
        self.assertEqual(len(salle.arrivee), 1)
        salle.reveler_trophee()
        self.assertEqual(len(salle.arrivee), 1)
        self.jeu.joueur.rect.center = next(iter(salle.arrivee)).rect.center
        self.jeu.mettre_a_jour()
        self.assertTrue(self.jeu.etat == "fin" and self.jeu.menu.gagne)

    def test_rejouer_apres_mort_recommence_dans_la_salle(self):
        self.jeu.joueur.score = 140
        self.jeu.entrer_salle_boss()
        self.jeu.joueur.vies = 0
        self.jeu.mettre_a_jour()
        self.assertTrue(self.jeu.etat == "fin" and not self.jeu.menu.gagne)
        self.jeu.executer_action("Rejouer")
        self.assertTrue(self.jeu.scene == "salle_boss" and self.jeu.etat == "jeu")
        self.assertTrue(self.jeu.joueur.vies == 3 and self.jeu.joueur.score == 140)
        self.assertEqual(self.jeu.niveau.boss.vies, 3)
        self.assertFalse(self.jeu.niveau.declenche)

    def test_sauvegarde_room_et_recharge_checkpoint(self):
        self.jeu.joueur.score = 100
        self.jeu.entrer_salle_boss()
        self.jeu.joueur.rect.x = 800
        self.jeu.joueur.vies = 1
        self.jeu.sauvegarde_disponible = True
        self.jeu.slot_actif = 2
        captures = []
        self.remplacer(db, "sauvegarder", lambda slot, joueur, **kw:
                            captures.append((slot, joueur, kw)))
        self.assertTrue(self.jeu.sauvegarder_automatiquement())
        slot, joueur, kw = captures[0]
        self.assertEqual(kw["niveau"], "salle_boss")
        self.assertEqual(joueur.rect.topleft, self.jeu.niveau.position_depart)
        self.assertEqual(joueur.vies, 3)
        self.remplacer(db, "charger_sauvegarde", lambda slot:
                            dict(niveau="salle_boss", score=100, x=800, y=500, vies=1))
        self.assertTrue(self.jeu.selectionner_sauvegarde(2))
        self.assertTrue(self.jeu.scene == "salle_boss" and self.jeu.joueur.vies == 3)
        self.assertTrue(self.jeu.niveau.boss.vies == 3 and not self.jeu.niveau.declenche)

    def test_sauvegarde_salle_boss_dans_la_vraie_base_sqlite(self):
        # Même scénario, mais avec la vraie base SQLite temporaire (sans fausses fonctions).
        self.jeu.joueur.score = 100
        self.jeu.entrer_salle_boss()
        self.jeu.slot_actif = 2
        self.assertTrue(self.jeu.sauvegarder_automatiquement())
        s = db.charger_sauvegarde(2)
        self.assertEqual(s["niveau"], "salle_boss")
        self.assertEqual(s["vies"], 3)                         # checkpoint : vies pleines
        self.assertEqual((s["x"], s["y"]), self.jeu.niveau.position_depart)
        self.assertTrue(self.jeu.selectionner_sauvegarde(2))
        self.assertEqual(self.jeu.scene, "salle_boss")
        self.assertEqual(self.jeu.niveau.boss.vies, 3)

    def test_boss_vaincu_dans_la_vraie_base_sqlite(self):
        self.jeu.entrer_salle_boss()
        self.jeu.niveau.boss.vies = 0
        self.jeu.joueur.score = 400
        self.jeu.slot_actif = 1
        self.assertTrue(self.jeu.sauvegarder_automatiquement())
        self.assertEqual(db.charger_sauvegarde(1)["niveau"], "boss_vaincu")
        self.assertTrue(self.jeu.selectionner_sauvegarde(1))
        self.assertEqual(self.jeu.niveau.boss.etat, "vaincu")
        self.assertEqual(len(self.jeu.niveau.arrivee), 1)

    def test_sauvegarde_boss_vaincu_ne_ressuscite_pas(self):
        self.jeu.sauvegarde_disponible = True
        self.remplacer(db, "charger_sauvegarde", lambda slot:
                            dict(niveau="boss_vaincu", score=400, x=96, y=528, vies=3))
        self.assertTrue(self.jeu.selectionner_sauvegarde(1))
        self.assertEqual(self.jeu.niveau.boss.etat, "vaincu")
        self.assertEqual(len(self.jeu.niveau.arrivee), 1)
        self.assertEqual(self.jeu.joueur.score, 400)

    def test_dessiner_tous_les_etats_du_boss(self):
        self.jeu.entrer_salle_boss()
        self.jeu.niveau.declenche = True
        for etat in ("attente", "patrouille", "charge", "attaque", "fatigue", "blesse", "mort", "vaincu"):
            self.jeu.niveau.boss.changer_etat(etat)
            self.jeu.niveau.boss.animer()
            # attente n'est affichée que dans la zone sûre.
            self.jeu.niveau.declenche = etat != "attente"
            self.jeu.dessiner()


if __name__ == "__main__":
    unittest.main()
