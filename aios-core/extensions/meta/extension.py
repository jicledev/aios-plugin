"""Extension meta : les Pages Facebook et les comptes Instagram professionnels, par l'API Graph.

Aucun compte n'est écrit ici. Le jeton META_TOKEN (trousseau du système ou variable
d'environnement) dit à quelles Pages on a accès ; chaque Page porte son compte Instagram relié.
Un jeton d'utilisateur système (portefeuille Business) ou un jeton longue durée d'utilisateur
convient, avec les autorisations pages_show_list, pages_read_engagement, pages_manage_posts,
read_insights, instagram_basic, instagram_content_publish, instagram_manage_insights et, pour
les comptes pub, ads_read.

Bibliothèque standard seulement. Images : fichiers JPEG ou PNG sur l'ordinateur.
"""

import datetime as dt
import json
import mimetypes
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Literal

from aios_connecteurs import Contexte, Extension, Refus

ext = Extension("meta")

GRAPH = "https://graph.facebook.com/v23.0"
DELAI = 120  # secondes, pour chaque appel réseau
SECRET = "META_TOKEN"


# --- appels à l'API -------------------------------------------------------------------------

def _requete(methode: str, url: str, donnees: bytes | None, entetes: dict[str, str]) -> dict:
    """Un appel HTTP brut. Isolé pour que les tests le remplacent."""
    req = urllib.request.Request(url, data=donnees, method=methode, headers=entetes)
    try:
        with urllib.request.urlopen(req, timeout=DELAI) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read()).get("error", {})
        except Exception:
            err = {"message": str(e)}
        msg = err.get("error_user_msg") or err.get("message")
        raise Refus(f"Meta refuse ({err.get('code')}) : {msg}") from None
    except urllib.error.URLError as e:
        raise Refus(f"Meta injoignable : {e.reason}") from None


class Graph:
    """Le client de l'API : le jeton de l'utilisateur en en-tête, celui d'une Page en paramètre."""

    def __init__(self, jeton: str):
        self.jeton = jeton

    def appel(self, methode: str, chemin: str, params: dict | None = None,
              fichiers: dict[str, Path] | None = None, jeton_page: str | None = None) -> dict:
        params = {k: v for k, v in (params or {}).items() if v is not None}
        if jeton_page:
            params["access_token"] = jeton_page
        url = chemin if chemin.startswith("http") else f"{GRAPH}/{chemin.lstrip('/')}"
        entetes = {"Authorization": f"Bearer {self.jeton}"}
        donnees = None
        if methode == "GET":
            if params:
                url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
        elif fichiers:
            frontiere = uuid.uuid4().hex
            corps = bytearray()
            for k, v in params.items():
                corps += f"--{frontiere}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()
            for k, p in fichiers.items():
                mime = mimetypes.guess_type(str(p))[0] or "application/octet-stream"
                corps += (f"--{frontiere}\r\nContent-Disposition: form-data; name=\"{k}\"; "
                          f"filename=\"{p.name}\"\r\nContent-Type: {mime}\r\n\r\n").encode()
                corps += p.read_bytes() + b"\r\n"
            corps += f"--{frontiere}--\r\n".encode()
            donnees = bytes(corps)
            entetes["Content-Type"] = f"multipart/form-data; boundary={frontiere}"
        else:
            donnees = urllib.parse.urlencode(params).encode()
            entetes["Content-Type"] = "application/x-www-form-urlencoded"
        return _requete(methode, url, donnees, entetes)

    def liste(self, chemin: str, params: dict, maximum: int = 100, jeton_page: str | None = None) -> list[dict]:
        """Les éléments d'une liste paginée de l'API, jusqu'à `maximum`."""
        rep = self.appel("GET", chemin, params, jeton_page=jeton_page)
        out = list(rep.get("data", []))
        while len(out) < maximum and rep.get("paging", {}).get("next"):
            rep = self.appel("GET", rep["paging"]["next"])
            out += rep.get("data", [])
        return out[:maximum]


def _graph(contexte: Contexte) -> Graph:
    try:
        return Graph(contexte.secret(SECRET))
    except Refus as e:
        raise Refus(f"{e} Pour être guidé pas à pas, dis « branche mes comptes Meta ».") from None


