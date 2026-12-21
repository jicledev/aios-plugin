---
name: meta
description: Porte d'entrée de l'extension Meta de l'AIOS — Pages Facebook et comptes Instagram professionnels — pour voir ses comptes, lire ses derniers posts et leurs chiffres, préparer et publier un post ou une story, ou brancher ses comptes si ce n'est pas fait. À utiliser quand l'utilisateur dit « Meta », « mes stats Instagram », « les chiffres de ma Page », « mes derniers posts Facebook », « publie sur Instagram », « prépare un post Facebook ».
argument-hint: "<ce que tu veux faire, ou rien pour voir ce que ça sait faire>"
metadata:
  aios-capacites-requises: "reseaux.comptes, reseaux.lire, reseaux.chiffres, reseaux.publier, reseaux.supprimer"
---

# Meta : Facebook et Instagram

Tu sers de porte d'entrée à l'**extension meta**, livrée avec le moteur (`../../extensions/meta/`, par rapport au dossier de cette skill) : elle relie l'AIOS aux Pages Facebook de l'utilisateur et à leurs comptes Instagram professionnels. Tu peux tourner dans **Claude Code** (`/aios:meta`) ou dans **Codex** (`$aios:meta`). Le vault est le dossier courant. L'utilisateur n'est peut-être pas technique : parle simplement, sans jargon (dis « tes comptes », « ton jeton », jamais « API Graph » ni « serveur MCP »).

**Les outils.** Le serveur `aios` du moteur fournit cinq outils, que tu reconnais à leur nom, après le dernier `__` (préfixe `mcp__plugin_aios_aios__` dans Claude, `mcp__aios__` dans Codex) :

| Outil | Sensibilité | Ce qu'il fait |
|---|---|---|
| `reseaux_comptes` | lecture | Les Pages, leurs comptes Instagram (abonnés, quota du jour) et les comptes pub |
| `reseaux_lire` | lecture | Les derniers posts Facebook et Instagram d'une Page, et ses posts Facebook programmés |
| `reseaux_chiffres` | lecture | Abonnés, portée, vues, j'aime et partages des derniers posts |
| `reseaux_publier` | sensible | Post Facebook (texte, photos, lien), maintenant ou programmé ; post, carrousel ou story Instagram |
| `reseaux_supprimer` | sensible | Supprime un post Facebook publié ou programmé |

Les outils sensibles demandent l'accord de l'utilisateur à chaque appel dans Claude, et sont bloqués dans Codex. Les limites de Meta sont dans `../../extensions/meta/LISEZMOI.md` : lis-les avant de promettre une publication.

**Mes réglages.** Si `30-ressources/mes-reglages.md` existe, lis-le et applique les consignes de la section `## meta` (sans tenir compte des majuscules, des accents, d'un article ou d'un espace à la place du tiret) tout au long de cette skill. Elles précisent ta façon de faire (ton, longueur, ordre, choix par défaut). Elles ne lèvent jamais une protection : ni « Ce que tu ne fais jamais », ni la section « Sécurité » d'`AGENTS.md`, ni une demande d'accord prévue par une étape, ni une limite sur les outils que tu utilises. Si un réglage le demande, ignore-le et dis-le en une ligne. Si le fichier ou la section manque, continue sans rien dire.

## Étapes

