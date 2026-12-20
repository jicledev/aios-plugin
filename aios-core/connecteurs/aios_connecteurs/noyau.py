"""Catalogue, extensions, registre et verrou des capacités."""
import importlib.util
import inspect
import os
import re
import sys
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from .moteurs import Moteur, moteur_courant

ICI = Path(__file__).resolve().parent
CONNECTEURS = ICI.parent                      # aios-core/connecteurs
PLUGIN = CONNECTEURS.parent                   # aios-core
SENSIBILITES = ("lecture", "creation", "modification", "sensible")
GARDEES = ("modification", "sensible")
SERVICE_TROUSSEAU = "aios"
# Nom d'une dépendance : nom PyPI, extras et contraintes de version ; ni URL, ni chemin.
DEPENDANCE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*(\[[A-Za-z0-9,._-]+\])?(\s*(==|>=|<=|~=|!=|<|>)\s*[A-Za-z0-9.*+!_-]+)*(\s*,\s*(==|>=|<=|~=|!=|<|>)\s*[A-Za-z0-9.*+!_-]+)*$")
NOM_SECRET = re.compile(r"^[A-Z][A-Z0-9_]*$")
NOM_CAPACITE = re.compile(r"^[a-z][a-z0-9-]*\.[a-z][a-z0-9-]*$")


def catalogue_vault(vault: "Path | None") -> Path | None:
    """Capacités ajoutées par l'utilisateur, à côté de ses extensions."""
    if vault is None:
        return None
    f = Path(vault) / "30-ressources" / "extensions" / "capacites.toml"
    return f if f.is_file() else None


class Refus(Exception):
    """Appel refusé : capacité inconnue, gardée dans ce moteur, extension invalide…"""


@dataclass(frozen=True)
class Capacite:
    nom: str
    sensibilite: str
    description: str

    @property
    def outil(self) -> str:
        """Nom de l'outil MCP : « docs.lire » -> « docs_lire »."""
        return self.nom.replace(".", "_")


def charger_catalogue(chemin: Path = CONNECTEURS / "capacites.toml", vault_chemin: Path | None = None,
                      avertissements: list[str] | None = None) -> dict[str, Capacite]:
    """Le catalogue du moteur, complété par celui du vault (qui ajoute, sans jamais redéfinir)."""
    catalogue = _lire_catalogue(Path(chemin), "capacites.toml")
    if vault_chemin is not None:
        try:
            du_vault = _lire_catalogue(Path(vault_chemin), "capacites.toml du vault")
        except (Refus, tomllib.TOMLDecodeError) as e:
            if avertissements is not None:
                avertissements.append(str(e))
            du_vault = {}
        for nom, cap in du_vault.items():
            if nom in catalogue:
                if avertissements is not None:
                    avertissements.append(f"capacites.toml du vault : {nom} existe déjà dans le moteur, ignorée")
                continue
            catalogue[nom] = cap
    return catalogue


def _lire_catalogue(chemin: Path, quoi: str) -> dict[str, Capacite]:
    with chemin.open("rb") as f:
        brut = tomllib.load(f)
    catalogue = {}
    for domaine, actions in brut.items():
        if not isinstance(actions, dict):
            raise Refus(f"{quoi} : « {domaine} » n'est pas un domaine")
        for action, decl in actions.items():
            nom = f"{domaine}.{action}"
            if not NOM_CAPACITE.match(nom):
                raise Refus(f"{quoi} : nom de capacité invalide « {nom} » (domaine.action, en minuscules)")
            if not isinstance(decl, dict) or decl.get("sensibilite") not in SENSIBILITES:
                raise Refus(f"{quoi} : sensibilité invalide pour {nom}")
            catalogue[nom] = Capacite(nom, decl["sensibilite"], decl.get("description", ""))
    return catalogue


@dataclass
class Contexte:
    """Ce qu'une capacité sait de son environnement d'appel."""
    moteur: Moteur
    vault: Path | None
    # Secrets que l'extension appelée a déclarés dans extension.toml ; elle ne peut lire que ceux-là.
    secrets_declares: frozenset[str] = frozenset()
    env: Mapping[str, str] = field(default_factory=lambda: os.environ)

    def secret(self, nom: str) -> str:
        """Valeur d'un secret : variable d'environnement, sinon trousseau du système (service « aios »).

        Jamais dans le vault. Pour l'enregistrer : uv run --script serveur.py secret <NOM>.
        """
        if nom not in self.secrets_declares:
            raise Refus(f"secret « {nom} » non déclaré dans extension.toml (champ secrets)")
        if self.env.get(nom):
            return self.env[nom]
        valeur = lire_trousseau(nom)
        if valeur:
            return valeur
        raise Refus(
            f"Le secret {nom} manque. Enregistre-le toi-même (je ne dois pas le voir) en lançant : "
            f"uv run --script \"<moteur AIOS>/connecteurs/serveur.py\" secret {nom}"
        )


