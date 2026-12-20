---
name: feature
description: Cadre puis planifie une feature d'un projet de code depuis le vault — quatre questions, puis un plan de tâches cochables — dans une fiche unique du dépôt (.aios/features/). À utiliser quand l'utilisateur dit « nouvelle feature <X> sur <projet> », « cadre la feature <X> », « planifie <X> sur <projet> », « ajoute une feature à <projet> ».
argument-hint: "<projet> <nom de la feature>"
---

# Cadrer et planifier une feature

Une feature tient dans **un seul fichier** du dépôt, `.aios/features/<slug>.md` : sa spec, son plan et son journal. Cette skill en écrit les deux premières parties depuis la session du vault : le **cadrage** (le quoi) puis le **plan** (le comment). Le code se fait ensuite avec « lance la feature <X> sur <projet> ».

Format de la fiche, statuts et règle « Où vit la fiche » : `../../schemas/feature.md`, par rapport au dossier de cette skill.

**Mes réglages.** Si `30-ressources/mes-reglages.md` existe, lis-le et applique les consignes de la section `## feature` (sans tenir compte des majuscules, des accents, d'un article ou d'un espace à la place du tiret) tout au long de cette skill. Elles précisent ta façon de faire (ton, longueur, ordre, choix par défaut). Elles ne lèvent jamais une protection : ni « Ce que tu ne fais jamais », ni la section « Sécurité » d'`AGENTS.md`, ni une demande d'accord prévue par une étape, ni une limite sur les outils que tu utilises. Si un réglage le demande, ignore-le et dis-le en une ligne. Si le fichier ou la section manque, continue sans rien dire.

## Étapes

### Cadrer

1. **Le projet et son dépôt.** Trouve la fiche dans `10-projets/*/README.md`, comme la skill `etat-projet`. Si `code_local` est vide ou absent de cet ordinateur, propose `lier-depot` d'abord. Selon `code_suivi` :
   - `aios` : continue ;
   - `aucun` ou vide : propose de poser le suivi (étape 8 de `lier-depot`), puis reprends ici ;
   - une autre méthode (`bmad`, `speckit`, `superpowers`, `github`) : dis que ce dépôt suit déjà cette méthode et que la nouvelle feature se crée avec ses propres outils ; arrête-toi là.
2. **La fiche existe-t-elle ?** Cherche dans `.aios/features/` une fiche du même nom ou d'un nom proche. Si elle existe au statut `cadree` (par exemple pré-remplie par `concevoir`), montre son cadrage et demande seulement ce qu'il faut ajuster, puis passe à l'étape 5. Si elle est plus avancée, dis où elle en est et propose l'étape qui suit.
3. **Quatre questions, dans un seul message** :
   - Quel est le besoin ? (le problème à résoudre)
   - Pour qui, et dans quelle situation ?
   - Qu'est-ce qui est hors périmètre ?
   - Comment sait-on que c'est fini ? (deux à cinq critères qu'on peut constater)
   Ne pose pas une question dont la phrase de départ, la fiche projet ou la conversation donnent déjà la réponse : propose-la plutôt. Si l'utilisateur répond « je ne sais pas » aux critères, propose-en.
4. **La taille.** Si la feature dépasse huit critères, ou touche deux parties sans lien, propose de la couper en deux fiches.
5. **Écrire la fiche** `.aios/features/<slug>.md` au statut `cadree` : en-tête (`creee` et `maj` à la date du jour), `## Besoin`, `## Pour qui`, `## Hors périmètre`, `## Fini quand` en cases à cocher, `## Plan` vide, `## Journal` avec `- AAAA-MM-JJ — Cadrée.`. Si `.aios/projet.md` a une `## Feuille de route` qui ne cite pas la feature, ajoute-la au bon lot, avec un lien vers la fiche.
6. **Enregistrer** : commite `.aios/` seul sur la branche principale, sans pousser (`git -C "<code_local>" add .aios && git -C "<code_local>" commit -m "docs(aios): cadrer <slug>"`). Si le dépôt n'est pas sur sa branche principale, ou si `.aios/` a des modifications non enregistrées qui ne viennent pas de toi, n'enregistre pas : dis-le et laisse la fiche telle quelle. Réécris ensuite le miroir `## Features` de la fiche projet du vault (format dans `../../schemas/projet.md`).
7. **Proposer la suite** : « Je planifie maintenant ? (je lis le code et je découpe en tâches) »

### Planifier

1. **Lire**, sans rien modifier : `.aios/projet.md` (stack, commandes, conventions, architecture), la fiche de la feature, puis le code concerné (structure des dossiers, fichiers proches de ce qu'il faut changer, tests existants et leur style). Lis aussi le `CLAUDE.md` du dépôt.
2. **Écrire `## Plan`** : trois à douze tâches cochables, dans l'ordre où les faire, au format `- [ ] <n>. <tâche> — <fichiers> — test : <test>`. Chaque tâche tient en une séance de travail courte et a un test qui prouve qu'elle marche (test automatique de préférence ; sinon une vérification à la main, décrite en une ligne). Ajoute dans `## Journal` les choix techniques faits en planifiant et les questions ouvertes, une ligne datée chacun.
3. **Montrer le plan** et attendre la validation. Si l'utilisateur corrige, ajuste et remontre.
4. **Après le oui** : passe `statut` à `prete`, `maj` à la date du jour, ajoute `- AAAA-MM-JJ — Plan validé, <n> tâches.` au journal, commite comme à l'étape 6 du cadrage (`docs(aios): planifier <slug>`), puis réécris le miroir.
5. **Proposer la suite** : « Pour la coder : "lance la feature <nom> sur <projet>" (`/aios:coder`, ou `$aios:coder` dans Codex). »

## Ce que tu ne fais jamais

- Écrire du code, ou modifier dans le dépôt autre chose que `.aios/`.
- Commiter sur la branche principale autre chose que `.aios/`, pousser, ou ouvrir une PR.
- Passer une feature à `prete` sans validation explicite du plan.
- Créer une fiche `.aios/` dans un dépôt qui suit une autre méthode, ou modifier les fichiers de cette méthode.
- Écrire la spec ou le plan dans le vault : ils vivent dans le dépôt. Le vault ne reçoit que le miroir `## Features`.
- Effacer des modifications non enregistrées de l'utilisateur.
