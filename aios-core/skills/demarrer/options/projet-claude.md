# Option — instructions d'un projet Claude (claude.ai)

**Ce que ça apporte.** Certains utilisent l'AIOS aussi dans un **projet** sur claude.ai (le site, l'app mobile, l'app de bureau en mode projet). Un projet ne lit pas l'`AGENTS.md` du vault comme le fait Claude Code dans le dossier : il faut en recopier le texte dans les **instructions du projet**. Cette option tient cette copie à jour : chaque fois que l'`AGENTS.md` change, l'AIOS prépare le nouveau texte et guide l'utilisateur pour le recoller.

**Pourquoi l'utilisateur colle lui-même.** claude.ai n'offre aucun moyen à l'assistant de modifier les instructions d'un projet : seul l'utilisateur peut le faire, dans les réglages du projet. Tu prépares tout, tu copies le texte dans le presse-papiers si l'utilisateur l'accepte, et tu le guides une étape à la fois.

Les chemins sont donnés par rapport au dossier de la skill `demarrer`. Le vault est le dossier courant.

**Les lignes de `.aios-vault`.**
- `projet-claude: oui` ou `projet-claude: non` : la réponse de l'utilisateur. Elle remplace l'ancienne ligne `projet-claude:`.
- `projet-claude-copie: <empreinte>` : l'empreinte de l'`AGENTS.md` au moment de la dernière copie, donnée par `git hash-object AGENTS.md` dans le vault. Elle remplace l'ancienne ligne du même nom.
Écris ces lignes sans toucher aux autres.

**L'empreinte.** Lance `git hash-object AGENTS.md` dans le vault. Si elle est égale à la valeur de `projet-claude-copie:`, les instructions du projet sont à jour.

## Étapes

1. **La question, une seule fois.** Si `.aios-vault` n'a pas de ligne `projet-claude:`, demande : « Utilises-tu aussi l'AIOS dans un projet sur claude.ai, avec ton AGENTS.md dans les instructions du projet ? »
   - **Non** : écris `projet-claude: non`. Dis qu'il suffit de dire « mets à jour mes instructions de projet » si ça change. Arrête-toi là.
   - **Oui** : écris `projet-claude: oui`, puis continue.
   - Si la ligne vaut déjà `non` et que l'utilisateur n'a rien demandé, arrête-toi là sans rien dire. S'il a demandé « mets à jour mes instructions de projet », écris `projet-claude: oui` et continue.
2. **À jour ?** Calcule l'empreinte. Si elle est égale à `projet-claude-copie:`, dis en une ligne que les instructions du projet sont à jour, sauf si l'utilisateur a demandé la copie : fais-la alors quand même. Sinon, continue.
3. **Copier.** Voir la section suivante.

## Copier

1. **Préparer le texte.** Le texte à coller est l'`AGENTS.md` du vault, tel quel, précédé de ce paragraphe (avec l'empreinte courte, ses 7 premiers caractères, et la date du jour) :

   > Ces instructions sont une copie de l'AGENTS.md de mon vault AIOS (empreinte `<7 caractères>`, copiée le AAAA-MM-JJ). Si tu peux lire mon vault et que son AGENTS.md ne correspond plus à ce texte, dis-le-moi en une ligne au début de ta réponse, pour que je mette à jour ces instructions depuis le vault (« mets à jour mes instructions de projet »).

   Écris ce texte dans un fichier temporaire **hors du vault** (le dossier temporaire du système), jamais dans le vault.
2. **Le presse-papiers.** Demande : « Je mets le nouveau texte dans ton presse-papiers ? » Après un « oui », copie le fichier temporaire selon le système :
   - Mac : `pbcopy < "<fichier>"`
   - Windows : `powershell.exe -NoProfile -Command "Get-Content -Raw -Encoding UTF8 '<fichier>' | Set-Clipboard"`
   - Linux : `wl-copy < "<fichier>"`, ou à défaut `xclip -selection clipboard < "<fichier>"`
   Si la commande échoue ou si l'utilisateur refuse, affiche le texte complet dans un bloc à copier.
3. **Guider le collage**, une étape à la fois, en attendant sa réponse avant la suivante :
   - « Ouvre ton projet sur claude.ai (https://claude.ai/projects), puis ses **instructions** : la partie « Instructions » du panneau ou des réglages du projet (« Set project instructions » si l'app est en anglais). »
   - « Sélectionne tout l'ancien texte, remplace-le en collant le nouveau, puis enregistre. »
4. **Noter la copie.** Quand l'utilisateur confirme que c'est fait, écris `projet-claude-copie: <empreinte complète>` dans `.aios-vault`. S'il remet à plus tard, n'écris rien : l'AIOS le lui rappellera au début d'une prochaine session.

## Le rappel automatique

Dans Claude Code, au début de chaque session ouverte dans le vault, le script `../../scripts/fin-session.sh` compare l'empreinte de l'`AGENTS.md` à `projet-claude-copie:` quand `projet-claude: oui`. Si elles diffèrent, il te demande de proposer la copie, une seule fois par version de l'`AGENTS.md`. Tu n'as rien à programmer.

## Ce que tu ne fais jamais

- Prétendre avoir modifié les instructions du projet toi-même.
- Écrire le texte à coller dans le vault, ou y enregistrer un mot de passe.
- Écrire `projet-claude-copie:` avant que l'utilisateur ait confirmé le collage.
- Ouvrir le navigateur de l'utilisateur ou y agir à sa place.