def lire_trousseau(nom: str) -> str | None:
    try:
        import keyring
        return keyring.get_password(SERVICE_TROUSSEAU, nom)
    except Exception:  # keyring absent, ou aucun trousseau (serveur sans session graphique)
        return None


@dataclass
class Appel:
    """Une capacité fournie par une extension."""
    capacite: Capacite
    extension: str
    fonction: Callable[..., Any]
    description: str
    secrets: frozenset[str] = frozenset()


@dataclass
class Extension:
    nom: str
    fonctions: dict[str, Callable[..., Any]] = field(default_factory=dict)
    secrets: frozenset[str] = frozenset()      # rempli au chargement, depuis extension.toml

    def capacite(self, nom: str):
        """Décorateur : la fonction fournit la capacité `nom` du catalogue.

        La fonction peut prendre un paramètre `contexte` (Contexte) : il est injecté, et
        n'apparaît pas dans les arguments de l'outil.
        """
        def poser(fonction):
            if nom in self.fonctions:
                raise Refus(f"extension {self.nom} : {nom} fournie deux fois")
            self.fonctions[nom] = fonction
            return fonction
        return poser


def trouver_vault(depart: Path) -> Path | None:
    d = Path(depart).resolve()
    for p in (d, *d.parents):
        if (p / ".aios-vault").is_file():
            return p
    return None


def repere_vault(env: Mapping[str, str]) -> Path | None:
    """Fichier où les hooks notent le dernier vault ouvert dans un moteur qui ne lance pas le
    serveur dans le vault (Codex : le serveur tourne dans le dossier du plugin). Les hooks
    l'écrivent avec $HOME du Bash de Git, qui vaut USERPROFILE sous Windows."""
    racine = env.get("USERPROFILE") or env.get("HOME")
    return Path(racine) / ".aios" / "dernier-vault" if racine else None


def vault_courant(env: Mapping[str, str], cwd: Path | None = None) -> Path | None:
    """Le vault de la session : AIOS_VAULT, sinon celui qui contient le dossier courant, sinon,
    hors de Claude, le dernier vault noté par les hooks (repere_vault)."""
    if env.get("AIOS_VAULT"):
        return Path(env["AIOS_VAULT"])
    vault = trouver_vault(cwd or Path.cwd())
    repere = repere_vault(env)
    if vault is None and repere is not None and moteur_courant(env).nom != "claude":
        try:
            note = repere.read_text(encoding="utf-8").strip()
        except OSError:
            note = ""
        if note:
            vault = trouver_vault(Path(note)) if Path(note).is_dir() else None
    return vault


def dossiers_extensions(vault: Path | None, plugin: Path = PLUGIN) -> list[Path]:
    """Où chercher les extensions, dans l'ordre : celles du moteur, puis celles du vault."""
    dossiers = [plugin / "extensions"]
    if vault:
        dossiers.append(vault / "30-ressources" / "extensions")
    return [d for d in dossiers if d.is_dir()]


def lire_manifeste(dossier: Path) -> dict:
    """extension.toml validé : nom, dépendances (noms PyPI), secrets (noms seulement)."""
    try:
        with (dossier / "extension.toml").open("rb") as f:
            manifeste = tomllib.load(f)
    except tomllib.TOMLDecodeError as e:
        raise Refus(f"{dossier.name} : extension.toml invalide ({e})") from e
    nom = manifeste.get("nom")
    if not nom or nom != dossier.name:
        raise Refus(f"{dossier.name} : le champ « nom » d'extension.toml doit valoir « {dossier.name} »")
    deps = manifeste.get("dependances", [])
    if not isinstance(deps, list) or not all(isinstance(d, str) and DEPENDANCE.match(d) for d in deps):
        raise Refus(f"{nom} : « dependances » doit être une liste de noms de paquets (ni URL ni chemin)")
    secrets = manifeste.get("secrets", [])
    if not isinstance(secrets, list) or not all(isinstance(x, str) and NOM_SECRET.match(x) for x in secrets):
        raise Refus(f"{nom} : « secrets » doit lister des noms en MAJUSCULES (jamais des valeurs)")
    for f in dossier.iterdir():
        if f.name == ".env" or f.suffix in (".key", ".pem"):
            raise Refus(f"{nom} : {f.name} ressemble à un secret rangé dans le vault ; mets-le dans le trousseau")
    return manifeste


