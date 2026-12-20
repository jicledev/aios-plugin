"""Extension drive-local : les documents de la boîte a-lire du Google Drive, en capacités."""
import importlib.util
import sys
from pathlib import Path

from aios_connecteurs import Contexte, Extension, Refus

ext = Extension("drive-local")

_OUTIL = Path(__file__).resolve().parents[2] / "outils" / "documents.py"
_spec = importlib.util.spec_from_file_location("aios_documents", _OUTIL)
documents = importlib.util.module_from_spec(_spec)
sys.modules["aios_documents"] = documents
_spec.loader.exec_module(documents)


def _vault(contexte: Contexte) -> Path:
    if contexte.vault is None:
        raise Refus("Pas de vault AIOS ici : ouvre la session dans ton vault.")
    return contexte.vault


def _fichier(chemin: str, contexte: Contexte) -> Path:
    """Un chemin absolu, ou relatif à la boîte a-lire."""
    p = Path(chemin)
    if p.is_absolute():
        return p
    try:
        return documents.dossier_aios(_vault(contexte)) / "a-lire" / p
    except documents.Arret as e:
        raise Refus(str(e)) from e


@ext.capacite("docs.lister")
def lister(contexte: Contexte) -> list[str]:
    """Liste les documents en attente dans la boîte a-lire du Drive, du plus ancien au plus récent.

    Les chemins rendus sont relatifs à la boîte a-lire et se passent tels quels à docs_lire.
    """
    try:
        return documents.fichiers_a_lire(_vault(contexte))
    except documents.Arret as e:
        raise Refus(str(e)) from e


@ext.capacite("docs.lire")
def lire(chemin: str, contexte: Contexte, pages: str | None = None) -> str:
    """Rend le texte d'un PDF ou d'un Word. `chemin` : absolu, ou relatif à la boîte a-lire.

    `pages` : plage A-B pour un PDF (par exemple « 1-10 ») ; par défaut tout le document.
    Une image ou un PDF sans texte demande une lecture visuelle.
    """
    try:
        return documents.extraire(_fichier(chemin, contexte), pages)
    except documents.Arret as e:
        raise Refus(str(e)) from e


@ext.capacite("docs.infos")
def infos(chemin: str, contexte: Contexte) -> dict[str, str]:
    """Format, nombre de pages et présence de texte d'un document (absolu, ou relatif à a-lire)."""
    try:
        lignes = documents.infos(_fichier(chemin, contexte))
    except documents.Arret as e:
        raise Refus(str(e)) from e
    return dict(l.split(": ", 1) for l in lignes)
