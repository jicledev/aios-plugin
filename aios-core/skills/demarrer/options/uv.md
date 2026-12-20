# Socle — l'outil uv

**Ce que ça apporte.** uv fait tourner les extensions de l'AIOS : le serveur `aios`, qui lit tes documents, et les extensions à venir. Sans lui, le reste de l'AIOS marche (mémoire, recettes, garde-fou, sauvegarde), mais pas les extensions.

Lu par l'étape 1 bis de `demarrer` quand `uv --version` ne répond pas.

1. **Annonce** : « J'installe un petit outil gratuit (uv), qui fait tourner les extensions de l'AIOS, comme la lecture de tes documents. Ton ordinateur va peut-être te demander de l'autoriser. »
2. **Installe-le selon le système** :
   - **Windows** (Codex, ou Claude Code sous Windows) : `winget install --id astral-sh.uv -e` ;
   - **macOS** : `brew install uv` si `brew --version` répond, sinon `curl -LsSf https://astral.sh/uv/install.sh | sh` ;
   - **Linux** : `curl -LsSf https://astral.sh/uv/install.sh | sh`.
3. **Vérifie** avec `uv --version`. Juste après l'installation, la commande reste souvent introuvable dans la session en cours : essaie alors le chemin complet, `"$env:LOCALAPPDATA\Microsoft\WinGet\Links\uv.exe" --version` dans Codex, `"$LOCALAPPDATA/Microsoft/WinGet/Links/uv.exe" --version` dans Claude Code sous Windows, `~/.local/bin/uv --version` ou `/opt/homebrew/bin/uv --version` sur macOS et Linux. Si l'un répond, l'installation a réussi.
4. **Installé pendant cette session** : le serveur `aios` n'a pas pu démarrer avec elle. Retiens-le pour la conclusion de `demarrer` (étape 9) : il faudra fermer puis rouvrir l'app (Claude ou ChatGPT/Codex) sur ce dossier pour que les extensions soient là. Ne l'interromps pas maintenant.
5. **Échec** : dis-le simplement, sans bloquer l'installation : « Je n'ai pas pu installer l'outil des extensions. Tout le reste de l'AIOS fonctionne ; je réessaierai la prochaine fois que tu relanceras `/aios:demarrer` (`$aios:demarrer` dans Codex). » Reviens à l'étape 2 de `demarrer`.

## Le serveur ne démarre pas

Sur une relance, si `uv --version` répondait déjà au début de la session et qu'aucun outil `capacites` du serveur `aios` n'est dans ta liste d'outils (par exemple `mcp__plugin_aios_aios__capacites` dans Claude Code), le serveur n'a pas démarré. Dis-le en une phrase à la conclusion, avec le conseil de fermer et rouvrir l'app ; s'il manque encore après, c'est un problème à signaler, pas à corriger ici.
