# Résolution des capacités

*Généré par outils/construire.py depuis aios-core/connecteurs/ : ne pas modifier à la main.*

Une recette demande une **capacité** ; ce fichier dit quels outils la rendent. Prends le premier outil présent parmi tes outils, dans l'ordre donné (connecteur de l'appli, puis extension AIOS). Le nom complet d'un outil est son préfixe de moteur suivi du nom d'outil ; les extensions AIOS sont servies par le serveur `aios` (préfixe « AIOS (extensions) »), dont l'outil `capacites` dit ce qui est disponible, y compris les extensions du vault. Un connecteur du même service installé sous un autre nom convient aussi : reconnais-le au nom d'outil, après le dernier `__`. Les capacités `modification` et `sensible` demandent l'accord de l'utilisateur dans Claude et sont bloquées dans Codex.

## Préfixes par service

- **AIOS (extensions)** : Claude `mcp__plugin_aios_aios__`; Codex `mcp__aios__`
- **Gmail** : Claude `mcp__claude_ai_Gmail__`; Codex `mcp__codex_apps__gmail__`
- **Google Agenda** : Claude `mcp__claude_ai_Google_Calendar__`; Codex `mcp__codex_apps__google_calendar__`
- **Notion** : Claude `mcp__claude_ai_Notion__`; Codex `mcp__codex_apps__notion__`

## Capacités

- **agenda.lire** (lecture) — Lister, chercher ou lire des événements et des agendas ; proposer un créneau.
  Google Agenda : `list_calendars`, `list_events`, `search_events`, `get_event`, `suggest_time` ; sinon `agenda_lire` si une extension du vault la fournit.
- **agenda.creer** (sensible) — Créer un événement (il s'affiche aussitôt et invite ses participants).
  Google Agenda : `create_event` ; sinon `agenda_creer` si une extension du vault la fournit.
- **agenda.modifier** (modification) — Modifier un événement existant.
  Google Agenda : `update_event` ; sinon `agenda_modifier` si une extension du vault la fournit.
- **agenda.repondre** (sensible) — Accepter ou refuser une invitation (l'organisateur est prévenu).
  Google Agenda : `respond_to_event` ; sinon `agenda_repondre` si une extension du vault la fournit.
- **agenda.supprimer** (sensible) — Supprimer un événement.
  Google Agenda : `delete_event` ; sinon `agenda_supprimer` si une extension du vault la fournit.
- **mail.lire** (lecture) — Chercher, lister ou lire des messages, des fils et des libellés.
  Gmail : `search_threads`, `get_thread`, `get_message`, `list_labels`, `download_gmail_attachment` ; sinon `mail_lire` si une extension du vault la fournit.
- **mail.brouillon** (creation) — Créer, modifier ou lister un brouillon (rien ne part).
  Gmail : `list_drafts`, `get_draft`, `create_draft`, `update_draft` ; sinon `mail_brouillon` si une extension du vault la fournit.
- **mail.classer** (creation) — Poser ou retirer un libellé, marquer comme spam (réversible, invisible pour les autres).
  Gmail : `label_message`, `unlabel_message`, `label_thread`, `unlabel_thread`, `create_label`, `mark_message_spam`, `unmark_message_spam`, `mark_thread_spam`, `unmark_thread_spam` ; sinon `mail_classer` si une extension du vault la fournit.
- **mail.envoyer** (sensible) — Envoyer, répondre, transférer (le message part).
  Gmail : `send_message`, `send_email`, `reply`, `forward` ; sinon `mail_envoyer` si une extension du vault la fournit.
- **mail.supprimer** (sensible) — Mettre à la corbeille ou supprimer un message ou un brouillon.
  Gmail : `trash_message`, `trash_thread`, `delete_draft` ; sinon `mail_supprimer` si une extension du vault la fournit.
- **notes.lire** (lecture) — Chercher ou lire des pages, des bases, des commentaires.
  Notion : `notion-search`, `notion-fetch`, `notion-get-comments`, `notion-get-users`, `notion-get-teams`, `notion-query-data-sources`, `notion-list-pages` ; sinon `notes_lire` si une extension du vault la fournit.
- **notes.creer** (creation) — Créer une page, une base, un commentaire, ou dupliquer une page.
  Notion : `notion-create-pages`, `notion-create-database`, `notion-create-comment`, `notion-duplicate-page` ; sinon `notes_creer` si une extension du vault la fournit.
- **notes.modifier** (modification) — Modifier, déplacer ou renommer ce qui existe.
  Notion : `notion-update-page`, `notion-update-data-source`, `notion-move-pages` ; sinon `notes_modifier` si une extension du vault la fournit.
- **notes.supprimer** (sensible) — Supprimer ou mettre à la corbeille.
  Notion : `notion-delete-pages` ; sinon `notes_supprimer` si une extension du vault la fournit.
- **docs.lire** (lecture) — Lire un document (PDF, Word…) en texte.
  extension AIOS drive-local : `docs_lire`.
- **docs.lister** (lecture) — Lister les documents en attente de lecture (boîte a-lire du Drive).
  extension AIOS drive-local : `docs_lister`.
- **docs.infos** (lecture) — Format, nombre de pages et présence de texte d'un document.
  extension AIOS drive-local : `docs_infos`.
- **reseaux.comptes** (lecture) — Lister les Pages, les comptes Instagram et les comptes pub accessibles.
  extension AIOS meta : `reseaux_comptes`.
- **reseaux.lire** (lecture) — Lire les derniers posts et les posts programmés d'un compte.
  extension AIOS meta : `reseaux_lire`.
- **reseaux.chiffres** (lecture) — Abonnés et chiffres des derniers posts (portée, vues, j'aime).
  extension AIOS meta : `reseaux_chiffres`.
- **reseaux.publier** (sensible) — Publier ou programmer un post ou une story (visible de tous).
  extension AIOS meta : `reseaux_publier`.
- **reseaux.supprimer** (sensible) — Supprimer un post publié ou programmé.
  extension AIOS meta : `reseaux_supprimer`.

## Capacités citées par les commandes de l'AIOS

- `brief` : agenda.lire
- `importer` : notes.lire
- `meta` : reseaux.comptes, reseaux.lire, reseaux.chiffres, reseaux.publier, reseaux.supprimer
