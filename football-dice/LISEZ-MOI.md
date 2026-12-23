# Football Dice — kit d'impression

`Football_Dice_Kit_IMPRESSION.pdf` : kit A4 prêt à imprimer pour le jeu **Football Dice** (solo, 2 dés, 6 séquences, 90 minutes). Le système de calcul est inchangé, la lecture est simplifiée.

## Contenu (5 pages)

1. **Carte de référence** : formule du tir, déroulé en 5 étapes, résultats codés couleur (raté / repoussé / arrêtéd / but / spectaculaire), tables dé 1, malus défense, doubles, moral & forme, dernière séquence, les 6 séquences.
2. **Cartes à découper** : 4 cartes tactiques + 8 cartes clubs (ATQ / DÉF).
3. **Jetons à découper** : 12 jetons (moral / forme 0-5 et modificateurs actifs).
4. **Feuille de match simplifiée** : blocs domicile et extérieur, 6 lignes chacun, colonnes `Séquence | Tactique | Dé 1 | Dé 2 | Détail du calcul | Total | Résultat | Score`, score final.
5. **Mode d'emploi & impression** : conseils d'impression, tactique de l'adversaire au dé, exemple complet.

## Impression

- Format A4, échelle **100 % / taille réelle** (pas « ajuster »).
- Cartes et jetons : papier 160-200 g, plastification conseillée.
- Découper sur les pointillés ; il faut 2 dés à 6 faces, un crayon et les jetons.

## Régénérer ou modifier le PDF

```bash
pip install reportlab
python3 generer_football_dice.py
```

Le script réécrit `Football_Dice_Kit_IMPRESSION.pdf` à côté de lui. Les textes, couleurs et positions se règlent en haut du fichier (constantes et fonctions par page).
