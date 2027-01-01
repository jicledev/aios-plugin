# Installer l'AIOS — procédure pour l'assistant

Ce document s'adresse à l'assistant IA (Claude Code ou Codex) à qui l'utilisateur a demandé d'installer l'AIOS. Si tu es un humain, lis plutôt le [README](README.md).

Tu installes l'AIOS pour une personne qui n'est peut-être pas technique. Règles de conduite pendant toute la procédure :

- Parle simplement, en français, sans jargon : pas de « plugin », « marketplace », « CLI », « repo » ni « commit ». Dis « le moteur de l'AIOS » et « ton vault » (le dossier où vivra ta mémoire).
- Avant chaque commande qui demandera une autorisation, dis en une phrase ce que tu vas faire et pourquoi, pour que l'utilisateur sache quoi accepter.
- En cas d'erreur, explique-la en une phrase et dis ce que l'utilisateur peut faire. Ne relance pas indéfiniment la même commande.
- Une étape à la fois. Quand c'est à l'utilisateur d'agir (taper quelque chose, redémarrer), donne-lui le texte exact à taper et attends sa réponse.
- Tu n'installes rien d'autre que ce qui est décrit ici, et tu ne modifies pas les réglages de l'ordinateur.

## Avant de commencer

1. **Présente l'AIOS** en deux phrases : « L'AIOS transforme ce dossier en mémoire pour ton assistant (Claude ou Codex) : qui tu es, tes projets, tes règles. Rien n'est envoyé, publié, supprimé ou modifié sans ton accord, et tout est sauvegardé automatiquement. »

2. **Examine le dossier de la session** (le dossier courant).
   - **Il contient un fichier `.aios-vault`** : l'AIOS est déjà installé ici, peut-être avec une ancienne version. Dis-le, et rassure l'utilisateur : son vault est gardé tel quel, rien de son contenu ne sera effacé ni réécrit. Fais quand même l'étape 3 (une ancienne version n'avait peut-être pas besoin de uv), puis : Si tu es Codex, va à la section « Codex » (elle traite ce cas) ; sinon, passe à la section « Mettre à jour l'AIOS ».
   - **Il est vide** (ou ne contient que des fichiers cachés de configuration) : continue.
   - **Il contient d'autres fichiers** : dis ce que tu vois en une phrase, puis explique que l'AIOS a besoin d'un dossier dédié et ne transforme pas un dossier déjà utilisé. Propose à l'utilisateur de créer un dossier vide, par exemple `AIOS` dans ses Documents, d'ouvrir une nouvelle session (Claude Code) ou conversation (Codex) sur ce dossier, puis de recoller la même phrase. Arrête-toi là.

