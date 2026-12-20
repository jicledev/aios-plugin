#!/usr/bin/env bash
# Fin de session AIOS : ce qui a été décidé pendant une session finit dans le vault,
# même si l'utilisateur ne le demande pas. Un seul script, quatre moments (hook_event_name) :
# - UserPromptSubmit : compte les messages ; sur une phrase de fin (« on s'arrête là »),
#   demande à l'IA de vérifier ce qui n'est pas rangé, dans la même réponse.
# - Stop : après AIOS_VERIF_INTERVALLE messages sans vérification (20 par défaut),
#   demande la vérification. Une fois, jamais en boucle (stop_hook_active).
# - SessionEnd : la fenêtre se ferme, l'IA ne peut plus parler. S'il reste des messages
#   non vérifiés, la session est notée pour la suivante.
# - SessionStart : propose de relire la session notée, une seule fois.
# Ne s'applique que dans un vault AIOS versionné. Toujours code 0.
ICI="${BASH_SOURCE[0]%/*}"
. "$ICI/lib.sh"

INTERVALLE="${AIOS_VERIF_INTERVALLE:-20}"
SEUIL_RELIRE=3

IFS= read -r -d '' entree
json_extraire "$entree" hook_event_name; evenement="$JSON_VAL"
json_extraire "$entree" cwd; depart="${JSON_VAL:-$PWD}"
vault="$(trouver_vault "$depart")" || exit 0
noter_vault_codex "$vault"
[ -d "$vault/.git" ] || exit 0

json_extraire "$entree" session_id
sid="${JSON_VAL//[^A-Za-z0-9_-]/}"
[ -n "$sid" ] || sid="inconnue"
dossier_etat="$vault/.git/aios-sessions"
etat="$dossier_etat/$sid"
marque="$vault/.git/aios-a-relire"

# État d'une session : <messages de l'utilisateur> <message de la dernière vérification>
n=0; v=0
[ -f "$etat" ] && read -r n v <"$etat"
[[ "$n" =~ ^[0-9]+$ ]] || n=0
[[ "$v" =~ ^[0-9]+$ ]] || v=0
ecrire_etat() { mkdir -p "$dossier_etat" && printf '%s %s\n' "$n" "$v" >"$etat"; }

CONSIGNE="regarde si cette conversation contient des décisions, des actions à faire ou des faits utiles qui ne sont pas encore dans le vault (fiches projet, journal). S'il y en a, liste-les en une ligne chacune et propose de les ranger selon la skill capture ; range seulement après accord. S'il n'y en a pas, ou si un bilan vient d'être fait, n'en parle pas et ne mentionne pas cette vérification."

phrase_de_fin() { # <message> : code 0 si l'utilisateur annonce qu'il s'arrête
  local p="${1,,}"
  p="${p//’/\'}"
  case "$p" in
    *"on s'arrête"*|*"on s'arrete"*|*"on arrête là"*|*"on arrete la"*|*"on arrête pour"*|*"on arrete pour"*) return 0 ;;
    *"c'est bon pour aujourd"*|*"c'est tout pour aujourd"*|*"fini pour aujourd"*|*"terminé pour aujourd"*|*"termine pour aujourd"*) return 0 ;;
    *"j'ai fini"*|*"on a fini"*|*"fin de session"*|*"à demain"*|*"À demain"*|*"bonne soirée"*|*"bonne soiree"*|*"bonne nuit"*) return 0 ;;
  esac
  return 1
}

case "$evenement" in
  UserPromptSubmit)
    json_extraire "$entree" prompt
    n=$((n + 1))
    if phrase_de_fin "$JSON_VAL"; then
      v="$n"
      printf '{"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":%s}}\n' \
        "$(json_chaine "Fin de session AIOS : l'utilisateur termine. Après avoir répondu à son message, $CONSIGNE")"
    fi
    ecrire_etat
    ;;
  Stop)
    [[ "$entree" =~ \"stop_hook_active\"[[:space:]]*:[[:space:]]*true ]] && exit 0
    if [ $((n - v)) -ge "$INTERVALLE" ]; then
      v="$n"
      ecrire_etat
      printf '{"decision":"block","reason":%s}\n' \
        "$(json_chaine "Vérification AIOS automatique (tous les $INTERVALLE messages) : $CONSIGNE Dans ce cas, termine sans rien écrire de plus.")"
    fi
    ;;
  SessionEnd)
    json_extraire "$entree" transcript_path; historique="$JSON_VAL"
    if [ $((n - v)) -ge "$SEUIL_RELIRE" ] && [ -n "$historique" ] && [ -f "$(chemin_unix "$historique")" ]; then
      printf 'date: %s\nmessages: %s\nhistorique: %s\n' "$(date '+%Y-%m-%d %H:%M')" "$((n - v))" "$historique" >"$marque"
    fi
    [ -f "$etat" ] && rm -f "$etat"
    ;;
  SessionStart)
    json_extraire "$entree" source
    [ "$JSON_VAL" = "compact" ] && exit 0
    [ -f "$marque" ] || exit 0
    json_extraire "$entree" transcript_path; actuel="$JSON_VAL"
    quand=""; combien=""; historique=""
    while IFS= read -r ligne; do
      case "$ligne" in
        "date: "*) quand="${ligne#date: }" ;;
        "messages: "*) combien="${ligne#messages: }" ;;
        "historique: "*) historique="${ligne#historique: }" ;;
      esac
    done <"$marque"
    mv -f "$marque" "$vault/.git/aios-relu"
    # Une session reprise n'est pas « la précédente » : rien à proposer.
    [ -n "$historique" ] && [ "$historique" != "$actuel" ] && [ -f "$(chemin_unix "$historique")" ] || exit 0
    printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":%s}}\n' \
      "$(json_chaine "Session précédente AIOS : la session du $quand s'est fermée sans vérification de fin ($combien messages non vérifiés). Son historique est dans le fichier $historique. Dans ta première réponse, après avoir répondu à la demande, propose en une ligne de la relire pour ranger ce qui manque. Si l'utilisateur accepte, lis seulement les messages texte de l'utilisateur et tes réponses (pas les résultats d'outils), puis $CONSIGNE S'il refuse ou ignore la proposition, n'en reparle pas.")"
    ;;
esac
exit 0
