#!/usr/bin/env bash
# Tâches en arrière-plan AIOS : à chaque message de l'utilisateur (UserPromptSubmit), signale
# les tâches qui ont changé d'état depuis la dernière fois (terminée, en attente, en échec)
# et transmet les messages laissés pour une tâche qui vient de finir son tour.
# Rien à faire (pas de vault, aucune tâche active) : sort tout de suite, sans lancer uv.
# Toujours code 0.
ICI="${BASH_SOURCE[0]%/*}"
. "$ICI/lib.sh"

IFS= read -r -d '' entree
json_extraire "$entree" hook_event_name
[ "$JSON_VAL" = "UserPromptSubmit" ] || exit 0
json_extraire "$entree" cwd; depart="${JSON_VAL:-$PWD}"
vault="$(trouver_vault "$depart")" || exit 0

liste="$vault/.git/aios-taches/taches.json"
[ -f "$liste" ] || liste="$vault/prive-local/aios-taches/taches.json"
[ -f "$liste" ] || exit 0
# Une tâche encore active, ou un message en attente (liste non vide : « [ » en fin de ligne).
grep -qE '"vu": "(en_cours|attend)"|"en_attente": \[$' "$liste" || exit 0
command -v uv >/dev/null 2>&1 || exit 0

nouvelles="$(uv run --quiet --script "$ICI/../outils/taches.py" --vault "$vault" nouvelles 2>/dev/null)"
[ -n "$nouvelles" ] || exit 0
printf '{"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":%s}}\n' \
  "$(json_chaine "Tâches en arrière-plan AIOS, du nouveau depuis le dernier message :
$nouvelles
Commence ta réponse par une ou deux lignes qui le disent à l'utilisateur en mots simples (pour une tâche terminée, propose de voir son résultat avec la skill taches), puis réponds à son message.")"
exit 0