# --- les comptes ----------------------------------------------------------------------------

def _pages(g: Graph) -> list[dict]:
    """Les Pages auxquelles le jeton donne accès, avec leur jeton et leur compte Instagram."""
    pages = g.liste("me/accounts", {"fields": "id,name,access_token,instagram_business_account{id,username}",
                                    "limit": 100})
    if not pages:
        raise Refus("Ce jeton ne donne accès à aucune Page Facebook. Dans Meta Business Suite, "
                    "donne à l'utilisateur du jeton l'accès à tes Pages, puis réessaie.")
    return pages


def _choisir(pages: list[dict], compte: str | None) -> dict:
    """La Page désignée par `compte` : son nom, son identifiant, ou le @ de son Instagram."""
    if not compte:
        if len(pages) == 1:
            return pages[0]
        noms = ", ".join(p["name"] for p in pages)
        raise Refus(f"Plusieurs Pages sont accessibles ({noms}) : précise laquelle avec `compte`.")
    c = compte.strip().lower().lstrip("@")
    for p in pages:
        ig = p.get("instagram_business_account") or {}
        if c in (p["id"], p["name"].lower(), str(ig.get("id", "")), str(ig.get("username", "")).lower()):
            return p
    noms = ", ".join(p["name"] for p in pages)
    raise Refus(f"Aucune Page ne correspond à « {compte} ». Pages accessibles : {noms}.")


def _instagram(page: dict) -> str:
    ig = page.get("instagram_business_account")
    if not ig:
        raise Refus(f"La Page « {page['name']} » n'a pas de compte Instagram professionnel relié.")
    return ig["id"]


# --- petites aides --------------------------------------------------------------------------

def _quand(texte: str | None) -> int | None:
    """« AAAA-MM-JJ HH:MM » à l'heure de l'ordinateur (ou avec un fuseau) -> temps Unix."""
    if not texte:
        return None
    try:
        moment = dt.datetime.fromisoformat(texte.strip())
    except ValueError:
        raise Refus(f"Date illisible « {texte} » : écris-la AAAA-MM-JJ HH:MM.") from None
    if moment.tzinfo is None:
        moment = moment.astimezone()  # heure locale de l'ordinateur, été comme hiver
    ts = int(moment.timestamp())
    if ts < time.time() + 10 * 60:
        raise Refus("La date doit être au moins 10 minutes dans le futur.")
    if ts > time.time() + 30 * 24 * 3600:
        raise Refus("Facebook ne programme pas à plus de 30 jours.")
    return ts


def _heure(ts: int) -> str:
    return dt.datetime.fromtimestamp(ts).astimezone().strftime("%Y-%m-%d %H:%M")


def _images(images: list[str] | str | None, contexte: Contexte) -> list[Path]:
    """Chemins absolus, ou relatifs au vault. Accepte aussi une liste séparée par des virgules."""
    if not images:
        return []
    if isinstance(images, str):
        images = [i for i in images.split(",") if i.strip()]
    out = []
    for i in images:
        p = Path(i.strip()).expanduser()
        if not p.is_absolute() and contexte.vault is not None:
            p = contexte.vault / p
        if not p.is_file():
            raise Refus(f"Image introuvable : {i}")
        out.append(p)
    return out


def _court(texte: str | None, n: int = 80) -> str:
    texte = (texte or "").replace("\n", " ")
    return texte if len(texte) <= n else texte[: n - 1] + "…"


# --- capacités de lecture -------------------------------------------------------------------

