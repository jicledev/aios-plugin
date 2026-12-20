# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp>=2.3,<3", "pypdf", "python-docx", "keyring"]
# ///
"""Serveur MCP « aios » : publie les capacités des extensions AIOS à tous les moteurs.

Sans argument : serveur MCP sur stdio (lancé par Claude ou Codex via le .mcp.json du plugin).
  uv run --script serveur.py capacites               liste les capacités fournies (JSON)
  uv run --script serveur.py appeler <capacité> [clé=valeur…]
                                                     appelle une capacité hors modèle (scripts, tests)
  uv run --script serveur.py secrets                 secrets déclarés par les extensions, et s'ils sont là
  uv run --script serveur.py secret <NOM> [--retirer]
                                                     enregistre (saisie cachée) ou retire un secret du
                                                     trousseau du système ; à lancer par l'utilisateur
Codes de sortie : 0 succès ; 2 appel refusé ; 3 arguments invalides ; 4 trousseau indisponible.
Les dépendances ci-dessus couvrent les extensions livrées avec le moteur. Si une extension du vault
en déclare d'autres (extension.toml, « dependances »), le serveur se relance une fois par uv avec elles.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from aios_connecteurs import Refus, charger_registre, dependances, trouver_vault  # noqa: E402

DEJA_LA = {"mcp", "pypdf", "python-docx", "keyring"}   # dépendances de l'en-tête ci-dessus
RELANCE = "AIOS_DEPENDANCES_CHARGEES"


def nom_paquet(dep: str) -> str:
    return re.split(r"[\[<>=!~ ,]", dep, maxsplit=1)[0].lower().replace("_", "-")


def relancer_avec_dependances(argv: list[str], env=os.environ) -> int | None:
    """Relance ce script par uv avec les dépendances des extensions qu'il n'a pas déjà.

    Rend le code de sortie de la relance, ou None s'il n'y a rien à ajouter (ou déjà relancé).
    Un sous-processus plutôt qu'un exec : sous Windows, exec ne garde pas le même processus.
    """
    if env.get(RELANCE) == "1":
        return None
    vault = Path(env["AIOS_VAULT"]) if env.get("AIOS_VAULT") else trouver_vault(Path.cwd())
    manquantes = [d for d in dependances(vault) if nom_paquet(d) not in DEJA_LA]
    if not manquantes:
        return None
    cmd = [env.get("UV") or "uv", "run", "--quiet"]
    for d in manquantes:
        cmd += ["--with", d]
    cmd += ["--script", str(Path(__file__).resolve()), *argv]
    return subprocess.call(cmd, env={**env, RELANCE: "1"})


def decrire(registre) -> dict:
    return {
        "moteur": registre.contexte.moteur.nom,
        "vault": str(registre.contexte.vault) if registre.contexte.vault else None,
        "capacites": {
            nom: {"outil": a.capacite.outil, "sensibilite": a.capacite.sensibilite, "extension": a.extension}
            for nom, a in sorted(registre.appels.items())
        },
        "secrets": etat_secrets(registre),
        "avertissements": registre.avertissements,
    }


def construire_serveur(registre):
    """Un outil MCP par capacité, annoté selon sa sensibilité (lecture seule, destructif)."""
    import functools
    import inspect

    from mcp.server.mcpserver import MCPServer
    from mcp.server.mcpserver.exceptions import ToolError
    from mcp.types import ToolAnnotations

    serveur = MCPServer(
        "aios",
        instructions="Capacités des extensions AIOS (documents du Drive…). "
        "L'outil `capacites` dit ce qui est disponible dans cette session.",
    )

    def outil(nom, appel):
        sig = inspect.signature(appel.fonction)
        publique = sig.replace(parameters=[p for p in sig.parameters.values() if p.name != "contexte"])

        @functools.wraps(appel.fonction)
        def executer(**arguments):
            try:
                return registre.appeler(nom, arguments)
            except Refus as e:
                raise ToolError(str(e)) from e

        executer.__signature__ = publique
        del executer.__wrapped__
        sens = appel.capacite.sensibilite
        serveur.add_tool(
            executer,
            name=appel.capacite.outil,
            description=appel.description,
            annotations=ToolAnnotations(
                readOnlyHint=sens == "lecture",
                destructiveHint=sens in ("modification", "sensible"),
                openWorldHint=sens == "sensible",
            ),
        )

    for nom, appel in sorted(registre.appels.items()):
        outil(nom, appel)

    def capacites() -> dict:
        """Ce que les extensions AIOS fournissent dans cette session, et leurs éventuels problèmes."""
        return decrire(registre)

    serveur.add_tool(capacites, name="capacites", annotations=ToolAnnotations(readOnlyHint=True))
    return serveur


def lire_arguments(paires: list[str]) -> dict:
    args = {}
    for p in paires:
        cle, egal, valeur = p.partition("=")
        if not egal or not cle:
            raise ValueError(f"argument « {p} » : attendu clé=valeur")
        args[cle] = valeur
    return args


def commande_secret(reste: list[str]) -> int:
    import getpass

    nom, retirer = (reste[0] if reste else ""), "--retirer" in reste[1:]
    if not re.match(r"^[A-Z][A-Z0-9_]*$", nom):
        print("AIOS : donne le nom du secret, en MAJUSCULES (par exemple TODOIST_TOKEN)", file=sys.stderr)
        return 3
    try:
        import keyring
        if retirer:
            keyring.delete_password("aios", nom)
            print(f"Secret {nom} retiré du trousseau.")
            return 0
        valeur = getpass.getpass(f"Valeur de {nom} (rien ne s'affiche) : ")
        if not valeur:
            print("AIOS : valeur vide, rien n'est enregistré.", file=sys.stderr)
            return 3
        keyring.set_password("aios", nom, valeur)
    except Exception as e:  # pas de trousseau (Linux sans session graphique…)
        print(f"AIOS : trousseau indisponible ({type(e).__name__}). Pose plutôt la variable "
              f"d'environnement {nom} avant de lancer l'app.", file=sys.stderr)
        return 4
    print(f"Secret {nom} enregistré dans le trousseau du système (service « aios »).")
    return 0


def etat_secrets(registre) -> dict:
    from aios_connecteurs.noyau import lire_trousseau

    etat = {}
    for appel in registre.appels.values():
        for nom in sorted(appel.secrets):
            present = bool(registre.contexte.env.get(nom)) or bool(lire_trousseau(nom))
            etat.setdefault(appel.extension, {})[nom] = "présent" if present else "manquant"
    return etat


def main(argv: list[str]) -> int:
    for flux in (sys.stdout, sys.stderr):
        flux.reconfigure(encoding="utf-8")
    if argv[:1] == ["secret"]:
        return commande_secret(argv[1:])
    code = relancer_avec_dependances(argv)
    if code is not None:
        return code
    registre = charger_registre()
    if not argv:
        construire_serveur(registre).run("stdio")
        return 0
    commande, *reste = argv
    if commande == "capacites":
        print(json.dumps(decrire(registre), ensure_ascii=False, indent=2))
        return 0
    if commande == "secrets":
        print(json.dumps(etat_secrets(registre), ensure_ascii=False, indent=2))
        return 0
    if commande == "appeler" and reste:
        try:
            resultat = registre.appeler(reste[0], lire_arguments(reste[1:]))
        except ValueError as e:
            print(f"AIOS : {e}", file=sys.stderr)
            return 3
        except (Refus, TypeError) as e:
            print(f"AIOS : {e}", file=sys.stderr)
            return 2 if isinstance(e, Refus) else 3
        print(resultat if isinstance(resultat, str) else json.dumps(resultat, ensure_ascii=False, indent=2))
        return 0
    print(__doc__, file=sys.stderr)
    return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
