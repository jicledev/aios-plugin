# AIOS — ton système d'exploitation IA

L'AIOS transforme un simple dossier de ton ordinateur (ton **vault**) en mémoire, en règles et en recettes pour Claude. Tu n'as plus à réexpliquer ton contexte à chaque fois : Claude sait qui tu es, sur quoi tu travailles et comment tu aimes que les choses soient faites.

Ce que tu obtiens :
- un dossier bien rangé : inbox, projets, domaines, ressources, archives, journal ;
- des commandes en français : `/aios:capture` pour ranger une info, `/aios:bilan` pour faire le point de la semaine, `/aios:etat-projet` pour savoir où en est un projet, `/aios:importer` pour récupérer tes notes existantes ;
- tes **projets de code** pilotés depuis le vault : `/aios:lier-depot` relie un dépôt GitHub à un projet, `/aios:coder` lance une tâche de code dessus sans changer de dossier, et les décisions produit reviennent dans la fiche du projet ; `/aios:concevoir` pose les features, l'architecture et le design d'un projet neuf, `/aios:feature` cadre et planifie une feature dans le dépôt (un seul fichier par feature), « lance la feature <X> sur <projet> » la code en arrière-plan jusqu'à la PR, et `/aios:suivi-code` dit ce qui attend ta revue ;
- des **tâches en arrière-plan** : `/aios:taches` lance une demande longue (une recherche, une note, une feature de code) en tâche de fond, te dit quand elle a fini ou si elle a besoin de toi, et lui transmet tes messages, sans quitter ta conversation ;
- un **brief du matin**, chaque jour de semaine à 8 h, avec tes priorités, tes rendez-vous et tes projets en retard (`/aios:brief` pour l'avoir à tout moment), et un rappel du bilan le dimanche ;
- la **lecture de tes documents** (PDF, Word, images) : dépose-les dans le dossier `AIOS/a-lire` de ton Google Drive, même depuis ton téléphone, puis `/aios:lire` en fait des fiches de lecture rangées dans ton vault, en gardant les originaux dans Drive ;
- tes **Pages Facebook et comptes Instagram** : `/aios:meta` te montre tes derniers posts et leurs chiffres, prépare un post ou une story et le publie après ton accord (on branche tes comptes une fois, en vingt minutes) ;
- tes **recettes** : explique une fois une tâche qui revient, `/aios:creer-recette` en garde la marche à suivre dans ton vault ; et tes **réglages** : quand tu corriges plusieurs fois la même chose, le bilan propose de le retenir, et ça survit aux mises à jour ;
- un **garde-fou** : rien n'est envoyé, publié, supprimé ou modifié sans ton accord, et aucun événement n'est créé dans ton agenda sans ton accord ;
- une **sauvegarde automatique** de ton vault, et une **vérification de fin de session** : ce qui a été décidé est proposé au rangement, même si tu oublies de le demander.

Le premier jour, l'AIOS installe l'essentiel. Le brief du matin, la sauvegarde en ligne et la lecture des documents te sont proposés ensuite, un par semaine, au moment de ton bilan. Tu peux aussi en demander un quand tu veux.

## Ce qu'il te faut

- Un ordinateur Windows, Mac ou Linux.
- L'app Claude, avec ton compte Claude connecté. Elle suffit : pas besoin de terminal. Sur Windows et Mac, elle se télécharge sur https://claude.com/download ; sur Linux, suis https://code.claude.com/docs/en/desktop-linux.

C'est tout. Les petits outils dont l'AIOS a besoin (Git pour la sauvegarde, uv et Python pour les extensions) sont installés par Claude pendant l'installation, s'ils manquent.

## Installer l'AIOS

1. **Crée un dossier vide** pour ton vault, appelé `AIOS`, dans tes **Documents** :
   - **Windows** : dans l'Explorateur, va dans **Documents**, fais un clic droit, puis **Nouveau** et **Dossier** ;
   - **Mac** : dans le Finder, va dans **Documents**, puis menu **Fichier**, **Nouveau dossier** ;
   - **Linux** : avec ton gestionnaire de fichiers, dans **Documents**, clic droit puis **Nouveau dossier**.
2. **Ouvre l'app Claude** et va dans l'onglet **Code**.
3. **Ouvre une nouvelle session sur ce dossier** : au moment de choisir le dossier de travail, sélectionne le dossier `AIOS` de tes Documents.
4. **Copie cette phrase et colle-la** dans la zone de message, puis envoie-la :

   ```
   Installe l'AIOS en suivant https://github.com/jicledev/aios-plugin/blob/main/INSTALLER.md
   ```

5. **Laisse-toi guider.** Claude va te demander quelques autorisations. Il te dit avant chacune à quoi elle sert : tu peux accepter. S'il manque un outil sur ton ordinateur, Claude l'installe, puis te demande de fermer et rouvrir l'app et de recoller la même phrase : il reprend là où il en était.
6. **Si Claude te demande de taper quelque chose**, par exemple `/reload-plugins`, tape-le exactement comme indiqué.
7. **Réponds aux questions** de Claude sur toi, tes activités et tes projets. Compte une dizaine de minutes. À la fin, ton vault est prêt.
8. **Tu utilises les projets Claude ? Ajoute aussi l'AIOS à ton compte.** L'installation ci-dessus ne vaut que pour l'onglet **Code** de cet ordinateur. Sans cette étape, les commandes `/aios:…` n'apparaissent pas dans tes projets : suis [L'AIOS dans les projets Claude](#laios-dans-les-projets-claude).

> **Tu utilises Claude Code dans un terminal plutôt que dans l'app ?** Crée le dossier de la même façon, ouvre un terminal dans ce dossier, tape `claude`, puis colle la même phrase.

> **Tu utilises Codex (l'app ChatGPT) ?** Le même vault marche aussi dans Codex, même si tu l'as installé avec Claude.
> 1. Dans l'app, ouvre l'onglet **Plugins**, ajoute la source `jicledev/aios-plugin`, puis installe **aios**.
> 2. L'app te demande d'approuver deux protections de l'AIOS (une icône d'**ancre** avec un point jaune) : approuve-les. Ce sont le garde-fou et la sauvegarde automatique.
> 3. Ouvre une nouvelle conversation sur le dossier de ton vault et tape `$aios:demarrer`.
>
> Dans Codex, les commandes s'écrivent `$aios:…` au lieu de `/aios:…`. Par sécurité, Codex ne peut rien envoyer, publier, supprimer ni modifier à ta place : il crée, ou prépare un brouillon, et tu l'envoies toi-même. **Après chaque mise à jour**, l'ancre jaune revient : réapprouve ces deux protections.

## L'AIOS dans les projets Claude

**À faire une fois par compte Claude**, si tu veux les commandes `/aios:…` dans tes projets ou sur claude.ai. Même si l'AIOS marche déjà dans l'onglet **Code**, cette étape reste nécessaire : il y a deux installations, une sur ton ordinateur et une sur ton compte.

1. Ouvre https://claude.ai/customize/plugins, connecté à ton compte Claude.
2. Clique sur **Ajouter**, en haut à droite, puis choisis d'ajouter une source depuis un dépôt (« Add from a repository » en anglais).
3. Saisis `jicledev/aios-plugin` et valide.
4. Installe **aios**, et vérifie qu'il est bien **activé**.
5. Ouvre une nouvelle discussion dans ton projet et tape `/aios` : les commandes apparaissent.

**Comment savoir si c'est déjà fait ?** Cherche « aios » sur cette même page. S'il porte seulement la mention **« Installé localement »**, il n'est que sur ton ordinateur : fais les étapes ci-dessus. Ton ordinateur garde sa propre copie, il n'y a pas de doublon.

## Ce qui se passe pendant l'installation

Claude vérifie que le dossier est vide, puis que les petits outils de l'AIOS sont là : Git (la sauvegarde) et uv, qui apporte Python (les extensions). Il installe ceux qui manquent, sans toucher à ce qui est déjà sur ton ordinateur. Il installe ensuite le moteur de l'AIOS, te fait recharger la session, puis te pose ses questions. En dehors de ces outils, il ne touche à rien hors de ce dossier.

## Mettre à jour l'AIOS

Ouvre une session sur ton vault et dis simplement à Claude : **« mets à jour le vault »** (ou « vérifie les mises à jour du vault », ou « mets à jour l'AIOS »). Claude met le moteur à jour, te fait taper `/reload-plugins` s'il y a une nouvelle version, puis vérifie ton vault et ne complète que ce qui manque, avec ton accord. Ton contenu n'est jamais effacé ni réécrit.

## Si ça bloque

- Décris le problème à Claude avec tes mots : il est là pour t'aider.
- **Les commandes `/aios:…` n'apparaissent pas dans un projet Claude**, alors qu'elles marchent dans l'onglet **Code** : l'AIOS n'est pas encore sur ton compte. Suis [L'AIOS dans les projets Claude](#laios-dans-les-projets-claude).
- Si Claude n'arrive pas à installer **Git** tout seul :
  - **Windows** : installe-le depuis https://git-scm.com/download/win en gardant les options par défaut ;
  - **Mac** : accepte la fenêtre qui propose d'installer les « outils de ligne de commande » ;
  - **Linux** : tape dans un terminal `sudo apt install git` (Ubuntu, Debian) ou `sudo dnf install git` (Fedora).

  Ferme ensuite l'app Claude, rouvre-la sur ton dossier et recolle la phrase.
- Si ça ne va toujours pas, contacte la personne qui t'a envoyé ce lien.

## Obsidian (facultatif)

Ton vault peut aussi s'ouvrir dans Obsidian, une application gratuite pour lire et naviguer dans tes notes. Dans Obsidian, choisis « Ouvrir un dossier comme coffre » et sélectionne ton vault. Claude sert à produire, Obsidian à lire.
