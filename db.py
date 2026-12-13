"""Sauvegardes du Platformer dans une base SQLite locale (cinq emplacements).

SQLite est intégré à Python (module `sqlite3`) : rien à installer, aucun
serveur à lancer, aucun identifiant à saisir. La base est un simple fichier
créé automatiquement au premier lancement du jeu.
"""
import os
import sqlite3
import sys
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS sauvegardes (
    slot INTEGER PRIMARY KEY CHECK (slot BETWEEN 1 AND 5),
    x INTEGER NOT NULL,
    y INTEGER NOT NULL,
    vies INTEGER NOT NULL CHECK (vies >= 0),
    score INTEGER NOT NULL CHECK (score >= 0),
    niveau TEXT NOT NULL DEFAULT 'niveau_1',
    gagne INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);
"""


def dossier_donnees():
    """Dossier de données de l'utilisateur, selon le système."""
    if os.name == "nt":
        racine = Path(os.getenv("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    elif sys.platform == "darwin":
        racine = Path.home() / "Library" / "Application Support"
    else:
        racine = Path(os.getenv("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    dossier = racine / "Platformer"
    dossier.mkdir(parents=True, exist_ok=True)
    return dossier


def chemin_base():
    # Variable facultative, pratique pour les tests : PLATFORMER_DB=chemin.db
    return Path(os.getenv("PLATFORMER_DB") or dossier_donnees() / "platformer.db")


@contextmanager
def connexion():
    conn = sqlite3.connect(chemin_base())
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def initialiser_base():
    """Crée le fichier et la table s'ils n'existent pas encore."""
    with connexion() as conn:
        conn.execute(CREATE_TABLE_SQL)


def _en_dictionnaire(ligne):
    try:
        date = datetime.fromisoformat(ligne[7])
    except (TypeError, ValueError):
        date = ligne[7]
    return {
        "slot": ligne[0], "x": ligne[1], "y": ligne[2], "vies": ligne[3],
        "score": ligne[4], "niveau": ligne[5], "gagne": bool(ligne[6]),
        "updated_at": date,
    }


def lister_sauvegardes():
    """Retourne toujours les cinq slots, avec None pour les emplacements vides."""
    resultat = {slot: None for slot in range(1, 6)}
    with connexion() as conn:
        lignes = conn.execute(
            "SELECT slot, x, y, vies, score, niveau, gagne, updated_at "
            "FROM sauvegardes ORDER BY slot"
        ).fetchall()
    for ligne in lignes:
        resultat[ligne[0]] = _en_dictionnaire(ligne)
    return resultat


def charger_sauvegarde(slot):
    """Charge un slot (1 à 5), ou renvoie None s'il est vide."""
    _verifier_slot(slot)
    with connexion() as conn:
        ligne = conn.execute(
            "SELECT slot, x, y, vies, score, niveau, gagne, updated_at "
            "FROM sauvegardes WHERE slot = ?", (slot,)
        ).fetchone()
    return None if ligne is None else _en_dictionnaire(ligne)


def sauvegarder(slot, joueur, niveau="niveau_1", gagne=False):
    """Crée ou met à jour uniquement l'emplacement demandé."""
    _verifier_slot(slot)
    sql = """
        INSERT INTO sauvegardes (slot, x, y, vies, score, niveau, gagne, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now', 'localtime'))
        ON CONFLICT(slot) DO UPDATE SET
            x = excluded.x, y = excluded.y, vies = excluded.vies,
            score = excluded.score, niveau = excluded.niveau,
            gagne = excluded.gagne, updated_at = excluded.updated_at
    """
    with connexion() as conn:
        conn.execute(sql, (
            slot, joueur.rect.x, joueur.rect.y, joueur.vies,
            joueur.score, niveau, int(bool(gagne)),
        ))


def supprimer_sauvegarde(slot):
    _verifier_slot(slot)
    with connexion() as conn:
        conn.execute("DELETE FROM sauvegardes WHERE slot = ?", (slot,))


def _verifier_slot(slot):
    if isinstance(slot, bool) or not isinstance(slot, int) or not 1 <= slot <= 5:
        raise ValueError("Le numéro d'emplacement doit être compris entre 1 et 5.")
