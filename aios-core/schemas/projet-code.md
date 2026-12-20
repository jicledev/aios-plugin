# Schéma — fiche technique d'un dépôt

Fichier : `.aios/projet.md`, à la racine du dépôt de code. Une page au plus. Elle complète la fiche projet du vault (`projet.md`), qui garde le pourquoi et le pour qui ; celle-ci garde le comment.

L'en-tête YAML est **plat**.

| Champ | Obligatoire | Valeurs |
|---|---|---|
| `type` | oui | `projet-code` |
| `fiche_vault` | non | chemin complet de la fiche projet du vault (propre à un ordinateur : indicatif) |
| `version_aios` | oui | version de l'AIOS qui a posé le suivi, ex. `0.11.0` |

Corps, dans cet ordre :

| Section | Contenu | Écrite par |
|---|---|---|
| `## Vision` | Trois lignes au plus, reprises de l'objectif de la fiche du vault | `lier-depot`, `concevoir` |
| `## Stack` | Langages, frameworks, base de données, hébergement | `lier-depot`, `concevoir` |
| `## Commandes` | Installer, lancer, tester, linter, construire : une ligne chacune | `lier-depot`, la feature Socle |
| `## Conventions` | Nommage des branches, style de commit, règles du dépôt | `lier-depot` |
| `## Architecture` | Grands composants et ce qui parle à quoi ; données principales (cinq à dix entités et leurs liens) | `concevoir` |
| `## Design` | Écrans principaux et style visuel en quelques mots | `concevoir` |
| `## Feuille de route` | Les features dans l'ordre, par lot (`### Première version`, `### Ensuite`), une ligne chacune, avec un lien vers leur fiche quand elle existe | `concevoir`, `feature` |
| `## Décisions techniques` | Une ligne datée par décision : `- AAAA-MM-JJ — <décision> — parce que <raison>` | `coder` |

Une section sans contenu reste vide plutôt que d'être inventée. La feuille de route donne l'ordre et les lots, **jamais les statuts** : ils ne vivent que dans les fiches de feature (`feature.md`).

Le `CLAUDE.md` du dépôt porte la ligne `Suivi : .aios/ (voir .aios/projet.md)`, à côté de la ligne `Contexte produit : <fiche>` posée par `lier-depot`.

## Exemple

```markdown
---
type: projet-code
fiche_vault: /Users/exemple/aios-vault/10-projets/crm/README.md
version_aios: 0.11.0
---
# CRM — fiche technique

## Vision
Un CRM simple pour une équipe commerciale de trois personnes : suivre les prospects
jusqu'à la signature, puis les clients.

## Stack
Next.js, Supabase (Postgres, stockage, authentification), hébergé sur Vercel.

## Commandes
- Installer : `npm install`
- Lancer : `npm run dev`
- Tester : `npm test`
- Linter : `npm run lint`

## Conventions
Branches `feat/<slug>` et `fix/<slug>` ; commits courts au présent.

## Architecture
- Pages Next.js → routes API → Supabase.
- Données : Contact (prospect ou client), Entreprise, Contrat, Relance, Utilisateur.

## Design
Trois écrans : liste des contacts, fiche contact, tableau de bord. Sobre, clair, une couleur d'accent.

## Feuille de route
### Première version
- [Socle](features/socle.md)
- [Fiche prospect](features/fiche-prospect.md)
- [Gérer les nouveaux clients](features/gerer-nouveaux-clients.md)
### Ensuite
- Relances automatiques
- Export comptable

## Décisions techniques
- 2026-12-22 — Contrats dans le stockage Supabase — parce que les PDF dépassent 5 Mo.
```