@ext.capacite("reseaux.comptes")
def comptes(contexte: Contexte) -> dict:
    """Liste les Pages Facebook, leurs comptes Instagram et les comptes pub auxquels le jeton Meta donne accès.

    À appeler d'abord : les noms rendus se passent tels quels en `compte` aux autres outils.
    """
    g = _graph(contexte)
    moi = g.appel("GET", "me", {"fields": "id,name"})
    out: dict = {"jeton": moi.get("name"), "pages": [], "comptes_pub": []}
    for p in _pages(g):
        info = g.appel("GET", p["id"], {"fields": "followers_count,link"}, jeton_page=p["access_token"])
        page = {"nom": p["name"], "id": p["id"], "abonnes": info.get("followers_count", 0),
                "lien": info.get("link")}
        ig = p.get("instagram_business_account")
        if ig:
            d = g.appel("GET", ig["id"], {"fields": "username,followers_count,media_count"})
            try:
                q = g.appel("GET", f"{ig['id']}/content_publishing_limit",
                            {"fields": "quota_usage,config"})["data"][0]
                quota = f"{q['quota_usage']}/{q['config']['quota_total']} sur 24 h"
            except (Refus, KeyError, IndexError):
                quota = None
            page["instagram"] = {"compte": "@" + d.get("username", ""), "id": ig["id"],
                                 "abonnes": d.get("followers_count", 0),
                                 "publications": d.get("media_count", 0), "quota": quota}
        out["pages"].append(page)
    try:
        for a in g.liste("me/adaccounts", {"fields": "name,account_status,amount_spent,currency", "limit": 50}):
            out["comptes_pub"].append({"nom": a.get("name"), "id": a.get("id"),
                                       "actif": a.get("account_status") == 1,
                                       "depense": f"{int(a.get('amount_spent', 0)) / 100:.2f} {a.get('currency', '')}"})
    except Refus:
        out["comptes_pub"] = "illisibles (le jeton n'a pas l'autorisation ads_read)"
    return out


@ext.capacite("reseaux.lire")
def lire(contexte: Contexte, compte: str | None = None, nombre: int = 5) -> dict:
    """Derniers posts Facebook et Instagram d'une Page, et ses posts Facebook programmés par l'API.

    `compte` : nom de la Page, son identifiant ou le @ de son Instagram (facultatif s'il n'y a qu'une Page).
    Les posts programmés dans Meta Business Suite n'apparaissent pas : seulement ceux de l'API.
    """
    g = _graph(contexte)
    p = _choisir(_pages(g), compte)
    jp, n = p["access_token"], int(nombre)
    out: dict = {"page": p["name"]}
    out["facebook_programmes"] = [
        {"id": s["id"], "quand": _heure(s["scheduled_publish_time"]), "texte": _court(s.get("message"))}
        for s in g.liste(f"{p['id']}/scheduled_posts", {"fields": "id,message,scheduled_publish_time"},
                         jeton_page=jp)]
    out["facebook"] = [
        {"id": x["id"], "date": x["created_time"][:16], "lien": x.get("permalink_url"), "texte": _court(x.get("message"))}
        for x in g.liste(f"{p['id']}/posts", {"fields": "id,message,created_time,permalink_url", "limit": n},
                         maximum=n, jeton_page=jp)]
    if p.get("instagram_business_account"):
        ig = _instagram(p)
        out["instagram"] = [
            {"id": m["id"], "date": m["timestamp"][:16], "type": m["media_type"], "lien": m.get("permalink"),
             "texte": _court(m.get("caption"))}
            for m in g.liste(f"{ig}/media", {"fields": "id,caption,media_type,timestamp,permalink", "limit": n},
                             maximum=n)]
    return out


# Les métriques de l'API, sous un nom lisible.
NOMS = {
    "post_media_view": "vues", "post_total_media_view_unique": "personnes_touchees",
    "post_clicks": "clics", "post_reactions_like_total": "j_aime",
    "reach": "personnes_touchees", "saved": "enregistrements", "shares": "partages", "views": "vues",
}


def _mesures(g: Graph, chemin: str, metriques: str, jeton_page: str | None = None) -> dict:
    try:
        vals = g.appel("GET", f"{chemin}/insights", {"metric": metriques}, jeton_page=jeton_page)["data"]
        return {NOMS.get(v["name"], v["name"]): v["values"][0]["value"] for v in vals if v.get("values")}
    except Refus as e:
        return {"erreur": str(e)[:100]}


