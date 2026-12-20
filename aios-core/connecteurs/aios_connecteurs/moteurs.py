"""Adaptateurs de moteurs : le seul endroit qui sait comment chaque moteur se comporte."""
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Moteur:
    nom: str
    # Le moteur sait-il demander l'accord de l'utilisateur avant une action gardée ?
    # Claude oui (fenêtre d'accord, hook « ask ») ; Codex non (un « ask » est ignoré).
    sait_demander: bool
    detecter: Callable[[Mapping[str, str]], bool]


def _codex(env: Mapping[str, str]) -> bool:
    # Codex pose PLUGIN_ROOT et CODEX_SHELL dans les hooks et les commandes (docs/essai-codex.md),
    # PLUGIN_ROOT aussi pour un serveur MCP déclaré au format portable. Pour un serveur MCP au
    # format Claude ou .codex-plugin, Codex vide l'environnement : le manifeste pose AIOS_MOTEUR.
    return bool(env.get("CODEX_SHELL")) or bool(env.get("PLUGIN_ROOT"))


def _claude(env: Mapping[str, str]) -> bool:
    # Seulement sur un signe positif : .mcp.json du plugin (AIOS_MOTEUR=claude), commandes lancées
    # par Claude Code (CLAUDECODE=1) ou variable du plugin. Sinon, prudence (moteur inconnu).
    return env.get("CLAUDECODE") == "1" or bool(env.get("CLAUDE_PLUGIN_ROOT"))


CODEX = Moteur("codex", sait_demander=False, detecter=_codex)
CLAUDE = Moteur("claude", sait_demander=True, detecter=_claude)
# Ordre de détection : le plus spécifique d'abord (les hooks de Codex posent aussi CLAUDE_PLUGIN_ROOT).
MOTEURS: tuple[Moteur, ...] = (CODEX, CLAUDE)


def moteur_courant(env: Mapping[str, str]) -> Moteur:
    """AIOS_MOTEUR, s'il est posé, décide ; sinon les signes de chaque moteur ; sinon prudence."""
    choisi = env.get("AIOS_MOTEUR")
    if choisi:
        for m in MOTEURS:
            if m.nom == choisi:
                return m
        return Moteur(choisi, sait_demander=False, detecter=lambda env: False)
    for m in MOTEURS:
        if m.detecter(env):
            return m
    # Un moteur inconnu ne sait pas demander : on le traite avec la prudence de Codex.
    return Moteur("inconnu", sait_demander=False, detecter=lambda env: False)
