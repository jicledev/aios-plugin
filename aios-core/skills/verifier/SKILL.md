---
name: verifier
description: Vérifie qu'un vault AIOS déjà installé est à jour avec la version du moteur — l'outil des extensions, les fichiers et réglages qui manquent, les nouvelles règles d'AGENTS.md, la protection des connecteurs, les options actives — et ne complète que ce qui manque, avec accord. Lancée après une mise à jour de l'AIOS. À utiliser aussi quand l'utilisateur dit « vérifie l'AIOS », « vérifie ma configuration », « est-ce que tout est bien configuré », « check », « mettre à jour mon AGENTS.md ».
argument-hint: "(aucun)"
---

# Vérifier la configuration de l'AIOS

Tu vérifies que le vault de l'utilisateur correspond à la version du moteur de l'AIOS qui tourne, et tu complètes seulement ce qui manque. Tu ne poses aucune question sur l'utilisateur (son profil, ses projets) : c'est le rôle de `demarrer`. L'utilisateur n'est peut-être pas technique : parle simplement, sans jargon (pas de « YAML », « commit », « hook » sauf s'il les emploie). Quand tout est déjà en ordre, une étape passe **sans rien dire** : le compte rendu final suffit.

Tu peux tourner dans **Claude Code** ou dans **Codex** (l'app ChatGPT). Tu es dans Codex si la variable d'environnement `CODEX_SHELL` vaut `1` ou si tes outils viennent de Codex. Sinon, tu es dans Claude Code. Les commandes s'écrivent `/aios:…` dans Claude Code et `$aios:…` dans Codex : donne toujours la forme qui correspond à l'outil de l'utilisateur.

**Lancer un script du plugin dans Codex.** Codex exécute les commandes avec PowerShell, où `bash` désigne Linux (WSL), pas le Bash de Git. Trouve d'abord le Bash de Git, puis lance le script avec lui :
```powershell
$c = @(); $e = git --exec-path; if ($e) { $c += Split-Path (Split-Path (Split-Path $e)) }; $c += Join-Path $env:ProgramFiles 'Git'; $c += Join-Path $env:LOCALAPPDATA 'Programs\Git'
$b = $c | Where-Object { $_ } | ForEach-Object { Join-Path $_ 'bin\bash.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
& $b "<chemin du script>" "<arguments>"
```

Les chemins sont donnés par rapport au dossier de cette skill. Les fichiers d'options sont dans `../demarrer/options/`. La **version du moteur** est celle de `../../.claude-plugin/plugin.json`.

**Lancée par `demarrer`** pour un vault neuf, cette skill fait les mêmes étapes : la plupart n'ont alors rien à faire et passent sans rien dire. `demarrer` reprend la main après l'étape 10 et fait lui-même la sauvegarde et la conclusion.

## Étapes

1. **Vérifier le dossier.**
   - Le vault est le dossier de la session. S'il ne contient pas `.aios-vault`, ce n'est pas un vault : dis-le et propose `/aios:demarrer` (`$aios:demarrer` dans Codex) pour l'installer. Arrête-toi là.
   - **Dans Codex**, vérifie aussi Git : lance `git --version`. S'il manque, explique que l'AIOS a besoin d'un petit outil gratuit, Git for Windows (https://git-scm.com/download/win, options par défaut), puis de fermer et rouvrir l'app et de relancer `$aios:verifier`. Arrête-toi là.
   - Annonce en une phrase : « Je vérifie que ton vault est à jour avec la version X de l'AIOS. Je ne change rien sans ton accord. »

2. **L'outil uv.** uv fait tourner les extensions de l'AIOS (le serveur `aios` : lecture des documents, et les extensions à venir). Lance `uv --version` : s'il répond, passe à l'étape 3 sans rien dire. Sinon, lis `../demarrer/options/uv.md` et suis-le : il installe uv selon le système, et un échec ne bloque jamais la vérification.

3. **Compléter la structure.** Lance le script fourni par le plugin, situé à `../../scripts/poser-structure.sh` :
   - **Dans Claude Code :**
     ```bash
     bash "<dossier de cette skill>/../../scripts/poser-structure.sh" "<dossier courant>"
     ```
   - **Dans Codex :** avec le Bash de Git, comme expliqué plus haut : `& $b "<dossier de cette skill>/../../scripts/poser-structure.sh" "<dossier courant>"`.

   Il ne remplace jamais un fichier existant : il n'ajoute que les dossiers et fichiers que la nouvelle version apporte. Retiens ce qui a été créé pour le compte rendu.

4. **Mettre à niveau les règles.** Les règles génériques d'`AGENTS.md` évoluent avec le moteur, mais l'`AGENTS.md` du vault n'est jamais réécrit d'office : tu proposes, l'utilisateur décide.
   1. Lis la ligne `regles:` de `.aios-vault` et la version du moteur. Si `regles:` vaut déjà la version du moteur, passe cette étape sans rien dire — sauf si l'utilisateur a demandé « mets à jour mon AGENTS.md » : fais-la alors quand même. Si la ligne manque, le vault date d'avant ce mécanisme : continue.
   2. Lis le journal des règles du moteur (`../../schemas/regles-agents.md`) : tout le fichier si la ligne `regles:` manque ou si l'utilisateur a demandé la mise à jour, sinon seulement les versions postérieures à sa valeur. Lis aussi le template (`../../template/AGENTS.md`) et l'`AGENTS.md` du vault.
   3. Relève ce qui manque au vault dans les sections génériques (« Où trouver quoi », « Sources de vérité », « Règles de rangement », « Mes recettes » pour sa phrase d'introduction, « Conventions », « Sécurité », « Corrections », « Fin de session ») :
      - une section ou une règle du template absente du vault (une règle que le vault contient sous une autre formulation n'est pas absente : ne la propose pas) ;
      - une phrase du vault identique à un « Ancien » du journal, à remplacer par son « Nouveau ».
      Toute autre phrase qui diffère du template est une règle que l'utilisateur a écrite ou réécrite : n'y touche pas. En cas de doute, montre les deux versions et demande. Le journal sert à reconnaître les phrases remplacées et à expliquer chaque règle ; c'est la comparaison avec le template qui dit ce qui manque. Une règle refusée peut donc être reproposée à la version suivante : c'est voulu.
   4. Ne touche jamais aux parties personnelles : « Qui je suis », les objectifs, « Mes domaines », « Projets actifs », les lignes de « Sources de vérité » propres à l'utilisateur, les lignes de recettes.
   5. S'il n'y a rien à proposer, passe sans rien dire. Sinon, montre les changements groupés par section, texte avant et après, avec une phrase sur ce que chacun apporte. L'utilisateur accepte tout, une partie, ou rien. Applique seulement ce qui est accepté.
   6. Écris ou remplace la ligne `regles: <version du moteur>` dans `.aios-vault`, sans toucher aux autres lignes, que les changements aient été acceptés ou non. S'il y a eu des refus, dis que les règles refusées ne seront pas reproposées avant une prochaine version, et qu'il suffit de dire « mets à jour mon AGENTS.md » pour les revoir.

5. **Compléter les réglages**, dans Claude Code seulement. Un vault posé par une ancienne version a gardé son `.claude/settings.json`, que l'étape 3 ne remplace jamais. Compare-le au modèle du moteur (`../../template/.claude/settings.json`) : relève les entrées de `permissions.allow` et `permissions.deny` absentes du vault, et les clés de premier niveau absentes (par exemple `worktree`). S'il n'en manque aucune, passe sans rien dire. Sinon, dis en une phrase ce que chacune apporte (une autorisation pour un outil de l'AIOS, une protection de plus) et, après accord, ajoute-les sans retirer ni modifier ce qui y est déjà : `permissions.ask` et les réglages de l'utilisateur restent tels quels. Si le fichier n'est pas un JSON lisible, n'y touche pas et dis-le.

6. **Verrouiller les connecteurs.**
   - Parcours la liste des outils MCP (`mcp__…`) disponibles dans cette session. Retiens ceux que le garde-fou du plugin juge sensibles, avec la même règle que `../../scripts/garde.sh` (lis-le) : dans la partie du nom après le dernier `__`, découpée en mots (camelCase, `_`, `-`, `.`), un mot de `VERBES_SENSIBLES`, ou, à défaut, l'un des mots de `SOUS_CHAINES` collé à d'autres (ex. `sendemail`). S'y ajoutent les modifications : un mot de `VERBES_MODIFICATION`, sauf si le nom contient le mot `draft` ou `drafts` (un brouillon reste libre), si un mot de `VERBES_LECTURE` vient avant (c'est une lecture), ou si c'est un outil de l'app Claude elle-même (serveur `ccd_…`, par exemple `mcp__ccd_turn__update_plan`) : ceux-là n'entrent dans la liste que pour leurs verbes sensibles. S'y ajoute enfin la création d'un événement d'agenda : un mot de `VERBES_CREATION` dans un nom qui contient aussi un mot de `NOMS_AGENDA` (par exemple `create_event`), avec les mêmes exemptions de brouillon et de lecture. S'y ajoutent enfin les outils que `../../scripts/garde-table.txt` (une ligne `outil<TAB>sensibilité<TAB>capacité`) déclare `modification` ou `sensible` : le garde-fou les garde aussi, même si leur nom ne le trahit pas.
   - **Dans Claude Code :**
     - Retire de la liste les outils déjà présents dans `permissions.ask` de `.claude/settings.json` du vault. S'il n'en reste aucun, passe sans rien dire.
     - Sinon, montre ceux qui restent à l'utilisateur, groupés par connecteur, et explique : « Pour ces actions — envoyer, publier, supprimer, modifier ce qui existe, créer un événement d'agenda — je te demanderai toujours ton accord, même en mode automatique. Le reste des créations (une page, un brouillon) est libre. »
     - Après accord, ajoute leurs noms exacts (`mcp__<serveur>__<outil>`) au tableau `permissions.ask` de `.claude/settings.json` du vault, sans retirer ce qui y est déjà.
     - Exception : dans le serveur `scheduled-tasks` (les tâches programmées de l'app de bureau), `create_scheduled_task` et les outils `list_…` ne sont pas sensibles. Ils créent ou listent des tâches sur cet ordinateur sans rien envoyer, et le garde-fou les laisse passer. Ne les ajoute pas à `permissions.ask`. Modifier, supprimer ou lancer une tâche existante reste sensible.
     - Si aucun connecteur n'est branché, dis-le en une ligne : le garde-fou du plugin protégera les connecteurs ajoutés plus tard, et relancer `/aios:verifier` complétera la liste.
   - **Dans Codex :**
     - **Vérifie d'abord que les protections tournent.** Lis `.git/aios-sauvegarde.log` : la sauvegarde y écrit une ligne datée à la fin de chacune de tes réponses, et le garde-fou est approuvé en même temps qu'elle. S'il n'existe pas ou n'a aucune ligne d'aujourd'hui, n'annonce aucune protection : demande à l'utilisateur de cliquer sur l'icône d'**ancre** avec un point jaune (en bas de la zone de message) et d'approuver les deux hooks de l'AIOS, puis d'ouvrir une nouvelle conversation et de relancer `$aios:verifier`. Arrête-toi là.
     - N'écris aucun réglage. Codex ne sait pas demander ton accord pour ces actions : le garde-fou les bloque toutes, même si l'utilisateur confirme. La première fois (vault neuf, ou premier passage dans Codex), montre la liste groupée par connecteur et explique : « Dans Codex, ces actions sont bloquées par sécurité : je ne peux ni envoyer, ni publier, ni supprimer, ni modifier ce qui existe déjà, ni créer un événement d'agenda à ta place. Je peux en revanche créer une page, et préparer un brouillon ; tu l'envoies toi-même depuis l'app concernée (Gmail…), ou tu me le demandes depuis Claude. » Les connecteurs branchés plus tard sont bloqués de la même façon, sans rien à refaire.

7. **Faire le point des connecteurs.** Lis `../../connecteurs/resolution.md`. Relève les capacités dont l'utilisateur a besoin : celles de la ligne `capacites:` de chaque recette de `30-ressources/recettes/`, et celles que citent les commandes de l'AIOS (section « Capacités citées par les commandes de l'AIOS »). Pour chacune, regarde si un de ses outils est dans ta liste d'outils.
   - Si quelque chose manque, montre en trois lignes au plus ce qui est branché et ce qui manque, en langage simple (« ton agenda est connecté ; ton Gmail ne l'est pas, ta recette « compte rendu » en aura besoin »), et dis où le brancher : dans Claude, les connecteurs de l'app (Réglages, Connecteurs) ; dans Codex, l'onglet Plugins.
   - Si rien ne manque, passe sans rien dire. Ne branche rien toi-même et n'insiste pas : c'est une information.

8. **Options actives.**
   - **Vault installé avant la version 0.9.0** (son `.aios-vault` n'a pas de ligne `installe:`) : écris `installe: avant-0.9.0`, puis les lignes manquantes d'après l'état réel, sans toucher aux autres lignes :
     - `brief: oui` si une tâche « Brief du matin » existe pour ce vault (dans Claude Code, `aios-brief-du-matin` dans `list_scheduled_tasks`) ;
     - `rappel: oui` si une tâche « Rappel du bilan » existe (`aios-rappel-bilan`) ;
     - `github: oui` si `git remote get-url origin` répond ;
     - `import: fait`, car la question lui a été posée à l'installation.
     Ne propose rien : c'est le bilan qui propose les options.
   - Puis, pour chaque option active (`brief: oui`, `rappel: oui`, `documents: drive:AIOS` dans `.aios-vault`), lis son fichier dans `../demarrer/options/` (`taches-programmees.md`, `documents.md`) et ne fais que sa section « À chaque relance ». Une option qui n'est pas active n'est pas lue. Ne propose aucune option nouvelle ici.

9. **Instructions d'un projet Claude.** Un projet sur claude.ai ne lit pas l'`AGENTS.md` du vault : l'utilisateur en recopie le texte dans les instructions du projet. Si la ligne `projet-claude: non` est dans `.aios-vault`, passe sans rien dire. Sinon, lis `../demarrer/options/projet-claude.md` et suis-le : il pose la question une seule fois, puis, si l'utilisateur a un tel projet et que l'`AGENTS.md` a changé depuis la dernière copie, prépare le nouveau texte et le guide pour le recoller.

10. **Noter la vérification.** Écris ou remplace la ligne `verifie: <version du moteur>` dans `.aios-vault`, sans toucher aux autres lignes, même si l'utilisateur a refusé certains ajouts. Elle dit que ce vault a été vérifié pour cette version : l'AIOS ne reproposera pas la vérification avant la prochaine mise à jour. Si tu as été lancée par `demarrer`, rends-lui la main ici.

11. **Enregistrer.** Si quelque chose a changé dans le vault : `git add -A`, puis, seulement s'il y a des changements (`git diff --cached --quiet` échoue), `git commit -m "AIOS : vérification pour la version <version du moteur>"`.

12. **Compte rendu**, en quatre lignes au plus :
    - si rien n'a changé : « Ton vault est à jour avec la version X de l'AIOS. Rien à changer. » ;
    - sinon, ce qui a été ajouté ou installé, une ligne par sujet (outil des extensions, fichiers, règles d'`AGENTS.md`, réglages, connecteurs protégés), et ce qui a été refusé ;
    - ce qui manque et que seul l'utilisateur peut faire (un connecteur à brancher, des instructions de projet à recoller) ;
    - si uv vient d'être installé (étape 2) ou si le serveur `aios` n'a pas démarré : « Ferme puis rouvre l'app sur ce dossier : les extensions de l'AIOS (lecture de tes documents…) seront alors prêtes. »

## Ce que tu ne fais jamais

- Poser les questions du profil (qui tu es, tes objectifs, tes projets) ou réécrire les parties personnelles d'`AGENTS.md` : c'est `demarrer` qui s'en occupe, sur demande.
- Écraser ou vider un fichier existant.
- Ajouter une règle, un réglage ou une protection sans accord.
- Proposer une option nouvelle (import, brief, sauvegarde en ligne, documents) : c'est le bilan qui les propose.
- Mettre à jour le moteur lui-même : c'est `mettre-a-jour`.
- Modifier la configuration Git globale de l'utilisateur, ou écrire dans la configuration globale de Codex.
- Lancer un script du plugin avec `bash` tout court dans Codex.
- Enregistrer un mot de passe, une clé ou un code dans le vault.
