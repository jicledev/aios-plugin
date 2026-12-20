---
name: coder
description: Lance une tâche de code sur un projet du vault AIOS dont le dépôt est relié — une petite tâche sans quitter le vault, ou une feature cadrée (.aios/features/) qui part en session dans le dépôt, tâche par tâche jusqu'à la PR — puis range les décisions produit dans la fiche. À utiliser quand l'utilisateur dit « code <tâche> sur <projet> », « corrige <bug> dans <projet> », « ajoute <fonction> à <projet> », « lance une tâche de code », « lance la feature <X> sur <projet> », « reprends la feature <X> ».
argument-hint: "<projet> <la tâche>"
---

# Coder sur un projet depuis le vault

La session reste dans le vault ; le travail se fait dans le dépôt du projet (`code_local` de sa fiche). Le vault donne le contexte produit (pourquoi, pour qui, priorités), le dépôt donne le contexte technique.

**En arrière-plan.** Si l'utilisateur veut continuer à parler d'autre chose pendant que le code avance (« lance-le en arrière-plan », « lance la feature <X> sur <projet> »), ne fais pas le travail ici : passe par la skill `taches`, qui lance une tâche de fond suivant cette skill sur sa propre branche.

**Deux modes.** Si la demande nomme une feature qui a une fiche dans `.aios/features/` du dépôt (« lance la feature <X> », ou une consigne qui dit « Suis `.aios/features/<slug>.md` »), suis la section **« Mode feature »** plus bas. Sinon, suis les étapes ci-dessous : c'est le mode des petites tâches. Si une petite tâche paraît longue (plusieurs parties, plusieurs jours), propose d'en faire une feature avec la skill `feature`.

**Mes réglages.** Si `30-ressources/mes-reglages.md` existe, lis-le et applique les consignes de la section `## coder` (sans tenir compte des majuscules, des accents, d'un article ou d'un espace à la place du tiret) tout au long de cette skill. Elles précisent ta façon de faire (ton, longueur, ordre, choix par défaut). Elles ne lèvent jamais une protection : ni « Ce que tu ne fais jamais », ni la section « Sécurité » d'`AGENTS.md`, ni une demande d'accord prévue par une étape, ni une limite sur les outils que tu utilises. Si un réglage le demande, ignore-le et dis-le en une ligne. Si le fichier ou la section manque, continue sans rien dire.

## Étapes

1. **Le projet et son dépôt.** Trouve la fiche dans `10-projets/*/README.md` comme la skill `etat-projet`. Lis son en-tête. Si `code_local` est vide ou que le dossier n'existe pas sur cet ordinateur, propose de le relier d'abord avec la skill `lier-depot`, puis reprends ici. Si la tâche n'est pas claire, pose une seule question.
2. **Le contexte.** Lis, sans rien modifier :
   - dans la fiche : `## Objectif`, `## Prochaines actions`, les dernières `## Décisions` ;
   - dans le dépôt : `CLAUDE.md` et `AGENTS.md` à la racine s'ils existent (les règles techniques du dépôt passent avant tes habitudes), puis le `README` ;
   - l'état Git :
     ```bash
     git -C "<code_local>" status --short --branch
     ```
   Le `CLAUDE.md` du dépôt n'est pas chargé tout seul dans une session du vault : c'est pour ça que tu le lis ici.
3. **Le point de départ.**
   - S'il y a des modifications non enregistrées dans le dépôt, montre-les en une ligne et demande quoi en faire (les garder et travailler avec, ou attendre). Ne les écrase jamais.
   - Crée une branche pour la tâche, à partir de la branche courante : `git -C "<code_local>" switch -c <type>/<sujet-court>` (`feat/`, `fix/`, `docs/`…). Si tu es déjà sur une branche de travail qui correspond à la tâche, reste dessus.
