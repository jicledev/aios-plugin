"""Bibliothèque des extensions AIOS : nos propres connecteurs, écrits en Python.

Une extension est un dossier qui contient `extension.toml` et `extension.py` :

    from aios_connecteurs import Extension
    ext = Extension("drive-local")

    @ext.capacite("docs.lire")
    def lire(chemin: str) -> str:
        "Rend le texte d'un document."

La sensibilité d'une capacité vient du catalogue (connecteurs/capacites.toml), jamais de
l'extension. Le serveur MCP `aios` (connecteurs/serveur.py) publie ces capacités à tous les
moteurs. Conception : docs/superpowers/specs/2026-12-18-couche-connecteurs-design.md (atelier).
"""
from .noyau import (
    Appel,
    Capacite,
    Contexte,
    Extension,
    Refus,
    Registre,
    catalogue_vault,
    charger_catalogue,
    dependances,
    lire_manifeste,
    trouver_vault,
    vault_courant,
    repere_vault,
    charger_registre,
    dossiers_extensions,
)
from .moteurs import MOTEURS, Moteur, moteur_courant

__all__ = [
    "Appel", "Capacite", "Contexte", "Extension", "Refus", "Registre", "catalogue_vault", "dependances", "lire_manifeste", "trouver_vault", "vault_courant", "repere_vault",
    "charger_catalogue", "charger_registre", "dossiers_extensions",
    "MOTEURS", "Moteur", "moteur_courant",
]
