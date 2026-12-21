# Option — les comptes Meta (Facebook et Instagram)

**Ce que ça apporte.** Je peux publier sur ta Page Facebook et sur ton compte Instagram (posts, carrousels, stories, posts Facebook programmés), et te donner leurs chiffres (abonnés, portée, vues). Tu valides chaque publication avant qu'elle parte.

**Temps.** Vingt minutes, une seule fois, dans le site de Meta.

Les chemins sont donnés par rapport au dossier de la skill `demarrer` (`<dossier de cette skill>` désigne ce dossier). Le vault est le dossier courant. Le serveur des extensions est `<dossier de cette skill>/../../connecteurs/serveur.py` : avant de donner une commande à l'utilisateur, remplace ce chemin par son chemin **absolu**, pour qu'il puisse la copier telle quelle.

**Règle des lignes de `.aios-vault`.** Quand tu écris une décision (`oui`, `non`), elle remplace l'ancienne ligne de la même option, sans toucher aux autres lignes, et tu retires sa ligne `-plus-tard` s'il y en a une. Une ligne `-plus-tard` remplace elle aussi l'ancienne ligne de report.

L'utilisateur n'est peut-être pas technique : une étape à la fois, attends qu'il dise qu'elle est faite avant de passer à la suivante, et donne chaque lien en entier. Tu ne vois jamais son jeton.

## 1. Déjà branché ?

1. Lance `uv --version`. S'il manque, lis `uv.md` (dans `options/`) et suis-le, puis reviens ici. Si uv ne s'installe pas, dis que l'option attendra et écris `meta-plus-tard: AAAA-MM-JJ` (date du jour) dans `.aios-vault`, sans toucher aux autres lignes.
2. Lance `uv run --script "<dossier de cette skill>/../../connecteurs/serveur.py" secrets`. Si `META_TOKEN` y est présent, lance `uv run --script "<dossier de cette skill>/../../connecteurs/serveur.py" appeler reseaux.comptes` :
   - il rend des Pages : montre-les (nom de la Page, compte Instagram, abonnés), écris `meta: oui` dans `.aios-vault` et passe à « 4. Conclure » ;
   - il rend une erreur : dis-la simplement, puis reprends à l'étape 2 (le jeton manque probablement d'une autorisation ou d'une Page).
3. Sinon, demande : « On branche tes comptes Meta maintenant ? Il faut une vingtaine de minutes. » Après « plus tard », écris `meta-plus-tard: AAAA-MM-JJ` (date du jour) ; après « non », `meta: non`. Arrête-toi là.

## 2. Créer le jeton chez Meta

Un **jeton** est une clé qui permet à l'AIOS d'agir sur tes comptes. On en crée un pour un « utilisateur système » : un compte technique de ton portefeuille Meta, qui n'expire pas et que tu peux couper à tout moment.

1. **Les prérequis.** Vérifie avec lui, un par un :
   - une **Page Facebook** dont il est administrateur ;
   - un **portefeuille Meta Business** (business.facebook.com) qui possède cette Page. Sinon : https://business.facebook.com/overview, « Créer un compte », puis dans « Paramètres › Comptes › Pages », « Ajouter » sa Page ;
   - pour Instagram, un compte **professionnel** (créateur ou entreprise) **relié à la Page** : dans l'app Instagram, « Paramètres › Type de compte et outils » pour passer en professionnel, puis sur la Page, « Paramètres › Comptes liés › Instagram ». Sans Instagram, Facebook seul marchera.
2. **Une app Meta.** Sur https://developers.facebook.com/apps, « Créer une app ». Nom : par exemple « AIOS ». Cas d'utilisation : « Autre », puis type « Entreprise ». Relie-la à son portefeuille. (S'il n'a pas encore de compte développeur, le site lui demande d'abord de l'activer : c'est gratuit.)
3. **L'utilisateur système.** Sur https://business.facebook.com/settings/system-users : « Ajouter », nom « aios », rôle « Employé ». Puis, sur cet utilisateur, « Attribuer des éléments » :
   - **Apps** : l'app créée à l'étape 2, contrôle total ;
   - **Pages** : sa Page, au moins « Contenu » et « Statistiques » (le plus simple : contrôle total) ;
   - **Comptes Instagram** : son compte, s'il apparaît ;
   - **Comptes publicitaires**, seulement s'il veut voir ses dépenses de pub : accès en lecture.
4. **Générer le jeton.** Toujours sur cet utilisateur : « Générer un token ». Choisis l'app, l'expiration « Jamais », et coche ces autorisations :
   `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `read_insights`, `instagram_basic`, `instagram_content_publish`, `instagram_manage_insights` et, pour la pub, `ads_read`.
   Si une autorisation n'est pas proposée, ajoute dans le tableau de bord de l'app le cas d'utilisation qui la contient (« Gérer tout sur votre Page », « Gérer les messages et le contenu sur Instagram ») puis régénère le jeton.
   Meta affiche le jeton **une seule fois** : dis-lui de le copier, **sans le coller dans la conversation**.

## 3. Ranger le jeton dans le trousseau

Le jeton va dans le trousseau de l'ordinateur, jamais dans le vault.

- **Dans Claude Code** : donne-lui à taper dans la zone de message, avec le chemin absolu :
  ```
  ! uv run --script "<dossier de cette skill>/../../connecteurs/serveur.py" secret META_TOKEN
  ```
- **Dans Codex** : la même commande sans le `!`, dans un terminal.

Il colle le jeton quand on le lui demande ; rien ne s'affiche, c'est normal. Si le trousseau est indisponible, la commande le dit : il peut alors poser une variable d'environnement `META_TOKEN`.

S'il colle le jeton dans la conversation : ne l'écris nulle part, ne le réutilise pas, et conseille-lui de le révoquer (« Révoquer les tokens » sur l'utilisateur système) puis d'en générer un nouveau.

Ensuite, reprends « 1. Déjà branché ? », point 2 : la liste de ses Pages doit apparaître.

## 4. Conclure

En trois lignes au plus :
- ce que je sais faire maintenant : « montre mes comptes Meta », « les chiffres de ma Page », « prépare un post Instagram avec ces photos », ou `/aios:meta` (`$aios:meta` dans Codex) pour tout voir ; chaque publication te sera montrée et demandera ton accord ;
- les limites : Instagram ne sait pas programmer un post (je le publie à l'heure voulue, par une tâche programmée si tu veux), et un post Instagram se supprime dans l'application ;
- « Ferme puis rouvre l'app sur ce dossier si les outils réseaux n'apparaissent pas encore. »

Pour couper l'accès plus tard : « Révoquer les tokens » sur l'utilisateur système, puis `secret META_TOKEN --retirer` avec la même commande.

## Ce que tu ne fais jamais

- Demander le jeton dans la conversation, ou l'écrire dans le vault, un fichier, une note ou une commande.
- Publier ou supprimer quoi que ce soit pour essayer : l'essai se fait avec `reseaux.comptes`, en lecture.
- Changer un réglage de son compte Meta à sa place.
