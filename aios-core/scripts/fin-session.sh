#!/usr/bin/env bash
# Fin de session AIOS : ce qui a été décidé pendant une session finit dans le vault,
# même si l'utilisateur ne le demande pas. Un seul script, quatre moments (hook_event_name) :
# - UserPromptSubmit : compte les messages ; sur une phrase de fin (« on s'arrête là »),
#   demande à l'IA de vérifier ce qui n'est pas rangé, dans la même réponse.
# - Stop : après AIOS_VERIF_INTERVALLE messages sans vérification (20 par défaut),
#   demande la vérification. Une fois, jamais en boucle (stop_hook_active).
# - SessionEnd : la fenêtre se ferme, l'IA ne peut plus parler. S'il reste des messages
#   non vérifiés, la session est notée pour la suivante.
# - SessionStart : propose de relire la session notée, une seule fois ; et, si l'AGENTS.md
#   est recopié dans les instructions d'un projet claude.ai (`projet-claude: oui` dans
#   .aios-vault), signale qu'il a changé depuis la dernière copie, une fois par version.
# - SessionStart et UserPromptSubmit : si le moteur a changé de version depuis la dernière
#   vérification du vault (ligne `verifie:` de .aios-vault), demande de lancer la skill
#   verifier, une seule fois par version (UserPromptSubmit couvre /reload-plugins).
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

sortir_session_start() { # <contexte> : rien si vide
  [ -n "$1" ] || return 0
  printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":%s}}\n' "$(json_chaine "$1")"
}

ligne_vault() { # <clé> : valeur de la ligne « clé: valeur » de .aios-vault
  local l
  while IFS= read -r l || [ -n "$l" ]; do
    l="${l%$'\r'}"
    case "$l" in "$1:"*) l="${l#"$1:"}"; printf '%s' "${l#"${l%%[! ]*}"}"; return 0 ;; esac
  done <"$vault/.aios-vault"
  return 1
}

instructions_projet_claude() { # consigne si l'AGENTS.md a changé depuis sa copie dans le projet claude.ai
  [ -f "$vault/.aios-vault" ] && [ -f "$vault/AGENTS.md" ] || return 0
  [ "$(ligne_vault projet-claude)" = "oui" ] || return 0
  local empreinte copie signale fichier="$vault/.git/aios-projet-claude-signale"
  empreinte="$(git -C "$vault" hash-object AGENTS.md 2>/dev/null)" || return 0
  [ -n "$empreinte" ] || return 0
  copie="$(ligne_vault projet-claude-copie)"
  [ "$empreinte" = "$copie" ] && return 0
  signale=""; [ -f "$fichier" ] && read -r signale <"$fichier"
  [ "$empreinte" = "$signale" ] && return 0
  printf '%s\n' "$empreinte" >"$fichier"
  printf '%s' "Instructions du projet Claude AIOS : l'AGENTS.md du vault a changé depuis sa dernière copie dans les instructions du projet claude.ai de l'utilisateur, qui ne lit pas le vault. Dans ta première réponse, après avoir répondu à la demande, propose en une ligne de préparer le nouveau texte à recoller. Si l'utilisateur accepte, suis la section « Copier » du fichier options/projet-claude.md de la skill demarrer. S'il refuse ou ignore la proposition, n'en reparle pas."
}

version_moteur() { # version du plugin qui tourne, lue dans son manifeste
  local f="$ICI/../.claude-plugin/plugin.json" l
  [ -f "$f" ] || return 1
  l="$(grep -m1 '"version"' "$f")" || return 1
  l="${l#*\"version\"*:*\"}"; l="${l%%\"*}"
  [ -n "$l" ] && printf '%s' "$l"
}

verification_a_faire() { # consigne si le vault n'a pas été vérifié pour la version du moteur
  [ -f "$vault/.aios-vault" ] || return 0
  local version signale fichier="$vault/.git/aios-verification-signalee"
  version="$(version_moteur)" || return 0
  [ "$(ligne_vault verifie)" = "$version" ] && return 0
  # Vault posé par cette version : demarrer fait la vérification lui-même.
  [ "$(ligne_vault installe)" = "$version" ] && return 0
  signale=""; [ -f "$fichier" ] && read -r signale <"$fichier"
  [ "$signale" = "$version" ] && return 0
  printf '%s\n' "$version" >"$fichier"
  printf '%s' "Mise à jour AIOS : le moteur est en version $version et ce vault n'a pas encore été vérifié pour elle. Après avoir répondu à la demande de l'utilisateur, annonce en une ligne que tu vérifies que sa configuration est à jour avec cette version, puis suis la skill verifier (/aios:verifier dans Claude Code, \$aios:verifier dans Codex). Si l'utilisateur est déjà en train de lancer demarrer ou verifier, ou s'il refuse, n'en parle pas."
}

case "$evenement" in
  UserPromptSubmit)
    json_extraire "$entree" prompt
    n=$((n + 1))
    contexte="$(verification_a_faire)"
    if phrase_de_fin "$JSON_VAL"; then
      v="$n"
      contexte="${contexte:+$contexte }Fin de session AIOS : l'utilisateur termine. Après avoir répondu à son message, $CONSIGNE"
    fi
    if [ -n "$contexte" ]; then
      printf '{"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":%s}}\n' "$(json_chaine "$contexte")"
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
    contexte="$(instructions_projet_claude)"
    verif="$(verification_a_faire)"
    contexte="${contexte:+$contexte${verif:+ }}$verif"
    if [ ! -f "$marque" ]; then
      sortir_session_start "$contexte"
      exit 0
    fi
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
    if [ -n "$historique" ] && [ "$historique" != "$actuel" ] && [ -f "$(chemin_unix "$historique")" ]; then
      relire="Session précédente AIOS : la session du $quand s'est fermée sans vérification de fin ($combien messages non vérifiés). Son historique est dans le fichier $historique. Dans ta première réponse, après avoir répondu à la demande, propose en une ligne de la relire pour ranger ce qui manque. Si l'utilisateur accepte, lis seulement les messages texte de l'utilisateur et tes réponses (pas les résultats d'outils), puis $CONSIGNE S'il refuse ou ignore la proposition, n'en reparle pas."
      contexte="${contexte:+$contexte }$relire"
    fi
    sortir_session_start "$contexte"
    ;;
esac
exit 0