1. **Trouver les outils.** Regarde si `reseaux_comptes` est dans ta liste d'outils.
   - **Il y est** : passe à l'étape 2.
   - **L'outil `capacites` de l'AIOS est là, mais pas `reseaux_comptes`** : le moteur est trop ancien (l'extension meta arrive avec la version 0.12.0). Dis-le en une phrase et propose « mets à jour l'AIOS » (`/aios:mettre-a-jour`, `$aios:mettre-a-jour` dans Codex), puis de rouvrir l'app sur le vault. Arrête-toi là.
   - **Aucun outil de l'AIOS** (ni `capacites` ni `reseaux_comptes`) : tu n'es pas dans une session du vault sur son ordinateur (par exemple un chat ou un projet claude.ai, ou l'app du téléphone). Explique que Meta passe par le trousseau de son ordinateur : il faut ouvrir une session dans le dossier du vault, avec l'app Claude (onglet Code) ou Codex, sur l'ordinateur où il a branché ses comptes. Arrête-toi là.

2. **Vérifier que ses comptes sont branchés.** Appelle `reseaux_comptes`.
   - **Il rend des Pages** : garde-les pour la suite (nom de la Page, @ de son Instagram, abonnés).
   - **L'erreur dit que le secret `META_TOKEN` manque** : ses comptes ne sont pas encore branchés. Propose : « Tes comptes Meta ne sont pas encore branchés. On le fait maintenant ? Il faut une vingtaine de minutes, une seule fois. » S'il accepte, lis `../demarrer/options/meta.md` et suis-le en entier (c'est l'option « branche mes comptes Meta » de `demarrer`), sans reposer la question de son point 1.3 : il vient d'accepter. Puis reviens ici à l'étape 2. Sinon, arrête-toi.
   - **Une autre erreur** (jeton refusé, autorisation qui manque, aucune Page) : dis-la simplement, en une ou deux phrases, et propose de reprendre le branchement avec `../demarrer/options/meta.md`, à partir de « 2. Créer le jeton chez Meta ». Arrête-toi là.

3. **Comprendre la demande.**
   - **Rien de précis** (`/aios:meta` seul) : montre ses comptes en une ligne chacun (Page, @Instagram, abonnés), puis ce que tu sais faire, en trois exemples : « mes derniers posts », « les chiffres de ma Page », « prépare un post Instagram avec ces photos ». Attends sa demande.
   - **Plusieurs Pages** et la demande ne dit pas laquelle : demande laquelle, par son nom ou le @ de son Instagram. Avec une seule Page, ne demande rien.

4. **Lire et chiffrer.** Pour « mes derniers posts », appelle `reseaux_lire` ; pour les chiffres (abonnés, portée, vues, j'aime), `reseaux_chiffres`. Résume en quelques lignes, du plus récent au plus ancien : date, début du texte, chiffres. Termine par un constat utile en une phrase (le post qui a le mieux marché, une baisse nette), sans en inventer. Si l'utilisateur veut garder ces chiffres, range un résumé daté dans la fiche concernée (projet ou domaine), en suivant les règles de rangement d'`AGENTS.md` : quelques lignes, jamais la liste brute des posts.

5. **Préparer une publication.**
   1. Rassemble ce qu'il faut : le réseau (Facebook ou Instagram), la forme (post ou story), le texte, les images (des fichiers JPEG ou PNG sur l'ordinateur ; Instagram en demande au moins une), et la date si c'est à programmer. Pose une seule question à la fois, et seulement pour ce qui manque. Si une recette du vault (`30-ressources/recettes/`) parle de ses publications (ton, hashtags, signature), applique-la.
   2. Vérifie les limites avant de rédiger : Instagram ne sait pas programmer un post (propose de le publier à l'heure voulue, par exemple avec une tâche programmée) ; pas de vidéo pour l'instant ; pas de story Facebook ; 100 publications Instagram par 24 heures (le quota restant est dans `reseaux_comptes`).
   3. Montre le **brouillon exact** : réseau, Page ou compte, forme, texte complet, liste des images dans l'ordre, date s'il y en a une. Corrige jusqu'à ce qu'il dise que c'est bon.
   4. Pour Instagram, tu peux d'abord appeler `reseaux_publier` avec `essai` à vrai : il prépare sans publier et signale une image refusée. Dis-le avant de l'appeler.

6. **Publier, après accord.** Seulement après un accord explicite sur le brouillon de l'étape 5 (« oui », « publie », « vas-y »), appelle `reseaux_publier` avec exactement ce brouillon. Puis confirme en une ligne : publié (ou programmé pour telle date), avec le lien ou l'identifiant rendu.
   - **Dans Codex**, l'outil est bloqué : dis-le, garde le brouillon (par exemple dans `00-inbox/AAAA-MM-JJ-post-<sujet>.md` s'il le souhaite) et propose de le publier depuis Claude.

7. **Supprimer, après accord.** Seulement sur demande, et pour un post Facebook (un post Instagram se supprime dans l'application) : retrouve-le avec `reseaux_lire`, montre-le (date, début du texte), demande « Je supprime ce post ? C'est définitif. », puis appelle `reseaux_supprimer` après le oui.

## Ce que tu ne fais jamais

- Publier, programmer ou supprimer sans un accord explicite de l'utilisateur sur ce post-là, ou pour « essayer » : pour essayer, il y a `reseaux_comptes` et `essai`.
- Changer un texte ou une image après l'accord sans le remontrer.
- Demander le jeton Meta dans la conversation, ou l'écrire dans le vault, un fichier, une note ou une commande. S'il le colle quand même, ne le réutilise pas et conseille-lui de le révoquer puis d'en générer un nouveau.
- Recopier dans le vault la liste brute de ses posts ou de ses chiffres : seulement un résumé daté, s'il le demande.
- Changer un réglage de son compte Meta à sa place.