@ext.capacite("reseaux.chiffres")
def chiffres(contexte: Contexte, compte: str | None = None, nombre: int = 10) -> dict:
    """Abonnés de la Page et de son Instagram, et chiffres des derniers posts (portée, vues, j'aime, partages).

    `compte` : nom de la Page, son identifiant ou le @ de son Instagram (facultatif s'il n'y a qu'une Page).
    """
    g = _graph(contexte)
    p = _choisir(_pages(g), compte)
    jp, n = p["access_token"], int(nombre)
    info = g.appel("GET", p["id"], {"fields": "followers_count,fan_count"}, jeton_page=jp)
    out: dict = {"page": p["name"], "facebook_abonnes": info.get("followers_count", 0), "facebook": []}
    for x in g.liste(f"{p['id']}/posts", {"fields": "id,created_time,permalink_url", "limit": n},
                     maximum=n, jeton_page=jp):
        out["facebook"].append({"date": x["created_time"][:10], "lien": x.get("permalink_url"), **_mesures(
            g, x["id"], "post_media_view,post_total_media_view_unique,post_clicks,post_reactions_like_total", jp)})
    if p.get("instagram_business_account"):
        ig = _instagram(p)
        d = g.appel("GET", ig, {"fields": "followers_count,media_count"})
        out["instagram_abonnes"] = d.get("followers_count", 0)
        out["instagram"] = []
        for m in g.liste(f"{ig}/media", {"fields": "id,media_type,timestamp,permalink,like_count,comments_count",
                                         "limit": n}, maximum=n):
            out["instagram"].append({"date": m["timestamp"][:10], "type": m["media_type"], "lien": m.get("permalink"),
                                     "j_aime": m.get("like_count", 0), "commentaires": m.get("comments_count", 0),
                                     **_mesures(g, m["id"], "reach,saved,shares,views")})
    return out


# --- publier --------------------------------------------------------------------------------

def _heberger(g: Graph, page: dict, image: Path) -> str:
    """Instagram ne prend que des images en ligne : dépose la photo sur la Page sans la publier."""
    photo = g.appel("POST", f"{page['id']}/photos", {"published": "false", "temporary": "true"},
                    fichiers={"source": image}, jeton_page=page["access_token"])
    info = g.appel("GET", photo["id"], {"fields": "images"}, jeton_page=page["access_token"])
    return max(info["images"], key=lambda i: i["width"] * i["height"])["source"]


def _attendre(g: Graph, conteneur: str) -> None:
    for _ in range(60):
        st = g.appel("GET", conteneur, {"fields": "status_code,status"})
        if st.get("status_code") == "FINISHED":
            return
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            raise Refus(f"Instagram n'a pas pu préparer la publication : {st.get('status')}")
        time.sleep(3)
    raise Refus("Instagram n'a pas fini de préparer la publication après 3 minutes.")


def _publier_facebook(g: Graph, page: dict, texte: str, images: list[Path], lien: str | None,
                      quand: int | None) -> dict:
    jp = page["access_token"]
    programme = {"published": "false", "scheduled_publish_time": quand} if quand else {}
    if len(images) == 1:
        rep = g.appel("POST", f"{page['id']}/photos", {"caption": texte, **programme},
                      fichiers={"source": images[0]}, jeton_page=jp)
        post = rep.get("post_id") or rep["id"]
    else:
        params: dict = {"message": texte, **programme}
        for i, img in enumerate(images):
            photo = g.appel("POST", f"{page['id']}/photos", {"published": "false"},
                            fichiers={"source": img}, jeton_page=jp)
            params[f"attached_media[{i}]"] = json.dumps({"media_fbid": photo["id"]})
        if lien and not images:
            params["link"] = lien
        post = g.appel("POST", f"{page['id']}/feed", params, jeton_page=jp)["id"]
    if quand:
        return {"facebook": "programmé", "id": post, "quand": _heure(quand)}
    lien_post = g.appel("GET", post, {"fields": "permalink_url"}, jeton_page=jp).get("permalink_url")
    return {"facebook": "publié", "id": post, "lien": lien_post}