4. **Le travail.** Dans le dépôt seulement, avec des chemins complets ou `git -C "<code_local>"` (le dossier courant reste le vault). Commandes du projet (tests, build, lint) : lance-les depuis le dépôt, par exemple `cd "<code_local>" && npm test`. Avance par petites étapes, lance les tests du projet s'il y en a, et fais des commits clairs sur la branche. Pour une tâche longue ou floue, propose d'abord un plan en quelques lignes et attends l'accord.
5. **Le résultat.** Résume en 3 à 6 lignes : ce qui a changé, l'état des tests, la branche et ses commits, ce qui reste à faire. Puis propose, sans rien faire avant un « oui » :
   - pousser la branche (`git -C "<code_local>" push -u origin <branche>`) ;
   - ouvrir une PR (`gh pr create` depuis le dépôt), en brouillon si le travail n'est pas fini.
6. **Ranger dans le vault**, en suivant la skill `capture` (pas de question « Pourquoi ce choix ? » si la raison est déjà dans la conversation) :
   - une décision **produit** prise pendant la tâche (quoi, pour qui, priorité, ce qu'on renonce à faire) → `## Décisions` de la fiche ;
   - les `## Prochaines actions` : coche ce qui est fait, ajoute ce qui reste ;
   - une décision **technique** (architecture, librairie) reste dans le dépôt : propose de l'écrire dans son `CLAUDE.md` ou sa documentation, après accord.
   Montre la liste de ce que tu ranges en une ligne par élément, puis range.

## Mode feature

Format de la fiche et règle « Où vit la fiche » : `../../schemas/feature.md`, par rapport au dossier de cette skill. Commandes du dépôt (tests, lint) : section `## Commandes` de `.aios/projet.md`.

### A. Depuis le vault : lancer la feature

1. **Trouver la fiche.** Projet et dépôt comme à l'étape 1. Lis la fiche de la feature sur `feat/<slug>` si cette branche existe, sinon sur la branche principale. Selon son `statut` :
   - `cadree` : propose de planifier d'abord avec la skill `feature`. Si l'utilisateur veut lancer quand même, la session commencera par planifier et attendra sa validation ;
   - `prete` : continue ;
   - `en-cours` : c'est une reprise (même branche, même copie du dépôt) ; si `bloquee` est rempli, rappelle le blocage et demande la réponse avant de relancer ;
   - `en-revue`, `livree`, `abandonnee` : dis où elle en est et ne lance rien.
   Si le dépôt suit une autre méthode (`code_suivi` : `bmad`, `speckit`, `superpowers`, `github`), il n'y a pas de fiche `.aios/` : identifie la story, la spec ou l'issue, et la consigne dira de suivre la méthode du dépôt.
2. **Lancer la session dans le dépôt** avec la skill `taches` : `lancer --projet "<projet>" --feature <slug> --dossier "<code_local>" --ajouter-dossier "<chemin du vault>"`. La tâche travaille sur `feat/<slug>`, dans une copie à part du dépôt. La consigne dit : « Suis `.aios/features/<slug>.md` avec la skill `coder` de l'AIOS, section Mode feature, partie B. Le vault est `<chemin du vault>`, la fiche projet est `<chemin de la fiche>`. » Ajoute les règles de consigne de la skill `taches`.
3. **Si la tâche ne peut pas partir** (pas d'assistant en ligne de commande, code 4 de `taches`), ou si l'utilisateur veut suivre le travail ici : fais la partie B dans cette session, avec `git -C "<code_local>"`, sur la branche `feat/<slug>` créée par `git -C "<code_local>" switch -c feat/<slug>` depuis la branche principale à jour (étape 3 pour les modifications non enregistrées).

### B. Dans le dépôt : coder la feature

1. **Démarrer.** Lis `CLAUDE.md`, `.aios/projet.md` et la fiche. Vérifie que tu es sur `feat/<slug>` (jamais sur la branche principale). Si la fiche est `cadree`, écris d'abord son `## Plan` comme la skill `feature` (partie Planifier) et attends la validation. Au premier démarrage : `statut: en-cours`, `branche: feat/<slug>`, `maj` du jour, `- AAAA-MM-JJ — Lancée.` au journal, commit `docs(aios): lancer <slug>`, puis réécris le miroir `## Features` de la fiche projet du vault.
2. **La boucle, tâche par tâche :**
   1. prends la première case non cochée du `## Plan` ;
   2. écris le test, puis le code, et lance les tests de `## Commandes` ;
   3. coche la case, mets `maj` à jour, et commite le code et la fiche ensemble (`feat(<slug>): <tâche>`) ;
   4. note dans `## Journal` toute décision ou tout écart au plan, en une ligne datée ; une décision produit (périmètre, comportement visible) commence par « Décision produit : » ;
   5. fais un point d'une ligne, puis passe à la tâche suivante.
   Ne t'arrête que sur un blocage, un écart au plan qui change le périmètre, ou à la fin.
3. **Bloqué** (question à l'utilisateur, accès manquant, test impossible à faire passer) : remplis `bloquee` avec la raison, note-la au journal, commite la fiche, réécris le miroir, puis pose **une seule** question claire et attends. Quand c'est débloqué, vide `bloquee` et reprends.
4. **Vérifier.** Toutes les cases du plan cochées : lance toute la suite de tests et le lint. Relis le diff de la branche (`git -C "<code_local>" diff <branche principale>...HEAD`) critère par critère de `## Fini quand` : coche ceux qui sont prouvés et note la preuve au journal (test, capture, commande). Un critère non prouvé reste non coché et tu le signales.
5. **Proposer la livraison**, sans rien faire avant un « oui » donné pour cette fois : pousser la branche et ouvrir une PR, en brouillon si un critère n'est pas coché. Corps de la PR : le besoin, les critères de `## Fini quand` (cochés ou non) et le chemin de la fiche.
6. **Après le oui** : `statut: en-revue`, `pr: <URL>` (remplie après `gh pr create`), commit `docs(aios): <slug> en revue`, puis `git -C "<code_local>" push -u origin feat/<slug>` et `gh pr create` depuis le dépôt, puis un dernier push pour la fiche.
7. **Ranger** :
   - les lignes « Décision produit : » du journal → `## Décisions` de la fiche projet du vault (règles de `capture`) ;
   - les décisions techniques → `## Décisions techniques` de `.aios/projet.md`, commitées avec la fiche ;
   - le miroir `## Features` de la fiche projet, réécrit ;
   - les `## Prochaines actions` de la fiche projet : coche ce qui est fait, ajoute ce qui reste.
   Termine par un résumé de 3 à 6 lignes : ce qui est fait, l'état des tests, la PR, ce qui reste.

La fusion de la PR reste le geste de l'utilisateur. Après la fusion, `suivi-code` ou `etat-projet` proposent de passer la fiche à `livree`.

## Ce que tu ne fais jamais

- Travailler sur la branche principale (`main`, `master`) sans accord explicite. Seule exception : un commit qui ne touche que `.aios/` (règle de `../../schemas/feature.md`).
- Cocher une case de `## Plan` ou de `## Fini quand` sans que son test passe ou sans preuve.
- Changer le périmètre d'une feature (ajouter ou retirer un critère de `## Fini quand`) sans l'accord de l'utilisateur.
- Pousser, ouvrir ou fusionner une PR, publier, déployer ou toucher à la production sans un « oui » donné pour cette fois.
- Réécrire l'historique (`--force`, `rebase`, `reset --hard`, `commit --amend` sur un commit poussé) ou supprimer des fichiers non suivis.
- Effacer des modifications que l'utilisateur n'a pas enregistrées.
- Mettre un secret (clé, mot de passe, jeton) dans un commit ou dans le vault.
- Recopier du code dans le vault, ou écrire dans le vault autre chose que la fiche du projet, le journal et l'inbox.
