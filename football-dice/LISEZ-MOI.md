# Football Dice — kit d'impression

`Football_Dice_Kit_IMPRESSION.pdf` : kit A4 prêt à imprimer pour le jeu **Football Dice** (solo, 2 dés, 6 séquences, 90 minutes). Le système de calcul est inchangé, la lecture et le design ont été refondus.

## Contenu (6 pages)

1. **Carte de référence** : formule du tir, déroulé en 5 étapes, résultats codés couleur, tables dé 1, malus défense, doubles, séquences et dernière séquence.
2. **Cartes tactiques** : 4 grandes cartes à découper, une par séquence.
3. **Cartes clubs** : 8 cartes avec badge, profil ATQ / DÉF et code couleur.
4. **Jetons de jeu** : 12 jetons style poker pour le moral / forme et les modificateurs actifs.
5. **Feuille de match** : blocs domicile et extérieur, 6 lignes chacun, colonnes `Séquence | Tactique | Dé 1 | Dé 2 | Détail du calcul | Total | Résultat | Score`, score final et légende des totaux.
6. **Mode d'emploi & impression** : contenu, conseils, tactique de l'adversaire et exemple complet.

## Design

Charte graphique verte et or, typographie **Montserrat**, icônes vectorielles, cartes avec repères de découpe et jetons style poker. Les polices Montserrat sont incluses dans `assets/fonts/` avec leur licence SIL OFL (`OFL.txt`).

## Impression

- Format A4, échelle **100 % / taille réelle** (pas « ajuster »).
- Cartes et jetons : papier 160-200 g, plastification conseillée.
- Découper sur les pointillés ; il faut 2 dés à 6 faces, un crayon et les jetons.

## Régénérer ou modifier le PDF

```bash
pip install reportlab
python3 generer_football_dice.py
```

Le script réécrit `Football_Dice_Kit_IMPRESSION.pdf` à côté de lui. Les couleurs, polices et positions se règlent en haut du fichier ; chaque page a sa propre fonction.
