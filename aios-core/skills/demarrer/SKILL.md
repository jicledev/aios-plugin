---
name: demarrer
description: Installe et personnalise un vault AIOS, puis active ses options à la demande. À utiliser au premier lancement dans un dossier vide, ou quand l'utilisateur dit « démarrer », « mettre à jour mes instructions de projet », « refaire mon profil », « changer l'heure de mon brief », « active le brief », « je veux le brief du matin », « sauvegarde en ligne », « active les documents » « active le rappel du bilan », « branche mes comptes Meta » ou « je veux publier sur Facebook ou Instagram ».
argument-hint: "(aucun)"
---

# Démarrer l'AIOS

Tu installes le vault AIOS de l'utilisateur dans le dossier courant, puis tu le personnalises par une conversation. La partie technique (l'outil des extensions, les réglages, la protection des connecteurs, les règles d'`AGENTS.md` à jour) est faite par la skill `verifier`, que tu lances à l'étape 5 ; après une mise à jour de l'AIOS, c'est elle seule qui tourne, pas `demarrer`. L'utilisateur n'est peut-être pas technique : parle simplement, une question à la fois, sans jargon (pas de « YAML », « commit », « hook » sauf s'il les emploie).

Tu peux tourner dans **Claude Code** ou dans **Codex** (l'app ChatGPT). Tu es dans Codex si la variable d'environnement `CODEX_SHELL` vaut `1` ou si tes outils viennent de Codex. Sinon, tu es dans Claude Code. Les commandes s'écrivent `/aios:…` dans Claude Code et `$aios:…` dans Codex : donne toujours la forme qui correspond à l'outil de l'utilisateur.

**Lancer un script du plugin dans Codex.** Codex exécute les commandes avec PowerShell, où `bash` désigne Linux (WSL), pas le Bash de Git. Trouve d'abord le Bash de Git, puis lance le script avec lui :
```powershell
$c = @(); $e = git --exec-path; if ($e) { $c += Split-Path (Split-Path (Split-Path $e)) }; $c += Join-Path $env:ProgramFiles 'Git'; $c += Join-Path $env:LOCALAPPDATA 'Programs\Git'
$b = $c | Where-Object { $_ } | ForEach-Object { Join-Path $_ 'bin\bash.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
& $b "<chemin du script>" "<arguments>"
```

**Le premier jour, tu poses le socle, rien de plus** (dont l'outil uv, installé par la vérification de l'étape 5). Les options (importer du contenu existant, brief du matin, sauvegarde en ligne, documents) viennent ensuite : le bilan de la semaine en propose une à la fois, et l'utilisateur peut en demander une quand il veut. Si cette skill a été lancée pour activer une option dans un vault déjà installé, va directement à « À la demande ».

## Étapes

1. **Vérifier le dossier.**
   - Le vault est **toujours** le dossier de la session (le dossier courant). Les protections et la sauvegarde automatique ne fonctionnent que dans une session ouverte *dans* le vault.
   - Si l'utilisateur veut son vault ailleurs (il cite un autre dossier, ou le dossier courant est un projet de code, un dépôt existant, son dossier personnel…), ne pose rien. Explique simplement : « Pour que l'AIOS fonctionne, il faut rouvrir une session (Claude Code) ou une conversation (Codex) dans le dossier du vault, puis relancer `/aios:demarrer` (ou `$aios:demarrer` dans Codex). » Propose de créer le dossier vide s'il n'existe pas, puis arrête-toi là.
   - **Dans Codex**, vérifie aussi Git : lance `git --version`. S'il manque, explique que l'AIOS a besoin d'un petit outil gratuit, Git for Windows (https://git-scm.com/download/win, options par défaut), puis de fermer et rouvrir l'app et de relancer `$aios:demarrer`. Arrête-toi là.
   - Si le dossier courant contient déjà `.aios-vault`, le vault est déjà installé : ne refais pas le socle.
     - L'utilisateur demande une option (voir « À la demande ») : va directement à « À la demande ».
     - Il demande « refaire mon profil » : fais seulement les étapes 3 et 4, en ne demandant que ce qui a changé, puis l'étape 6.
     - Sinon (un simple « démarrer », après une mise à jour, ou un vault installé avec Claude et ouvert pour la première fois dans Codex, ou l'inverse) : dis en une phrase que le vault est déjà installé et que tu vérifies sa configuration, puis lis `../verifier/SKILL.md` (par rapport au dossier de cette skill) et suis-la entièrement. Termine en une ligne : « Pour refaire ton profil, dis « refaire mon profil ». » Arrête-toi là.
   - S'il est vide, continue.
   - S'il contient d'autres fichiers sans `.aios-vault`, dis ce que tu vois et demande confirmation avant de continuer (rien ne sera écrasé, mais le dossier deviendra un vault).

2. **Poser la structure.** Lance le script fourni par le plugin, situé à `../../scripts/poser-structure.sh` par rapport au dossier de cette skill :
   - **Dans Claude Code :**
     ```bash
     bash "<dossier de cette skill>/../../scripts/poser-structure.sh" "<dossier courant>"
     ```
   - **Dans Codex :** avec le Bash de Git, comme expliqué plus haut : `& $b "<dossier de cette skill>/../../scripts/poser-structure.sh" "<dossier courant>"`.

   Il ne remplace jamais un fichier existant. Résume en une phrase ce qui a été créé.

   Ajoute aussitôt à `.aios-vault` la ligne `installe: <version du moteur>` (version lue dans `../../.claude-plugin/plugin.json`, par rapport au dossier de cette skill), sans toucher aux autres lignes. Elle distingue un vault neuf d'un vault installé avant la version 0.9.0.

3. **Interview.** Une question à la fois, en reformulant brièvement chaque réponse :
   1. Qui es-tu et quelle est ton activité ?
   2. Tes 1 à 3 objectifs pour ce trimestre ?
   3. Tes responsabilités permanentes (tes « casquettes ») ? → futurs domaines.
   4. Tes projets en cours, avec une échéance si elle existe ? Pour chacun : y a-t-il du code ? Si oui, l'adresse GitHub et le dossier local.
   5. Où vivent tes autres données (ventes, contacts, agenda, documents partagés) ?
   6. Comment écris-tu ? Demande 1 ou 2 textes que l'utilisateur aime, ou propose de le faire plus tard.

4. **Écrire le contexte, après validation.**
   - Montre le brouillon des sections personnelles d'`AGENTS.md` (les repères `<!-- à remplir … -->`). Écris seulement après accord, en remplaçant les repères. Ne touche pas aux règles génériques.
   - Crée une fiche par domaine (`20-domaines/<nom>/README.md`) et par projet (`10-projets/<nom>/README.md`) selon les schémas du plugin (`../../schemas/domaine.md`, `../../schemas/projet.md`). En-têtes plats, noms en minuscules avec tirets. Pour un projet avec du code, remplis `code_repo`, `code_local`, `code_stack`.
   - Remplis `30-ressources/ma-voix.md` avec ce que tu as appris (ou laisse les repères si reporté).
   - Liste les domaines et projets en `[[liens]]` dans `AGENTS.md`.
   - Pour un vault neuf, ajoute à `.aios-vault` la ligne `regles: <version du moteur>` (version lue dans `../../.claude-plugin/plugin.json`), sans toucher aux autres lignes : ses règles sont celles de cette version.

5. **Vérifier la configuration.** Lis `../verifier/SKILL.md` (par rapport au dossier de cette skill) et suis ses étapes 2 à 10 : l'outil uv, les réglages, la protection des connecteurs, le point des connecteurs, les instructions d'un projet Claude (`options/projet-claude.md`), puis la ligne `verifie:`. Sur un vault neuf, la plupart passent sans rien dire. Ne fais pas son enregistrement ni son compte rendu : les étapes 6 et 8 s'en chargent. Retiens si uv vient d'être installé, pour la conclusion.

6. **Sauvegarde.**
   - Si `git config user.name` ou `user.email` est vide dans le vault, demande un nom et un email (ou l'adresse « noreply » GitHub) et configure-les **localement** (`git config user.name …` sans `--global`).
   - Enregistre l'état actuel : `git add -A`, puis, seulement s'il y a des changements (`git diff --cached --quiet` échoue), `git commit -m "AIOS : installation du vault"` (ou `"AIOS : mise à jour du profil"` lors d'une relance).
   - La sauvegarde en ligne (GitHub) est une option : ne la propose pas ici.

7. **Rappel du bilan.** Pose une seule question : « Veux-tu un rappel pour faire ton bilan de la semaine ? (le dimanche à 18 h par défaut) ». C'est le bilan qui fait vivre l'AIOS et qui proposera les options : sans rappel, on l'oublie.
   - Si la ligne `rappel:` existe déjà dans `.aios-vault`, ne repose pas la question.
   - Pour un vault déjà installé qui n'a pas cette ligne, regarde d'abord si la tâche « Rappel du bilan » existe (dans Claude Code, `aios-rappel-bilan` dans `list_scheduled_tasks`) : si oui, écris `rappel: oui`, sans toucher aux autres lignes, et ne pose pas la question.
   - Après un « oui », lis `options/taches-programmees.md` (dans le dossier de cette skill) et ne fais que sa partie « Rappel du bilan », avec sa « Mécanique commune ». Il écrit la ligne `rappel: oui`.
   - Après un « non », écris `rappel: non` dans `.aios-vault`, sans toucher aux autres lignes.
   - Sans app de bureau (aucun outil de tâches programmées), le rappel est reporté : dis-le en une ligne et continue. Le socle se termine quand même.

8. **Conclure** en quatre lignes au plus :
   - ce qui est en place ;
   - les commandes utiles (`/aios:brief`, `/aios:capture`, `/aios:bilan`, `/aios:etat-projet`, `/aios:importer`, `/aios:lire`, `/aios:creer-recette` dans Claude Code ; `$aios:brief`, `$aios:capture`, `$aios:bilan`, `$aios:etat-projet`, `$aios:importer`, `$aios:lire`, `$aios:creer-recette` dans Codex), et, après chaque mise à jour de l'AIOS, `/aios:verifier` (`$aios:verifier` dans Codex), que l'AIOS proposera de lui-même ;
   - le premier rendez-vous : « Fais ton premier bilan dans une semaine : dis simplement « bilan ». » ;
   - les options, en une ligne : « Plus tard, je te proposerai une à une : importer tes notes, un brief du matin, une sauvegarde en ligne, la lecture de tes documents. Tu peux en demander une quand tu veux. »
   Si uv vient d'être installé (étape 5) ou si le serveur `aios` n'a pas démarré, ajoute une ligne : « Ferme puis rouvre l'app sur ce dossier : les extensions de l'AIOS (lecture de tes documents…) seront alors prêtes. »
   Ajoute en une phrase que le dossier peut s'ouvrir dans Obsidian (« Ouvrir un dossier comme coffre ») pour lire et naviguer.

## À la demande

Quand l'utilisateur demande une option dans un vault déjà installé, ne refais pas le socle : lis le fichier de l'option dans `options/` (dans le dossier de cette skill) et suis-le.

| L'utilisateur dit | Fichier à suivre |
|---|---|
| « active le brief », « je veux le brief du matin » | `options/taches-programmees.md`, partie « Brief du matin » |
| « changer l'heure de mon brief » | `options/taches-programmees.md`, section « À chaque relance » |
| « active le rappel du bilan » | `options/taches-programmees.md`, partie « Rappel du bilan » |
| « sauvegarde en ligne » | `options/github.md` |
| « active les documents » | `options/documents.md` |
| « importe mes notes » | `options/importer.md` |
| « branche mes comptes Meta », « je veux publier sur Facebook ou Instagram » | `options/meta.md` |
| « mets à jour mes instructions de projet », « recopie mon AGENTS.md dans mon projet Claude » | `options/projet-claude.md` |

Une option déjà refusée (`brief: non`, `rappel: non`, `github: non`, `import: non`, `documents: aucun`, `meta: non`) ou reportée (`…-plus-tard:`) s'active de la même façon : le fichier de l'option remplace sa ligne dans `.aios-vault`.

Si le dossier courant n'est pas un vault (pas de `.aios-vault`), commence par le socle.

## Ce que tu ne fais jamais

- Installer le vault dans un autre dossier que le dossier de la session.
- Écraser ou vider un fichier existant.
- Remplir `AGENTS.md` avec des suppositions que l'utilisateur n'a pas validées.
- Créer un dépôt **public**, ou créer un dépôt / pousser sans accord explicite.
- Modifier la configuration Git globale de l'utilisateur.
- Écrire dans la configuration globale de Codex (dans le dossier personnel de l'utilisateur).
- Programmer le brief dans les deux apps à la fois.
- Refaire tout le socle sur un vault déjà installé : la vérification (`verifier`) suffit.
- Proposer une option le premier jour (import, brief, sauvegarde en ligne, documents) : c'est le bilan qui les propose, une par semaine.
- Lancer un script du plugin avec `bash` tout court dans Codex.
- Enregistrer un mot de passe, une clé ou un code dans le vault.
