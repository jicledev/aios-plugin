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
    # Codex pose PLUGIN_ROOT et CODEX_SHELL ; Claude Code ne pose ni l'un ni l'autre
    # (docs/essai-codex.md). AIOS_MOTEUR force le choix (hooks Windows, tests).
    return env.get("AIOS_MOTEUR") == "codex" or bool(env.get("CODEX_SHELL")) or bool(env.get("PLUGIN_ROOT"))


CODEX = Moteur("codex", sait_demander=False, detecter=_codex)
CLAUDE = Moteur("claude", sait_demander=True, detecter=lambda env: env.get("AIOS_MOTEUR", "claude") == "claude")
# Ordre de détection : le plus spécifique d'abord. Claude est le moteur par défaut.
MOTEURS: tuple[Moteur, ...] = (CODEX, CLAUDE)


def moteur_courant(env: Mapping[str, str]) -> Moteur:
    for m in MOTEURS:
        if m.detecter(env):
            return m
    inconnu = env.get("AIOS_MOTEUR", "?")
    # Un moteur inconnu ne sait pas demander : on le traite avec la prudence de Codex.
    return Moteur(inconnu, sait_demander=False, detecter=lambda env: False)
