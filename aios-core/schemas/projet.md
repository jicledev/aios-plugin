# Schéma — fiche projet

Fichier : `10-projets/<nom-du-projet>/README.md`. Un projet a une fin (date ou livrable).

L'en-tête YAML est **plat** (aucun objet imbriqué) pour rester lisible dans les « Propriétés » d'Obsidian. Il est le contrat lu par les skills et, plus tard, par l'application.

| Champ | Obligatoire | Valeurs |
|---|---|---|
| `type` | oui | `projet` |
| `statut` | oui | `idee` \| `actif` \| `en-pause` \| `termine` \| `abandonne` |
| `echeance` | non | date `AAAA-MM-JJ` |
| `domaine` | non | nom d'un dossier de `20-domaines/` |
| `code_repo` | non | URL du dépôt GitHub |
| `code_local` | non | chemin local du dépôt de code |
| `code_stack` | non | liste, ex. `[react-native, supabase]` |
| `code_suivi` | non | méthode de suivi du dépôt : `aios` \| `bmad` \| `speckit` \| `superpowers` \| `github` \| `aucun` (posé par `lier-depot`) |
| `notion` | non | URL Notion, si le projet utilise Notion |

Corps : sections `## Objectif`, `## Prochaines actions`, `## Features` (seulement s'il y a un dépôt de code suivi), `## Décisions` (une ligne datée par décision, avec sa raison quand elle est connue : `- AAAA-MM-JJ — <décision> — parce que <raison>`), `## Notes`.

`## Features` est un **miroir** des fiches de feature du dépôt (`feature.md`) : une ligne par feature, réécrite en entier par l'AIOS (`feature`, `coder`, `etat-projet`, `suivi-code`), jamais éditée à la main. Le brief la lit sans ouvrir le dépôt. Ordre : bloquées et en revue, puis en cours, puis prêtes et cadrées ; les livrées tiennent sur une dernière ligne ; les abandonnées n'apparaissent pas.

```markdown
## Features
<!-- Miroir de .aios/features/ dans le dépôt, mis à jour par l'AIOS. Ne pas éditer à la main. -->
- Export comptable — bloquée : accès à l'API du cabinet — maj 2026-12-19
- Relances automatiques — en revue — PR à relire : https://github.com/exemple/crm/pull/12
- Gérer les nouveaux clients — en cours, 2/4 tâches — maj 2026-12-22
- Tableau de bord — prête
- Facturation — cadrée
Livrées : Socle (2026-12-10), Fiche prospect (2026-12-15)
```

## Exemple

```markdown
---
type: projet
statut: actif
echeance: 2027-03-01
domaine: produits
code_repo: https://github.com/exemple/mon-app
code_local: C:\Users\exemple\Projets\mon-app
code_stack: [react-native, supabase]
code_suivi: aios
---
# Lancement de mon app

## Objectif
Publier la v1 sur les stores avant mars.

## Prochaines actions
- [ ] Finir l'écran d'inscription
- [ ] Préparer la page de vente

## Décisions
- 2026-11-13 — Lancement d'abord sur Android uniquement — parce que le budget ne couvre qu'une plateforme.

## Notes
Lié à [[produits]].
```