3. **Prépare l'ordinateur** (aussi dans Codex, avant sa section). L'AIOS a besoin de deux petits outils gratuits : **Git**, qui sert à la sauvegarde et au garde-fou, et **uv**, qui fait tourner les extensions de l'AIOS (la lecture des documents…) et apporte lui-même Python. L'utilisateur n'a rien à installer à la main : c'est toi qui le fais. Repère d'abord le système (Windows, macOS ou Linux), puis :

   **a. Git.** Lance `git --version`.
   - **La commande répond** : rien à faire.
   - **Windows** : annonce « J'installe Git, l'outil qui sauvegarde ton vault. Windows va peut-être te demander de l'autoriser : accepte. », puis lance :
     ```
     winget install --id Git.Git -e --source winget --scope user --silent --accept-package-agreements --accept-source-agreements
     ```
     Si la commande échoue à cause de `--scope user`, relance-la sans cette option. Si `winget` est introuvable, l'utilisateur l'installe lui-même depuis https://git-scm.com/download/win en gardant les options par défaut. Retiens que Git vient d'être installé.
   - **macOS** : `git --version` ouvre souvent une fenêtre du Mac qui propose d'installer les « outils de ligne de commande ». Dis à l'utilisateur de cliquer sur **Installer**, d'accepter, et de te prévenir quand c'est fini (quelques minutes). Relance ensuite `git --version`. Si aucune fenêtre ne s'est ouverte, lance `xcode-select --install` pour la faire apparaître.
   - **Linux** : tu ne peux pas taper le mot de passe de l'ordinateur à sa place. Donne-lui la commande à coller dans un terminal (`sudo apt install git` sur Ubuntu ou Debian, `sudo dnf install git` sur Fedora), puis attends qu'il te dise que c'est fait.

   **b. uv.** Lance `uv --version`. S'il répond, passe à **c**. Sinon, annonce « J'installe uv, le petit outil qui fait tourner les extensions de l'AIOS. », puis :
   - **Windows** : `winget install --id astral-sh.uv -e --source winget --silent --accept-package-agreements --accept-source-agreements`. Si `winget` est introuvable : `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`.
   - **macOS** : `brew install uv` si `brew --version` répond, sinon `curl -LsSf https://astral.sh/uv/install.sh | sh`.
   - **Linux** : `curl -LsSf https://astral.sh/uv/install.sh | sh` (ou `wget -qO- https://astral.sh/uv/install.sh | sh` si `curl` manque).

   Juste après l'installation, `uv` reste souvent introuvable dans cette session : utilise alors son chemin complet pour l'étape **c**, `"$env:LOCALAPPDATA\Microsoft\WinGet\Links\uv.exe"` (PowerShell) ou `"$LOCALAPPDATA/Microsoft/WinGet/Links/uv.exe"` (Bash) sous Windows, `~/.local/bin/uv` sur Linux et sur macOS sans Homebrew, `/opt/homebrew/bin/uv` sur macOS avec Homebrew (ou `~/.cargo/bin/uv`, `%USERPROFILE%\.local\bin\uv.exe` après le script). Retiens que uv vient d'être installé.

   **c. Python.** Lance `uv python install 3.12` (avec le chemin complet de uv si besoin). uv télécharge Python pour l'AIOS, sans toucher à un Python déjà présent sur l'ordinateur : l'utilisateur n'a pas à l'installer.

   **d. Un échec** à l'une de ces étapes : explique-le en une phrase. Pour Git, arrête-toi là (l'AIOS ne peut pas protéger le vault sans lui). Pour uv ou Python, continue : tout le reste de l'AIOS marche, et `/aios:verifier` réessaiera.

   **e. Git ou uv vient d'être installé** : l'app ne les voit qu'après un redémarrage. Dis à l'utilisateur : « Ferme complètement l'app (Claude ou ChatGPT/Codex), rouvre-la, ouvre une session sur ce même dossier et recolle la même phrase. Je reprendrai là où on en est. » Arrête-toi là. C'est le seul redémarrage de l'installation : à la relance, ces vérifications passent sans rien dire.


## Claude Code

1. **Choisis la voie.** Lance `claude --version`.

2. **Voie 1 : la commande répond.** Annonce que tu vas ajouter la source de l'AIOS puis installer le moteur, puis lance successivement :
   ```bash
   claude plugin marketplace add jicledev/aios-plugin
   ```
   ```bash
   claude plugin install aios@aios-marketplace
   ```
   Ces deux réponses ne sont pas des erreurs, c'est le cas d'une réinstallation ou d'un second vault :
   - **la source est déjà déclarée** : lance `claude plugin marketplace update aios-marketplace` à la place, puis passe à l'installation ;
   - **l'AIOS est déjà installé** : lance `claude plugin update aios@aios-marketplace` pour prendre la dernière version, puis continue.

3. **Voie 2 : la commande est introuvable.** C'est l'utilisateur qui tape les commandes, dans la zone de message de Claude Code. Donne-les une par une et attends son retour après chacune :
   ```
   /plugin marketplace add jicledev/aios-plugin
   ```
   ```
   /plugin install aios@aios-marketplace
   ```
   Si l'une des deux répond que c'est déjà fait (source déjà déclarée, AIOS déjà installé), ce n'est pas une erreur : continue. Le moteur sera mis à jour plus tard avec « mets à jour l'AIOS ».
   Si l'app de bureau ne reconnaît pas `/plugin`, guide-le dans le menu : bouton **+** à côté de la zone de message, **Plugins**, puis ajoute la source `jicledev/aios-plugin` et installe **aios**.

