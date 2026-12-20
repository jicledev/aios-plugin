# Schéma — fiche de feature

Fichier : `.aios/features/<slug>.md`, **dans le dépôt de code** (jamais dans le vault). `<slug>` : le nom de la feature en minuscules, mots séparés par des tirets, sans accents (`gerer-nouveaux-clients`).

Un seul fichier par feature : il sert de spec, de plan et de journal, et l'humain comme l'assistant le lisent. Une feature trop grosse pour un fichier (plus de huit critères de « fini », ou deux parties sans lien) se coupe en deux fiches.

L'en-tête YAML est **plat** (aucun objet imbriqué).

| Champ | Obligatoire | Valeurs |
|---|---|---|
| `type` | oui | `feature` |
| `statut` | oui | `cadree` \| `prete` \| `en-cours` \| `en-revue` \| `livree` \| `abandonnee` |
| `bloquee` | non | vide, ou la raison du blocage en une ligne |
| `branche` | non | `feat/<slug>`, rempli au lancement |
| `pr` | non | URL de la PR, remplie à la livraison |
| `creee` | oui | date `AAAA-MM-JJ` |
| `maj` | oui | date `AAAA-MM-JJ` de la dernière modification |

Un blocage n'est pas un statut : une feature `en-cours` peut être bloquée, puis repartir sans perdre son étape.

## Statuts

| Statut | Veut dire | Qui le pose |
|---|---|---|
| `cadree` | Besoin, public, hors périmètre et critères de « fini » écrits | `feature` (ou `concevoir`, pré-rempli) |
| `prete` | Plan validé par l'utilisateur | `feature` |
| `en-cours` | Une session code la feature sur sa branche | `coder` |
| `en-revue` | PR ouverte | `coder` |
| `livree` | PR fusionnée | `suivi-code` ou `etat-projet`, après accord |
| `abandonnee` | On n'y travaille plus ; la fiche reste pour mémoire | l'utilisateur |

## Corps

Sections, dans cet ordre :

- `## Besoin` : le problème à résoudre, en deux à quatre lignes.
- `## Pour qui` : qui s'en sert, et dans quelle situation.
- `## Hors périmètre` : ce que la feature ne fait pas, une puce par point.
- `## Fini quand` : deux à cinq critères observables, en cases à cocher. Une case est cochée seulement quand une preuve existe (test, capture, commande).
- `## Plan` : trois à douze tâches cochables, dans l'ordre. Chaque tâche nomme ses fichiers et le test qui prouve qu'elle marche : `- [ ] <n>. <tâche> — <fichiers> — test : <test>`.
- `## Journal` : une ligne datée par décision, blocage ou étape franchie, jamais un compte rendu de session. Une décision produit commence par « Décision produit : ».

Les sections `## Besoin` à `## Fini quand` sont écrites au cadrage, `## Plan` à la planification, `## Journal` tout au long.

## Où vit la fiche

- `cadree` et `prete` : sur la **branche principale** du dépôt. C'est le carnet de commandes, visible sans changer de branche.
- Dès le lancement : sur la branche **`feat/<slug>`**, mise à jour avec le code à chaque tâche. Elle revient sur la branche principale avec la fusion de la PR.
- Un commit qui **ne touche que `.aios/`** peut se faire sur la branche principale, en local, sans push. L'utilisateur accepte cette règle une fois, à l'installation du suivi. Le code ne va jamais sur la branche principale sans accord.
- Pour connaître l'état réel d'une feature : lire la fiche sur `feat/<slug>` si cette branche existe (en local ou sur `origin`), sinon sur la branche principale.

```bash
git -C "<code_local>" show "feat/<slug>:.aios/features/<slug>.md"
```

## Exemple

```markdown
---
type: feature
statut: en-cours
bloquee:
branche: feat/gerer-nouveaux-clients
pr:
creee: 2026-12-20
maj: 2026-12-22
---
# Gérer les nouveaux clients

## Besoin
Quand un prospect signe, le commercial doit le passer en client en un clic,
avec son contrat et son interlocuteur principal.

## Pour qui
Les commerciaux (3 personnes), sur ordinateur.

## Hors périmètre
- La facturation (feature séparée).
- L'import en masse depuis un tableur.

## Fini quand
- [x] Un prospect passe en client depuis sa fiche.
- [ ] Le contrat (PDF) est joint à la fiche client.
- [ ] La liste des clients se filtre par date de signature.

## Plan
- [x] 1. Ajouter le statut client au modèle — `src/models/contact.ts` — test : `contact.test.ts`
- [x] 2. Bouton « Passer en client » — `src/pages/prospect.tsx` — test : e2e `conversion`
- [ ] 3. Pièce jointe du contrat — `src/api/upload.ts` — test : `upload.test.ts`
- [ ] 4. Filtre par date de signature — `src/pages/clients.tsx` — test : e2e `filtre`

## Journal
- 2026-12-20 — Cadrée.
- 2026-12-21 — Plan validé, 4 tâches.
- 2026-12-22 — Décision produit : le contrat est obligatoire pour passer en client — parce que la compta en a besoin.
- 2026-12-22 — Les contrats vont dans le stockage Supabase, pas en base — parce que les PDF dépassent 5 Mo.
```