def _publier_instagram(g: Graph, page: dict, texte: str, images: list[Path], forme: str, essai: bool) -> dict:
    ig = _instagram(page)
    if forme == "story":
        if len(images) != 1:
            raise Refus("Une story Instagram prend une seule image.")
        conteneur = g.appel("POST", f"{ig}/media", {"image_url": _heberger(g, page, images[0]),
                                                   "media_type": "STORIES"})["id"]
    else:
        if not 1 <= len(images) <= 10:
            raise Refus("Un post Instagram prend de 1 à 10 images.")
        urls = [_heberger(g, page, i) for i in images]
        if len(urls) == 1:
            conteneur = g.appel("POST", f"{ig}/media", {"image_url": urls[0], "caption": texte})["id"]
        else:
            enfants = [g.appel("POST", f"{ig}/media", {"image_url": u, "is_carousel_item": "true"})["id"]
                       for u in urls]
            for e in enfants:
                _attendre(g, e)
            conteneur = g.appel("POST", f"{ig}/media", {"media_type": "CAROUSEL", "children": ",".join(enfants),
                                                       "caption": texte})["id"]
    _attendre(g, conteneur)
    if essai:
        return {"instagram": "essai", "conteneur": conteneur,
                "note": "prêt mais rien de publié ; il expire seul sous 24 h"}
    media = g.appel("POST", f"{ig}/media_publish", {"creation_id": conteneur})["id"]
    return {"instagram": "publié", "id": media, "lien": g.appel("GET", media, {"fields": "permalink"}).get("permalink")}


@ext.capacite("reseaux.publier")
def publier(
    contexte: Contexte,
    reseau: Literal["facebook", "instagram"],
    texte: str = "",
    images: list[str] | None = None,
    compte: str | None = None,
    forme: Literal["post", "story"] = "post",
    date: str | None = None,
    lien: str | None = None,
    essai: bool = False,
) -> dict:
    """Publie sur une Page Facebook ou sur son compte Instagram, tout de suite ou à une date (Facebook seulement).

    `reseau` : facebook ou instagram. `texte` : le message ou la légende.
    `images` : chemins de fichiers JPEG ou PNG, absolus ou relatifs au vault, dans l'ordre
    (Facebook : 0 à plusieurs ; Instagram : 1 à 10, un carrousel au-delà d'une ; story : 1).
    `compte` : nom de la Page, son identifiant ou le @ de son Instagram (facultatif s'il n'y a qu'une Page).
    `forme` : post, ou story (Instagram). `date` : « AAAA-MM-JJ HH:MM », heure de l'ordinateur,
    de 10 minutes à 30 jours (Facebook seulement : Instagram ne sait pas programmer).
    `lien` : lien d'un post Facebook sans image. `essai` (Instagram) : prépare sans publier.
    Ce qui est publié est visible de tous : ne l'appelle qu'avec l'accord de l'utilisateur sur le texte et les images.
    """
    reseau = reseau.lower()
    if reseau not in ("facebook", "instagram"):
        raise Refus("`reseau` vaut facebook ou instagram.")
    if forme not in ("post", "story"):
        raise Refus("`forme` vaut post ou story.")
    essai = essai in (True, "true", "1", "oui")
    fichiers = _images(images, contexte)
    g = _graph(contexte)
    page = _choisir(_pages(g), compte)
    if reseau == "facebook":
        if forme == "story":
            raise Refus("Les stories Facebook ne se publient pas par l'API : seulement les stories Instagram.")
        if essai:
            raise Refus("Le mode essai n'existe que pour Instagram.")
        if not texte and not fichiers and not lien:
            raise Refus("Rien à publier : donne un texte, une image ou un lien.")
        return _publier_facebook(g, page, texte, fichiers, lien, _quand(date))
    if date:
        raise Refus("Instagram ne sait pas programmer : publie à l'heure voulue (par exemple avec une tâche programmée).")
    return _publier_instagram(g, page, texte, fichiers, forme, essai)


@ext.capacite("reseaux.supprimer")
def supprimer(contexte: Contexte, id: str, compte: str | None = None) -> str:
    """Supprime un post Facebook, publié ou programmé, par son identifiant (rendu par reseaux_lire ou à la publication).

    Les posts Instagram ne se suppriment pas par l'API : il faut le faire dans l'application.
    `compte` : la Page du post (facultatif : déduit de l'identifiant « page_post » ou s'il n'y a qu'une Page).
    """
    g = _graph(contexte)
    pages = _pages(g)
    if compte is None and "_" in id:
        compte = id.split("_", 1)[0]
    page = _choisir(pages, compte)
    g.appel("DELETE", id, jeton_page=page["access_token"])
    return f"Supprimé de la Page « {page['name']} » : {id}"
