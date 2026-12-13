-- SQLite : cinq emplacements de sauvegarde indépendants.
-- (Document de référence : db.py crée la table tout seul au lancement.)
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