4. **Rends l'AIOS disponible sur le compte Claude.** Ce que tu viens d'installer ne vaut que pour Claude Code sur cet ordinateur (« Installé localement »). Les projets Claude ne le voient pas, même ouverts dans l'app de ce même ordinateur : pour que les commandes de l'AIOS y marchent, comme sur claude.ai et dans les sessions dans le cloud, l'utilisateur l'ajoute une fois à son compte. Cette étape s'oublie facilement : pose toujours la question « Utilises-tu les projets Claude, ou claude.ai ? », et si oui, fais-la maintenant. Tu ne peux pas le faire à sa place : guide-le une étape à la fois.
   - « Ouvre https://claude.ai/customize/plugins dans ton navigateur, connecté à ton compte Claude. »
   - « Clique sur **Ajouter**, en haut à droite, choisis d'ajouter une source depuis un dépôt (en anglais : **Add marketplace**, puis **Add from a repository**), et saisis : `jicledev/aios-plugin`. »
   - « Le plugin **aios** apparaît : installe-le, et vérifie qu'il est bien **activé**. »

   Ajoute que cela ne crée pas de doublon sur cet ordinateur : la copie installée ici reste celle qui sert. Si l'utilisateur ne veut pas, ou n'utilise ni les projets Claude ni claude.ai, passe : rien d'autre n'en dépend, il pourra le faire plus tard. S'il l'a déjà fait (second vault, réinstallation), passe aussi.

5. **Active le moteur.** Il ne sert qu'après un rechargement, et tu ne peux pas le lancer toi-même. Demande à l'utilisateur de taper :
   ```
   /reload-plugins
   ```
   S'il préfère, il peut aussi fermer la session et en rouvrir une nouvelle sur le même dossier.

6. **Lance l'installation du vault.** Une fois le rechargement fait, demande à l'utilisateur de taper :
   ```
   /aios:demarrer
   ```
   Explique ce qui va suivre : quelques questions sur lui, ses activités et ses projets, puis Claude prépare le vault. Compter une dizaine de minutes : le premier jour, l'AIOS n'installe que l'essentiel.

## Mettre à jour l'AIOS

- **Le moteur est installé**, c'est-à-dire que la commande `/aios:mettre-a-jour` existe dans cette session : demande à l'utilisateur de taper `/aios:mettre-a-jour`, ou de dire « mets à jour le vault ». Une fois la nouvelle version activée, l'AIOS lance de lui-même la vérification (`/aios:verifier`) : elle n'ajoute que ce que la nouvelle version demande, avec son accord. Inutile de relancer `/aios:demarrer`.
- **Le dossier est un vault mais le moteur n'est pas installé** sur cet ordinateur (nouvel ordinateur, réinstallation) : suis la section « Claude Code » ci-dessus. À l'étape 6, `/aios:demarrer` reconnaîtra le vault existant et lancera seulement la vérification, qui n'ajoute que ce qui manque.

## Codex

Si tu es Codex (l'app ChatGPT « Powered by Codex »), suis cette section à la place de « Claude Code ». L'app n'a pas de commande pour installer un plugin : c'est l'utilisateur qui clique, et tu le guides **une étape à la fois**, en attendant sa réponse avant la suivante. Les commandes de l'AIOS s'écrivent `$aios:…` dans Codex.

1. **Ajoute la source.** « Ouvre l'onglet **Plugins** de l'app, ajoute une source de plugins (marketplace) et saisis : `jicledev/aios-plugin`. »
2. **Installe le moteur.** « Le plugin **aios** apparaît, avec ses recettes : clique sur **Installer le plug-in**. » S'il est déjà installé, passe à l'étape suivante.
3. **Approuve les protections.** « L'app te demande d'approuver deux hooks de l'AIOS (ou une icône d'ancre avec un point jaune apparaît en bas de la zone de message) : approuve-les. » Explique en une phrase : ce sont le garde-fou (rien n'est envoyé ni supprimé sans toi) et la sauvegarde automatique ; sans cette approbation, ils ne tournent pas.
4. **Ouvre une nouvelle conversation** sur ce dossier (le projet du vault) : le moteur ne sert qu'à partir de là.
5. **Lance l'installation du vault.** Dans cette nouvelle conversation, l'utilisateur tape `$aios:demarrer`. Explique ce qui va suivre : quelques questions, puis le vault est prêt (une dizaine de minutes).

**Le dossier contient déjà `.aios-vault`** (vault installé avec Claude, ouvert pour la première fois dans Codex) : fais seulement les étapes 1 à 4, puis `$aios:verifier`, qui n'ajoutera que la partie Codex (les protections). Rien de son contenu ne change.

**Une limite à annoncer honnêtement** : dans Codex, le garde-fou ne peut pas demander l'accord de l'utilisateur, il bloque donc toute action sensible (envoyer, publier, supprimer, modifier ce qui existe), même confirmée. Codex peut préparer des brouillons ; l'envoi se fait dans l'app concernée ou depuis Claude.

**Après chaque mise à jour** du moteur dans Codex, l'icône d'ancre jaune revient : il faut réapprouver les hooks, sinon la sauvegarde et le garde-fou s'arrêtent sans prévenir.
