# Lancer le jeu complet sous Windows / Mac

Ce paquet ajoute seulement des lanceurs : il ne modifie ni `main.py`, ni `jeu.py`, ni la logique du jeu.
Par défaut, il démarre `main.py` (le jeu complet, avec les menus, la longue carte et le boss), et non la seule démonstration du boss.

## Ajouter les lanceurs au projet / à GitHub

Décompresser `game_launchers.zip` et placer les quatre fichiers qu'il contient à la racine du projet (branche test), à côté de `main.py` et de `requirements.txt` :

- `Lancer_Windows.bat`
- `Lancer_Mac.command`
- `lancer_jeu.py`
- `START_GAME.md`

Sur le site de GitHub : choisir la branche test → Add file → Upload files → envoyer les fichiers ci-dessus → Commit changes.
Ne pas envoyer le ZIP lui-même, et ne pas envoyer le dossier extérieur avec les fichiers.
Les lanceurs n'ont pas encore été envoyés sur GitHub.

## Avant de lancer

1. Python 3.10 ou plus récent doit être installé sur l'ordinateur ; Python 3.12 est recommandé.
   Téléchargement officiel : https://www.python.org/downloads/
   Sous Windows, cocher « Add python.exe to PATH » pendant l'installation.
2. Télécharger le projet complet (branche test) depuis GitHub et le décompresser dans un dossier ordinaire.
   Si le projet est téléchargé en ZIP, il faut d'abord le décompresser : on ne peut pas le lancer depuis l'intérieur du ZIP.
3. Ne pas télécharger seulement ces quatre lanceurs : les fichiers `.py` du jeu, dossier `Assets` et `requirements.txt` doivent rester présents.
4. Le premier lancement demande une connexion Internet pour télécharger les dépendances. Ensuite, tant que les dépendances ne changent pas, le jeu démarre directement, sans réinstallation.

## Windows

Double-cliquer sur `Lancer_Windows.bat`.
Au premier lancement, il crée le dossier `.venv-game`, installe les dépendances de `requirements.txt`, puis ouvre automatiquement le menu du jeu complet.
En cas d'erreur, la fenêtre reste ouverte : il suffit de faire une capture d'écran du dernier message d'erreur.

## macOS

Double-cliquer sur `Lancer_Mac.command` : cela ouvre le Terminal et démarre le jeu.
Si un message indique que le fichier n'a pas l'autorisation de s'exécuter :

- ouvrir le Terminal, taper `chmod +x` suivi d'une espace ;
- faire glisser `Lancer_Mac.command` dans le Terminal, puis appuyer sur Entrée ;
- revenir dans le Finder et double-cliquer à nouveau sur le fichier.

On peut aussi taper `bash` suivi d'une espace dans le Terminal, faire glisser `Lancer_Mac.command`, puis appuyer sur Entrée pour l'exécuter directement, sans modifier les autorisations.

Un fichier envoyé sur GitHub par le site web ou téléchargé de nouveau peut perdre son autorisation d'exécution : il suffit alors de refaire les étapes ci-dessus.

## Commandes du jeu

- Menus : flèches haut / bas pour choisir, Entrée pour valider.
- Jouer → choisir n'importe quel emplacement de sauvegarde pour commencer.
- Flèches gauche / droite pour se déplacer, Espace ou flèche du haut pour sauter.
- À la fin du niveau, se placer près de la porte et appuyer sur la flèche du haut pour entrer dans la salle du boss ; avancer vers la droite déclenche le combat.
- Quand le boss est fatigué, lui sauter sur la tête. Une fois vaincu, ramasser le trophée.
- S : ouvrir la liste des sauvegardes pendant la partie.
- Suppr (ou Retour arrière sur Mac) : effacer le slot choisi dans la liste des sauvegardes, à presser deux fois pour confirmer.
- Échap : quitter.

## Commandes facultatives dans le terminal

Ouvrir un terminal dans le dossier du projet.
Windows :

```bat
Lancer_Windows.bat
Lancer_Windows.bat --boss
Lancer_Windows.bat --check
```

Mac :

```bash
bash Lancer_Mac.command
bash Lancer_Mac.command --boss
bash Lancer_Mac.command --check
```

`--boss` sert uniquement à essayer directement le combat ; `--check` installe les dépendances et vérifie les imports sans ouvrir la fenêtre du jeu.

## Fonctionnement automatique et limites

- Le lanceur se place automatiquement dans le dossier du projet et accepte les chemins contenant des espaces.
- Les dépendances et l'environnement Python sont rangés dans `.venv-game`, à l'intérieur du projet : les paquets Python globaux de l'ordinateur ne sont pas modifiés.
- Si `requirements.txt` est mis à jour, les dépendances sont réinstallées au lancement suivant.
- `.venv-game` est un environnement local généré automatiquement : ne pas l'envoyer sur GitHub, et ne pas copier ce dossier entre Windows et Mac ; chaque ordinateur le génère lui-même au premier lancement.
- En cas de changement de système ou d'environnement endommagé, supprimer uniquement `.venv-game`, puis double-cliquer de nouveau sur le lanceur pour le régénérer.
- Seuls des paquets Python sont installés ; aucun serveur de base de données n'est nécessaire. Les sauvegardes utilisent SQLite : un fichier local `platformer.db` créé automatiquement dans le dossier de données de l'utilisateur, sans aucune configuration.
- Il n'est pas nécessaire d'installer un IDE / PyCharm.

## Périmètre de vérification

Vérifié sous Linux dans un environnement virtuel neuf : installation automatique de toutes les dépendances, `main.py` complet affiché puis fermé normalement, `--boss` affiché puis fermé normalement, appel du lanceur depuis un autre dossier de travail, et second lancement sans réinstallation.
La syntaxe du script Bash pour Mac a été vérifiée ; le code du fichier batch Windows a été relu, mais aucun Windows ni macOS réel n'était disponible cette fois : le lancement par double-clic et les messages d'autorisation du système n'ont pas été testés sur de vraies machines.