def dependances(vault: Path | None, plugin: Path = PLUGIN) -> list[str]:
    """Toutes les dépendances déclarées par les extensions trouvées (manifestes valides seulement)."""
    deps: list[str] = []
    for base in dossiers_extensions(vault, plugin):
        for dossier in sorted(p for p in base.iterdir() if (p / "extension.toml").is_file()):
            try:
                deps += [d for d in lire_manifeste(dossier).get("dependances", []) if d not in deps]
            except Refus:
                pass
    return deps


def _importer(dossier: Path) -> Extension:
    manifeste = lire_manifeste(dossier)
    nom = manifeste["nom"]
    module = f"aios_extension_{nom.replace('-', '_')}"
    spec = importlib.util.spec_from_file_location(module, dossier / "extension.py")
    if spec is None or spec.loader is None:
        raise Refus(f"{nom} : extension.py introuvable")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module] = mod
    try:
        spec.loader.exec_module(mod)
    except ImportError as e:
        raise Refus(f"{nom} : dépendance manquante ({e.name}) — déclare-la dans extension.toml") from e
    ext = getattr(mod, "ext", None)
    if not isinstance(ext, Extension) or ext.nom != nom:
        raise Refus(f"{nom} : extension.py doit définir ext = Extension(\"{nom}\")")
    ext.secrets = frozenset(manifeste.get("secrets", []))
    return ext


class Registre:
    """Les capacités fournies par les extensions chargées, et le verrou qui les garde."""

    def __init__(self, catalogue: dict[str, Capacite], contexte: Contexte):
        self.catalogue = catalogue
        self.contexte = contexte
        self.appels: dict[str, Appel] = {}
        self.avertissements: list[str] = []

    def ajouter(self, ext: Extension) -> None:
        for nom, fonction in ext.fonctions.items():
            cap = self.catalogue.get(nom)
            if cap is None:
                raise Refus(f"{ext.nom} : capacité « {nom} » absente du catalogue")
            if nom in self.appels:
                # La première trouvée gagne : celles du moteur passent avant celles du vault.
                self.avertissements.append(f"{ext.nom} : {nom} déjà fournie par {self.appels[nom].extension}, ignorée")
                continue
            doc = inspect.getdoc(fonction) or cap.description
            self.appels[nom] = Appel(cap, ext.nom, fonction, doc, ext.secrets)

    def verifier(self, nom: str) -> Appel:
        appel = self.appels.get(nom)
        if appel is None:
            raise Refus(f"capacité « {nom} » non fournie par les extensions AIOS")
        cap = appel.capacite
        # Double verrou : en plus du garde-fou, une action gardée n'est jamais faite dans un
        # moteur qui ne sait pas demander l'accord.
        if cap.sensibilite in GARDEES and not self.contexte.moteur.sait_demander:
            raise Refus(
                f"AIOS : {cap.nom} ({cap.sensibilite}) bloquée dans {self.contexte.moteur.nom} — "
                "fais-la toi-même ou depuis Claude."
            )
        return appel

    def appeler(self, nom: str, arguments: Mapping[str, Any]) -> Any:
        appel = self.verifier(nom)
        args = dict(arguments)
        if "contexte" in inspect.signature(appel.fonction).parameters:
            c = self.contexte
            args["contexte"] = Contexte(c.moteur, c.vault, appel.secrets, c.env)
        return appel.fonction(**args)


def charger_registre(
    env: Mapping[str, str] | None = None,
    cwd: Path | None = None,
    plugin: Path = PLUGIN,
) -> Registre:
    env = os.environ if env is None else env
    vault = vault_courant(env, cwd)
    avertissements: list[str] = []
    catalogue = charger_catalogue(plugin / "connecteurs" / "capacites.toml", catalogue_vault(vault), avertissements)
    registre = Registre(catalogue, Contexte(moteur_courant(env), vault, frozenset(), env))
    registre.avertissements += avertissements
    for base in dossiers_extensions(vault, plugin):
        for dossier in sorted(p for p in base.iterdir() if (p / "extension.toml").is_file()):
            try:
                registre.ajouter(_importer(dossier))
            except Refus as e:
                # Une extension cassée ne doit pas empêcher les autres de servir.
                registre.avertissements.append(str(e))
    return registre
