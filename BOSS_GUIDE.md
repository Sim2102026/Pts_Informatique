# Porte de fin de niveau et boss Slime : installation et envoi

Basé sur le commit de la branche test de Sim2102026/Pts_Informatique :
704994d4a5721cdd23051d83a1a42efd558a6c7e (23/11/2026).
Ce paquet de code n'a pas encore été envoyé (commit) sur le dépôt GitHub distant.

## Comportement du jeu

- Dans la longue carte d'origine, l'arrivée de la colonne 156 est remplacée par une porte Kenney. Se tenir au sol à côté de la porte et appuyer sur ↑ pour entrer.
- Après un fondu d'environ 0,8 seconde (au noir puis retour), on arrive dans une salle distincte aux murs de pierre. Les vies et le score du joueur sont conservés.
- Le boss ne s'active que lorsque le joueur marche vers la droite au-delà de la ligne de déclenchement x = 320 de la salle ; la caméra de la salle est fixe.
- Le slime violet a 3 points de vie et enchaîne : patrouille → charge (orange) → ruée → fatigue (indice vert).
- Il ne perd de la vie que pendant la phase de fatigue, quand le joueur retombe sur sa tête depuis le haut ; le joueur rebondit alors.
- Un contact par le côté, ou un contact avec le boss pendant ses phases d'attaque, blesse le joueur, avec la même invincibilité et la même animation des cœurs qu'avant.
- Une fois le boss vaincu, un trophée apparaît ; la victoire n'est obtenue qu'en le touchant, avec 300 points supplémentaires.
- Après une mort dans la salle du boss, choisir « Rejouer » dans le menu de fin recommence dans cette salle : joueur et boss à pleine vie, score revenu à sa valeur d'entrée dans la salle.
- La sauvegarde distingue le sol, la salle du boss et le boss vaincu. Charger un combat en cours le recommence depuis l'entrée de la salle, à pleine vie, sans restaurer l'état intermédiaire du combat ; une sauvegarde où le boss est déjà vaincu conserve le trophée et le score.
- La musique reste celle du code actuel de l'équipe ; ce paquet n'ajoute aucune musique.

## Essayer d'abord sur son ordinateur

1. Télécharger et décompresser le projet complet (branche test) ; ce paquet de mise à jour ne contient que des fichiers ajoutés ou modifiés et ne peut pas fonctionner seul.
2. Décompresser ce paquet et copier ses fichiers à la racine du projet, en écrasant les fichiers de même chemin relatif.
3. Ouvrir un terminal dans le dossier du projet :

```bash
python -m pip install -r requirements.txt
python main.py
```

Sous macOS, utiliser `python3` si la commande `python` n'existe pas.

Pour essayer directement le boss (sans parcourir la longue carte) :

```bash
python demo_boss.py
```

Flèches gauche / droite pour se déplacer, Espace ou ↑ pour sauter ; près de la porte de fin de niveau, ↑ sert à entrer ; Échap pour quitter.
Après avoir lancé `main.py`, choisir d'abord « Jouer », puis un emplacement de sauvegarde. Les sauvegardes utilisent SQLite : le fichier `platformer.db` est créé automatiquement, sans aucune configuration ni base de données à installer.
`requirements.txt` ne contient plus de dépendance de base de données : le module `sqlite3` est fourni avec Python.

## Envoyer sur GitHub depuis le site web (de préférence sur ordinateur)

Dépôt : https://github.com/Sim2102026/Pts_Informatique

1. En haut à gauche, dans le sélecteur de branche, passer sur la branche test.
2. Rouvrir le sélecteur de branche, saisir « boss » et choisir « Create branch: boss from test ». Si la branche boss existe déjà, prendre un autre nom, par exemple zitong-boss.
3. Vérifier que la branche courante est boss, puis, à la racine du dépôt, choisir Add file → Upload files.
4. Sur l'ordinateur, décompresser `boss_update.zip` et glisser tout son contenu : le dossier `Assets`, le dossier `tests` et les fichiers `.py` / `.txt` / `.md` de la racine.
   Ne pas envoyer le ZIP directement : GitHub ne le décompresse pas.
   Ne pas envoyer le dossier extérieur `boss_update`, sinon le code se retrouverait imbriqué d'un niveau de trop.
5. Avant de valider, vérifier que `boss.py`, `porte.py`, `salle_boss.py`, `jeu.py`, `demo_boss.py` et `main.py` sont au même niveau, et que les images sont dans `Assets/Boss/`.
6. Message de commit possible : Ajouter porte finale et boss slime Kenney.
7. Après Commit changes, créer une Pull request : base : test, compare : boss.
   Titre : Porte finale + salle du boss + Roi Slime.
   Description : Ajout d'une porte en fin de niveau, d'une salle dédiée et d'un boss slime à trois vies. Checkpoint de combat et sauvegarde des scènes. Essai rapide : python demo_boss.py.
8. Faire essayer et relire par les coéquipiers, puis fusionner dans test. Ne pas envoyer ce paquet directement sur main : main et test ont encore d'autres travaux d'intégration en cours.

Si test a reçu de nouvelles modifications après la création de ce paquet, surtout dans `jeu.py`, `niveau.py`, `menu.py` ou `carte_longue.py`, comparer d'abord les différences pour ne pas écraser le nouveau code des coéquipiers.

## Répartition du nouveau code

- `porte.py` : lit les deux moitiés (haut et bas) de la porte Kenney et détecte si le joueur se tient à côté.
- `boss.py` : slime à 3 points de vie, minuteries d'état, ruée, saut sur la tête et animation de dégâts.
- `salle_boss.py` : salle sur un seul écran, ligne de déclenchement du combat, barre de vie du boss et trophée.
- `demo_boss.py` : point d'entrée de test qui ouvre directement la salle.
- `jeu.py` : interaction avec la porte, changement de scène, mise à jour du boss, nouvel essai, marquage de la scène dans la sauvegarde.
- `niveau.py` : reconnaît `T` comme une porte et la dessine.
- `carte_longue.py` : remplace le `D` final par `T` ; dans les petites cartes personnalisées, `D` peut toujours représenter le trophée.
- `menu.py` : mise à jour des instructions de commandes.
- `requirements.txt` : ne contient plus de dépendance de base de données (les sauvegardes utilisent SQLite, fourni avec Python).
- `tests/test_boss.py` : tests de la salle, du saut réel sur la tête, du combat, du nouvel essai et des scènes de sauvegarde.
- Autres fichiers de test : attentes mises à jour pour l'ancien menu et l'ancienne arrivée au sol, afin de s'adapter au menu de sauvegardes actuel et à la nouvelle porte.

Les images Kenney proviennent du New Platformer Pack 1.1 fourni par l'utilisateur, sous licence CC0 ; le fichier de licence d'origine se trouve dans `Assets/Boss/License.txt`.
Ce paquet n'utilise ni le slime payant de Pixel Adventure, ni les tuyaux de Nintendo.

## Vérification

Lancer : `python -m unittest discover tests`
Résultat de cette version : 109 tests réussis.
La porte d'entrée et l'écran de la salle du boss ont aussi été contrôlés. Le lancement sous Windows n'a pas été vérifié.
Les scénarios de sauvegarde et de chargement des scènes ont été vérifiés avec des doublures de test, sans base réelle. La base SQLite locale (`db.py`) a été testée séparément : création, sauvegarde, mise à jour, chargement, effacement et refus d'un slot invalide.
