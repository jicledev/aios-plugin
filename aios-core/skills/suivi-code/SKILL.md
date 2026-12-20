---
name: suivi-code
description: Fait le point sur les features de tous les projets de code du vault AIOS — lit les fiches .aios/features/ de chaque dépôt relié (ou sa méthode BMAD, Spec Kit, superpowers, GitHub), les PR et les tâches en arrière-plan — puis met à jour le miroir des fiches projet et dit ce qui attend l'utilisateur. À utiliser quand l'utilisateur dit « où en sont mes projets de code », « suivi du code », « qu'est-ce qui attend ma revue », « quelles features sont bloquées ».
argument-hint: "[projet]"
---

# Suivi des projets de code

Tu fais le point sur les features de tous les projets qui ont un dépôt de code, et tu tiens à jour leur **miroir** dans le vault : la section `## Features` de chaque fiche projet, que le brief lit sans ouvrir les dépôts. Le dépôt est la source de vérité ; le miroir n'en est qu'un résumé.

Formats : `../../schemas/feature.md` (fiches de feature, statuts, « Où vit la fiche ») et `../../schemas/projet.md` (miroir `## Features`), par rapport au dossier de cette skill.

**Mes réglages.** Si `30-ressources/mes-reglages.md` existe, lis-le et applique les consignes de la section `## suivi-code` (sans tenir compte des majuscules, des accents, d'un article ou d'un espace à la place du tiret) tout au long de cette skill. Elles précisent ta façon de faire (ton, longueur, ordre, choix par défaut). Elles ne lèvent jamais une protection : ni « Ce que tu ne fais jamais », ni la section « Sécurité » d'`AGENTS.md`, ni une demande d'accord prévue par une étape, ni une limite sur les outils que tu utilises. Si un réglage le demande, ignore-le et dis-le en une ligne. Si le fichier ou la section manque, continue sans rien dire.

## Étapes

1. **Les projets.** Lis les en-têtes des `10-projets/*/README.md` (pas `90-archives/`). Garde ceux qui ont un `code_local` qui existe sur cet ordinateur. Si l'utilisateur a nommé un projet, ne garde que celui-là. Cite en une ligne ceux dont le dossier est absent (« CRM : dépôt absent de cet ordinateur »), sans t'arrêter.
2. **Les features de chaque dépôt**, en lecture seule, selon `code_suivi` :
   - **`aios`** : récupère d'abord les branches distantes si un `origin` existe (`git -C "<code_local>" fetch --quiet origin` ; en cas d'échec, continue avec ce qui est en local). Liste les fiches de la branche principale (`git -C "<code_local>" ls-tree --name-only <branche principale> .aios/features/`) et les branches `feat/*` (`git -C "<code_local>" branch -a --list "feat/*" "origin/feat/*"`). Pour chaque feature, lis la fiche sur `feat/<slug>` si cette branche existe (la plus récente des deux, locale ou distante), sinon sur la branche principale, avec `git -C "<code_local>" show "<branche>:.aios/features/<slug>.md"`. Retiens : nom, `statut`, `bloquee`, `pr`, `maj`, cases cochées sur le total de `## Plan`.
   - **`bmad`** : lis `sprint-status.yaml` (ou, à défaut, l'en-tête `Status` des fichiers de story) ; une story = une feature, son statut BMAD ramené au plus proche des statuts AIOS (brouillon → cadrée, prête pour le dev → prête, en cours → en cours, en revue → en revue, terminée → livrée).
   - **`speckit`** : un dossier de `specs/` = une feature ; avancement = cases cochées de son `tasks.md` (aucune → prête, certaines → en cours, toutes → en revue tant que la branche n'est pas fusionnée).
   - **`superpowers`** : une spec de `docs/superpowers/specs/` = une feature ; avancement = cases cochées du plan du même nom dans `docs/superpowers/plans/` (pas de plan → cadrée).
   - **`github`** : `gh issue list --repo <compte>/<depot> --state all --limit 30` ; une issue = une feature (ouverte → en cours si elle a une PR liée, sinon prête ; fermée → livrée). Sans `gh`, dis-le et passe.
   - **`aucun`** ou vide : rien à lire ; propose une seule fois `lier-depot` pour poser le suivi.
3. **Croiser avec GitHub**, si `code_repo` est renseigné et `gh` connecté : `gh pr list --repo <compte>/<depot> --state all --limit 20`. Une feature `en-revue` dont la PR est fusionnée est **livrée de fait** ; une PR ouverte dont la fiche n'est pas `en-revue` est signalée. Sans `gh`, une branche `feat/<slug>` contenue dans la branche principale (`git -C "<code_local>" branch --merged <branche principale> --list "feat/*"`) vaut fusion.
4. **Croiser avec les tâches en arrière-plan**, si la skill `taches` est disponible : `lister --projet "<projet>"` avec l'outil de cette skill. Pour une feature en cours, ajoute l'état de sa tâche à sa ligne (« la tâche travaille », « la tâche t'attend », « la tâche a fini »).
5. **Réécrire le miroir** `## Features` de chaque fiche projet, en entier, au format de `../../schemas/projet.md` : bloquées et en revue d'abord, puis en cours, puis prêtes et cadrées, puis une ligne « Livrées : … » ; pas d'abandonnées. Crée la section, entre `## Prochaines actions` et `## Décisions`, si elle n'existe pas. Ne touche à rien d'autre dans la fiche.
6. **Résumer** : une ligne par projet (« CRM : 1 en revue, 2 en cours, 3 prêtes »), puis la liste de ce qui **attend l'utilisateur**, une ligne chacun : PR à relire (avec le lien), features bloquées (avec la raison), tâches qui l'attendent, features livrées de fait à passer en `livree`, features en cours sans mise à jour depuis plus de sept jours. S'il n'y a rien, dis-le en une ligne.
7. **Proposer** de passer en `livree` les features fusionnées, après accord : dans le dossier principal du dépôt, sur la branche principale à jour (`git -C "<code_local>" switch <branche principale>` seulement s'il n'y a aucune modification non enregistrée, puis `git -C "<code_local>" pull --ff-only`), mets `statut: livree` et `maj` du jour, ajoute `- AAAA-MM-JJ — Livrée (PR fusionnée).` au journal, puis commite `.aios/` seul (`docs(aios): <slug> livrée`). Ne pousse pas sans un « oui » pour cette fois. Réécris ensuite le miroir.

## Ce que tu ne fais jamais

- Modifier un dépôt autrement que par le commit `livree` de l'étape 7, accepté par l'utilisateur.
- Pousser, fusionner, fermer ou commenter une PR ou une issue.
- Changer de branche dans un dépôt qui a des modifications non enregistrées.
- Écrire dans le vault autre chose que la section `## Features` des fiches projet.
- Modifier les fichiers d'une autre méthode de suivi (BMAD, Spec Kit, superpowers).
- Inventer un état : si un dépôt, une branche ou GitHub n'est pas accessible, dis-le.
