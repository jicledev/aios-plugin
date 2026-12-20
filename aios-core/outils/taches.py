# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Outil taches de l'AIOS : des tâches qui tournent en arrière-plan, chacune dans sa propre session.

Depuis la conversation du vault, on lance une tâche (une session Claude Code ou Codex en arrière-plan),
on la suit, on lui écrit et on l'arrête. La liste des tâches est propre à l'ordinateur : elle vit dans
.git/aios-taches/ du vault (ou prive-local/aios-taches/ sans Git) et n'est jamais sauvegardée.

Lancer avec : uv run --script taches.py <commande> ...
  lancer  --nom N --dossier D [--projet P] [--feature F] [--branche B] [--ajouter-dossier X]...
          [--moteur claude|codex] [--mode acceptEdits] CONSIGNE
  lister  [--toutes] [--projet P] [--feature F]
  suivre  ID [--lignes N]
  ecrire  ID MESSAGE
  arreter ID
  retirer ID
  nouvelles          ce qui a changé depuis la dernière fois (pour le hook) ; livre les messages en attente
Toutes les commandes acceptent --vault (sinon : remonte depuis le dossier courant jusqu'à .aios-vault).
Sortie : JSON sur stdout (texte simple pour « suivre » et « nouvelles »).
Codes de sortie : 0 succès ; 2 vault introuvable ; 3 arguments invalides ; 4 moteur introuvable ;
5 tâche introuvable ; 6 action impossible dans l'état actuel de la tâche ; 7 le moteur a échoué.
"""
import argparse
import datetime
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import uuid
from pathlib import Path

SANS_VAULT, ARGS, SANS_MOTEUR, INCONNUE, IMPOSSIBLE, ECHEC_MOTEUR = 2, 3, 4, 5, 6, 7

# États communs aux moteurs.
EN_COURS, ATTEND, TERMINEE, ECHEC, ARRETEE, INCONNU = (
    "en_cours", "attend", "terminee", "echec", "arretee", "inconnu")
FINIS = {TERMINEE, ECHEC, ARRETEE}
LIBELLES = {
    EN_COURS: "en cours", ATTEND: "t'attend", TERMINEE: "terminée",
    ECHEC: "en échec", ARRETEE: "arrêtée", INCONNU: "état inconnu",
}
ETATS_CLAUDE = {"working": EN_COURS, "blocked": ATTEND, "done": TERMINEE,
                "failed": ECHEC, "stopped": ARRETEE}


class Arret(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def maintenant() -> str:
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


# ---------------------------------------------------------------- vault et liste des tâches

def trouver_vault(depart: str | None) -> Path:
    d = Path(depart or os.getcwd()).resolve()
    for p in (d, *d.parents):
        if (p / ".aios-vault").is_file():
            return p
    raise Arret(SANS_VAULT, "Je ne trouve pas de vault AIOS (fichier .aios-vault) depuis ce dossier.")


def dossier_etat(vault: Path) -> Path:
    base = vault / ".git" if (vault / ".git").is_dir() else vault / "prive-local"
    d = base / "aios-taches"
    d.mkdir(parents=True, exist_ok=True)
    return d


def charger(vault: Path) -> list[dict]:
    f = dossier_etat(vault) / "taches.json"
    if not f.exists():
        return []
    try:
        return json.loads(f.read_text(encoding="utf-8")).get("taches", [])
    except (json.JSONDecodeError, AttributeError):
        return []


def enregistrer(vault: Path, taches: list[dict]) -> None:
    f = dossier_etat(vault) / "taches.json"
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps({"version": 1, "taches": taches}, ensure_ascii=False, indent=2),
                   encoding="utf-8")
    os.replace(tmp, f)


def trouver(taches: list[dict], ref: str) -> dict:
    ref_min = ref.lower()
    exactes = [t for t in taches if t["id"] == ref or t.get("nom", "").lower() == ref_min]
    if exactes:
        return exactes[0]
    proches = [t for t in taches if ref_min in t.get("nom", "").lower() or t["id"].startswith(ref)]
    if len(proches) == 1:
        return proches[0]
    if len(proches) > 1:
        noms = ", ".join(t["nom"] for t in proches)
        raise Arret(ARGS, f"Plusieurs tâches correspondent à « {ref} » : {noms}. Précise laquelle.")
    raise Arret(INCONNUE, f"Aucune tâche « {ref} » dans la liste.")


def executer(cmd: list[str], cwd: str | None = None, timeout: int = 60) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=timeout, stdin=subprocess.DEVNULL)
    except FileNotFoundError:
        raise Arret(SANS_MOTEUR, f"Commande introuvable : {cmd[0]}.")
    except subprocess.TimeoutExpired:
        raise Arret(ECHEC_MOTEUR, f"{cmd[0]} n'a pas répondu à temps.")


# ---------------------------------------------------------------- branche dédiée (worktree)

def preparer_branche(depot: Path, branche: str) -> Path:
    """Copie de travail (git worktree) du dépôt sur <branche>, créée au besoin. Renvoie son chemin."""
    r = executer(["git", "-C", str(depot), "rev-parse", "--show-toplevel"])
    if r.returncode != 0:
        raise Arret(ARGS, f"{depot} n'est pas un dépôt Git : impossible d'y créer la branche {branche}.")
    racine = Path(r.stdout.strip())
    liste = executer(["git", "-C", str(racine), "worktree", "list", "--porcelain"]).stdout
    chemin = None
    for bloc in liste.split("\n\n"):
        lignes = dict(l.split(" ", 1) for l in bloc.splitlines() if " " in l)
        if lignes.get("branch") == f"refs/heads/{branche}":
            chemin = Path(lignes["worktree"])
    if chemin:
        return chemin
    cible = racine / ".claude" / "worktrees" / re.sub(r"[^A-Za-z0-9._-]+", "-", branche)
    existe = executer(["git", "-C", str(racine), "rev-parse", "--verify", "--quiet",
                       f"refs/heads/{branche}"]).returncode == 0
    cmd = ["git", "-C", str(racine), "worktree", "add", str(cible)]
    cmd += [branche] if existe else ["-b", branche]
    r = executer(cmd)
    if r.returncode != 0:
        raise Arret(ECHEC_MOTEUR, f"Impossible de préparer la branche {branche} : {r.stderr.strip()}")
    exclure = racine / ".git" / "info" / "exclude"
    if exclure.parent.is_dir():
        contenu = exclure.read_text(encoding="utf-8") if exclure.exists() else ""
        if ".claude/worktrees/" not in contenu:
            with exclure.open("a", encoding="utf-8") as f:
                f.write(("" if contenu.endswith("\n") or not contenu else "\n") + ".claude/worktrees/\n")
    return cible


# ---------------------------------------------------------------- moteur Claude Code

class Claude:
    nom = "claude"

    def __init__(self):
        self.exe = os.environ.get("AIOS_CLAUDE") or shutil.which("claude")
        if not self.exe:
            raise Arret(SANS_MOTEUR, "Claude Code (commande claude) est introuvable sur cet ordinateur.")

    def agents(self) -> dict[str, dict]:
        r = executer([self.exe, "agents", "--json", "--all"], timeout=30)
        if r.returncode != 0:
            return {}
        try:
            return {a["id"]: a for a in json.loads(r.stdout or "[]") if a.get("id")}
        except (json.JSONDecodeError, TypeError):
            return {}

    def lancer(self, tache: dict, consigne: str, etat_dir: Path, vault: Path) -> None:
        cmd = [self.exe, "--bg", "--name", tache["nom"], "--permission-mode", tache["mode"]]
        for d in tache.get("dossiers_ajoutes", []):
            cmd += ["--add-dir", d]
        if Path(tache["dossier"]).resolve() == vault:
            # Dans le vault, la tâche écrit dans le vrai vault, pas dans une copie isolée.
            cmd += ["--settings", json.dumps({"worktree": {"bgIsolation": "none"}})]
        cmd.append(consigne)
        r = executer(cmd, cwd=tache["dossier"])
        sortie = (r.stdout or "") + (r.stderr or "")
        m = re.search(r"backgrounded\s*·\s*([0-9a-fA-F]+)", sortie)
        if r.returncode != 0 or not m:
            if "not trusted" in sortie:
                raise Arret(ECHEC_MOTEUR, "Claude Code ne fait pas encore confiance à ce dossier. "
                            f"Ouvre-le une fois dans Claude Code ({tache['dossier']}), accepte, puis relance.")
            raise Arret(ECHEC_MOTEUR, "Claude Code n'a pas lancé la tâche : " + sortie.strip()[-500:])
        tache["ref"] = m.group(1)
        a = self.agents().get(tache["ref"], {})
        if a.get("sessionId"):
            tache["session"] = a["sessionId"]

    def etat(self, tache: dict, agents: dict | None = None) -> tuple[str, str]:
        a = (agents if agents is not None else self.agents()).get(tache.get("ref", ""))
        if not a:
            return INCONNU, ""
        if a.get("sessionId") and not tache.get("session"):
            tache["session"] = a["sessionId"]
        return ETATS_CLAUDE.get(a.get("state", ""), INCONNU), a.get("waitingFor", "")

    def suivre(self, tache: dict, lignes: int) -> str:
        r = executer([self.exe, "logs", tache["ref"]], timeout=30)
        texte = (r.stdout or r.stderr or "").rstrip()
        return "\n".join(texte.splitlines()[-lignes:])

    def ecrire(self, tache: dict, message: str) -> None:
        cible = tache.get("session") or tache["ref"]
        r = executer([self.exe, "--resume", cible, "--bg", message], cwd=tache["dossier"])
        sortie = (r.stdout or "") + (r.stderr or "")
        if r.returncode != 0:
            raise Arret(ECHEC_MOTEUR, "Claude Code n'a pas transmis le message : " + sortie.strip()[-500:])
        m = re.search(r"backgrounded\s*·\s*([0-9a-fA-F]+)", sortie)
        if m and m.group(1) != tache["ref"]:
            # Reprise impossible au même endroit : Claude a ouvert une copie de la conversation.
            tache["ref"] = m.group(1)
            tache.pop("session", None)

    def arreter(self, tache: dict) -> None:
        r = executer([self.exe, "stop", tache["ref"]], timeout=30)
        if r.returncode != 0:
            raise Arret(ECHEC_MOTEUR, "Claude Code n'a pas arrêté la tâche : " + (r.stderr or r.stdout).strip())

    def ouvrir(self, tache: dict) -> str:
        return f"claude attach {tache['ref']}"


# ---------------------------------------------------------------- moteur Codex

def processus_vivant(pid: int) -> bool:
    if pid <= 0:
        return False
    if os.name == "nt":
        r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True)
        return str(pid) in r.stdout
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    try:  # un processus zombie (fini, pas encore récupéré) compte comme fini
        with open(f"/proc/{pid}/stat", encoding="utf-8") as f:
            return f.read().split(") ", 1)[1][0] != "Z"
    except OSError:
        return True


class Codex:
    """Codex n'a pas de service de sessions en arrière-plan : on lance `codex exec --json` nous-mêmes
    et on garde son journal (une ligne JSON par événement) dans le dossier d'état du vault."""
    nom = "codex"

    def __init__(self):
        self.exe = os.environ.get("AIOS_CODEX") or shutil.which("codex")
        if not self.exe:
            raise Arret(SANS_MOTEUR, "Codex en ligne de commande (commande codex) est introuvable "
                        "sur cet ordinateur. L'app ChatGPT seule ne permet pas les tâches en arrière-plan.")

    def _journal(self, tache: dict, etat_dir: Path) -> Path:
        return etat_dir / f"{tache['id']}.jsonl"

    def _demarrer(self, tache: dict, etat_dir: Path, args: list[str]) -> None:
        journal = self._journal(tache, etat_dir)
        options = {}
        if os.name == "nt":
            options["creationflags"] = 0x00000008 | 0x00000200  # DETACHED_PROCESS | NEW_PROCESS_GROUP
        else:
            options["start_new_session"] = True
        with journal.open("a", encoding="utf-8") as out, \
                (etat_dir / f"{tache['id']}.err").open("a", encoding="utf-8") as err:
            try:
                p = subprocess.Popen([self.exe, *args], cwd=tache["dossier"], stdin=subprocess.DEVNULL,
                                     stdout=out, stderr=err, **options)
            except FileNotFoundError:
                raise Arret(SANS_MOTEUR, "Commande codex introuvable.")
        tache["pid"] = p.pid
        tache["debut_tour"] = journal.stat().st_size if journal.exists() else 0

    def lancer(self, tache: dict, consigne: str, etat_dir: Path, vault: Path) -> None:
        bac = "workspace-write" if tache["mode"] != "plan" else "read-only"
        args = ["exec", "--json", "--sandbox", bac, "--skip-git-repo-check", "-C", tache["dossier"]]
        for d in tache.get("dossiers_ajoutes", []):
            args += ["--add-dir", d]
        self._demarrer(tache, etat_dir, args + [consigne])
        tache["ref"] = tache["id"]

    def _evenements(self, tache: dict, etat_dir: Path, depuis: int = 0) -> list[dict]:
        journal = self._journal(tache, etat_dir)
        if not journal.exists():
            return []
        with journal.open(encoding="utf-8", errors="replace") as f:
            f.seek(depuis)
            evts = []
            for ligne in f:
                try:
                    evts.append(json.loads(ligne))
                except json.JSONDecodeError:
                    pass
        return evts

    def etat(self, tache: dict, etat_dir: Path) -> tuple[str, str]:
        tous = self._evenements(tache, etat_dir)
        for e in tous:
            if e.get("type") == "thread.started" and e.get("thread_id"):
                tache["session"] = e["thread_id"]
        if tache.get("arretee"):
            return ARRETEE, ""
        if processus_vivant(int(tache.get("pid", 0))):
            return EN_COURS, ""
        tour = self._evenements(tache, etat_dir, int(tache.get("debut_tour", 0)))
        types = [e.get("type") for e in tour]
        if "turn.completed" in types:
            return TERMINEE, ""
        if "turn.failed" in types or "error" in types or not types:
            return ECHEC, ""
        return ECHEC, ""

    def suivre(self, tache: dict, lignes: int, etat_dir: Path) -> str:
        sortie = []
        for e in self._evenements(tache, etat_dir):
            item = e.get("item") or {}
            if e.get("type") == "item.completed" and item.get("type") == "agent_message":
                sortie.append(item.get("text", ""))
            elif e.get("type") == "item.completed" and item.get("type") == "command_execution":
                sortie.append(f"$ {item.get('command', '')}")
            elif e.get("type") in ("turn.failed", "error"):
                sortie.append("Erreur : " + json.dumps(e.get("error") or e.get("message") or e, ensure_ascii=False))
        texte = "\n".join(sortie).rstrip()
        return "\n".join(texte.splitlines()[-lignes:])

    def ecrire(self, tache: dict, message: str, etat_dir: Path) -> None:
        if not tache.get("session"):
            raise Arret(IMPOSSIBLE, "Cette tâche Codex n'a pas d'identifiant de conversation : impossible de la reprendre.")
        tache.pop("arretee", None)
        self._demarrer(tache, etat_dir, ["exec", "--json", "--skip-git-repo-check", "-C", tache["dossier"],
                                         "resume", tache["session"], message])

    def arreter(self, tache: dict) -> None:
        pid = int(tache.get("pid", 0))
        if processus_vivant(pid):
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
            else:
                try:
                    os.killpg(pid, signal.SIGTERM)
                except OSError:
                    os.kill(pid, signal.SIGTERM)
        tache["arretee"] = True

    def ouvrir(self, tache: dict) -> str:
        return f"codex resume {tache['session']}" if tache.get("session") else ""


def moteur(nom: str):
    if nom == "codex":
        return Codex()
    if nom == "claude":
        return Claude()
    raise Arret(ARGS, f"Moteur inconnu : {nom} (claude ou codex).")


def moteur_par_defaut() -> str:
    choisi = os.environ.get("AIOS_TACHES_MOTEUR")
    if choisi:
        return choisi
    if os.environ.get("AIOS_MOTEUR") == "codex" or (not shutil.which("claude") and shutil.which("codex")):
        return "codex"
    return "claude"


# ---------------------------------------------------------------- état vivant

class Lecteur:
    """Lit l'état des tâches en n'appelant `claude agents` qu'une fois."""

    def __init__(self, etat_dir: Path):
        self.etat_dir = etat_dir
        self._moteurs: dict = {}
        self._agents = None

    def m(self, nom):
        if nom not in self._moteurs:
            self._moteurs[nom] = moteur(nom)
        return self._moteurs[nom]

    def etat(self, t: dict) -> tuple[str, str]:
        try:
            mot = self.m(t["moteur"])
        except Arret:
            return INCONNU, ""
        if isinstance(mot, Claude):
            if self._agents is None:
                self._agents = mot.agents()
            return mot.etat(t, self._agents)
        return mot.etat(t, self.etat_dir)


def vue(t: dict, etat: str, attend: str) -> dict:
    return {
        "id": t["id"], "nom": t["nom"], "projet": t.get("projet", ""), "feature": t.get("feature", ""),
        "branche": t.get("branche", ""), "moteur": t["moteur"], "dossier": t["dossier"],
        "lancee": t["lancee"], "etat": etat, "libelle": LIBELLES[etat], "attend": attend,
        "messages_en_attente": len(t.get("en_attente", [])),
    }


def livrer(t: dict, etat: str, lecteur: Lecteur) -> bool:
    """Envoie les messages mis de côté quand la tâche a fini son tour. Renvoie True si un message part."""
    if etat not in (TERMINEE, ECHEC) or not t.get("en_attente"):
        return False
    message = "\n\n".join(t["en_attente"])
    mot = lecteur.m(t["moteur"])
    if isinstance(mot, Claude):
        mot.ecrire(t, message)
    else:
        mot.ecrire(t, message, lecteur.etat_dir)
    t["en_attente"] = []
    t["vu"] = EN_COURS
    return True


# ---------------------------------------------------------------- commandes

def cmd_lancer(a, vault: Path) -> dict:
    consigne = a.consigne.strip()
    if not consigne:
        raise Arret(ARGS, "La consigne de la tâche est vide.")
    dossier = Path(a.dossier).expanduser().resolve() if a.dossier else vault
    if not dossier.is_dir():
        raise Arret(ARGS, f"Le dossier {dossier} n'existe pas sur cet ordinateur.")
    branche = a.branche or (f"feat/{a.feature}" if a.feature else "")
    if branche:
        dossier = preparer_branche(dossier, branche)
    nom = (a.nom or a.feature or consigne[:40]).strip()
    nom = re.sub(r"\s+", " ", nom)
    taches = charger(vault)
    if any(t["nom"].lower() == nom.lower() and t.get("vu") not in FINIS for t in taches):
        nom = f"{nom} {datetime.datetime.now():%H%M}"
    tache = {
        "id": uuid.uuid4().hex[:8], "nom": nom, "projet": a.projet or "", "feature": a.feature or "",
        "branche": branche, "dossier": str(dossier), "moteur": a.moteur or moteur_par_defaut(),
        "mode": a.mode, "dossiers_ajoutes": [str(Path(d).expanduser().resolve()) for d in a.ajouter_dossier],
        "lancee": maintenant(), "vu": EN_COURS, "en_attente": [],
    }
    etat_dir = dossier_etat(vault)
    moteur(tache["moteur"]).lancer(tache, consigne, etat_dir, vault)
    taches.append(tache)
    enregistrer(vault, taches)
    return vue(tache, EN_COURS, "")


def cmd_lister(a, vault: Path) -> list[dict]:
    taches = charger(vault)
    lecteur = Lecteur(dossier_etat(vault))
    sortie = []
    for t in taches:
        if a.projet and t.get("projet", "").lower() != a.projet.lower():
            continue
        if a.feature and t.get("feature", "") != a.feature:
            continue
        etat, attend = lecteur.etat(t)
        if not a.toutes and etat in FINIS and t.get("vu") in FINIS and t.get("relue"):
            continue
        sortie.append(vue(t, etat, attend))
    enregistrer(vault, taches)
    return sortie


def cmd_suivre(a, vault: Path) -> str:
    taches = charger(vault)
    t = trouver(taches, a.id)
    mot = moteur(t["moteur"])
    texte = mot.suivre(t, a.lignes) if isinstance(mot, Claude) else mot.suivre(t, a.lignes, dossier_etat(vault))
    t["relue"] = True
    enregistrer(vault, taches)
    return texte


def cmd_ecrire(a, vault: Path) -> dict:
    taches = charger(vault)
    t = trouver(taches, a.id)
    lecteur = Lecteur(dossier_etat(vault))
    etat, attend = lecteur.etat(t)
    message = a.message.strip()
    if not message:
        raise Arret(ARGS, "Le message est vide.")
    if etat == EN_COURS:
        t.setdefault("en_attente", []).append(message)
        enregistrer(vault, taches)
        return {**vue(t, etat, attend), "envoi": "en_attente"}
    if etat == ATTEND:
        ouvrir = lecteur.m(t["moteur"]).ouvrir(t)
        raise Arret(IMPOSSIBLE, f"La tâche « {t['nom']} » attend une réponse ({attend or 'une décision'}) "
                    f"qu'on ne peut donner que dans sa fenêtre : {ouvrir}")
    mot = lecteur.m(t["moteur"])
    if isinstance(mot, Claude):
        mot.ecrire(t, message)
    else:
        mot.ecrire(t, message, lecteur.etat_dir)
    t["vu"] = EN_COURS
    t.pop("relue", None)
    enregistrer(vault, taches)
    return {**vue(t, EN_COURS, ""), "envoi": "envoye"}


def cmd_arreter(a, vault: Path) -> dict:
    taches = charger(vault)
    t = trouver(taches, a.id)
    moteur(t["moteur"]).arreter(t)
    t["vu"] = ARRETEE
    t["en_attente"] = []
    enregistrer(vault, taches)
    return vue(t, ARRETEE, "")


def cmd_retirer(a, vault: Path) -> dict:
    taches = charger(vault)
    t = trouver(taches, a.id)
    taches.remove(t)
    enregistrer(vault, taches)
    return {"retiree": t["id"], "nom": t["nom"]}


def cmd_nouvelles(a, vault: Path) -> str:
    f = dossier_etat(vault) / "taches.json"
    if not f.exists():
        return ""
    taches = charger(vault)
    if all(t.get("vu") in FINIS and not t.get("en_attente") for t in taches):
        return ""
    lecteur = Lecteur(dossier_etat(vault))
    lignes = []
    for t in taches:
        if t.get("vu") in FINIS and not t.get("en_attente"):
            continue
        etat, attend = lecteur.etat(t)
        if etat == INCONNU:
            continue
        try:
            if livrer(t, etat, lecteur):
                lignes.append(f"- « {t['nom']} » : ton message lui a été transmis, elle reprend le travail.")
                continue
        except Arret as e:
            lignes.append(f"- « {t['nom']} » : ton message en attente n'a pas pu partir ({e}).")
        if etat == t.get("vu"):
            continue
        t["vu"] = etat
        quoi = {TERMINEE: "est terminée", ECHEC: "s'est arrêtée sur une erreur", ARRETEE: "a été arrêtée",
                ATTEND: "t'attend" + (f" ({attend})" if attend else ""), EN_COURS: "a repris"}[etat]
        projet = f" (projet {t['projet']})" if t.get("projet") else ""
        lignes.append(f"- « {t['nom']} »{projet} {quoi}.")
    enregistrer(vault, taches)
    return "\n".join(lignes)


def analyser(argv):
    p = argparse.ArgumentParser(prog="taches.py", description="Tâches en arrière-plan de l'AIOS.")
    p.add_argument("--vault")
    s = p.add_subparsers(dest="commande", required=True)
    l = s.add_parser("lancer")
    l.add_argument("--nom")
    l.add_argument("--dossier")
    l.add_argument("--projet")
    l.add_argument("--feature")
    l.add_argument("--branche")
    l.add_argument("--ajouter-dossier", action="append", default=[])
    l.add_argument("--moteur", choices=["claude", "codex"])
    l.add_argument("--mode", default="acceptEdits", choices=["acceptEdits", "default", "plan", "auto"])
    l.add_argument("consigne")
    li = s.add_parser("lister")
    li.add_argument("--toutes", action="store_true")
    li.add_argument("--projet")
    li.add_argument("--feature")
    su = s.add_parser("suivre")
    su.add_argument("id")
    su.add_argument("--lignes", type=int, default=40)
    e = s.add_parser("ecrire")
    e.add_argument("id")
    e.add_argument("message")
    for nom in ("arreter", "retirer"):
        s.add_parser(nom).add_argument("id")
    s.add_parser("nouvelles")
    return p.parse_args(argv)


def main(argv=None) -> int:
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8")
        except AttributeError:
            pass
    try:
        a = analyser(argv)
    except SystemExit as e:
        return ARGS if e.code else 0
    try:
        vault = trouver_vault(a.vault)
        if a.commande in ("suivre", "nouvelles"):
            texte = {"suivre": cmd_suivre, "nouvelles": cmd_nouvelles}[a.commande](a, vault)
            if texte:
                print(texte)
            return 0
        fonctions = {"lancer": cmd_lancer, "lister": cmd_lister, "ecrire": cmd_ecrire,
                     "arreter": cmd_arreter, "retirer": cmd_retirer}
        print(json.dumps(fonctions[a.commande](a, vault), ensure_ascii=False, indent=2))
        return 0
    except Arret as e:
        print(str(e), file=sys.stderr)
        return e.code


if __name__ == "__main__":
    sys.exit(main())
