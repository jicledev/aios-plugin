# Extension meta : Pages Facebook et comptes Instagram

Elle permet à l'AIOS de publier sur tes Pages Facebook et sur leurs comptes Instagram professionnels, et d'en lire les chiffres. Elle ne connaît aucun compte à l'avance : elle utilise ceux auxquels ton jeton Meta donne accès. Chacun branche donc ses propres comptes.

## Ce qu'elle sait faire

| Outil | Sensibilité | Ce qu'il fait |
|---|---|---|
| `reseaux_comptes` | lecture | Tes Pages, leurs comptes Instagram (abonnés, quota du jour) et tes comptes pub |
| `reseaux_lire` | lecture | Les derniers posts Facebook et Instagram d'une Page, et ses posts Facebook programmés |
| `reseaux_chiffres` | lecture | Abonnés, portée, vues, j'aime et partages des derniers posts |
| `reseaux_publier` | sensible | Post Facebook (texte, photos, lien), maintenant ou programmé ; post, carrousel ou story Instagram |
| `reseaux_supprimer` | sensible | Supprime un post Facebook publié ou programmé |

Les outils sensibles demandent ton accord à chaque fois dans Claude, et sont bloqués dans Codex.

Quand tu as plusieurs Pages, dis laquelle par son nom, ou par le @ de son Instagram.

## Brancher tes comptes (une seule fois)

Dans ton vault, dis « branche mes comptes Meta » : l'AIOS te guide pas à pas (création du jeton chez Meta, rangement dans le trousseau de ton ordinateur, essai). La marche à suivre est dans `skills/demarrer/options/meta.md`.

## Limites de l'API Meta

- Instagram ne sait pas programmer un post : publie à l'heure voulue, par exemple avec une tâche programmée.
- Instagram ne prend que des images en ligne : l'extension les dépose d'abord sur la Page, sans les publier.
- Pas de story Facebook, pas de sticker lien dans une story, pas de vidéo pour l'instant.
- Un post Instagram ne se supprime pas par l'API : fais-le dans l'application.
- 100 publications Instagram par 24 heures.
- Les posts programmés dans Meta Business Suite n'apparaissent pas dans `reseaux_lire` : seulement ceux de l'API.
