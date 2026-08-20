# Projet LoL-Coach

## Objectif
Application qui analyse mes parties de League of Legends après coup (post-game),
pas en direct, pour identifier mes erreurs récurrentes.

## Source de données
API officielle Riot Games (Match-V5)

## Statistiques suivies

### Early game (0-15 min)
- Or à 10 et 15 minutes
- CS à 10 minutes
- Morts avant 10 minutes
- Écart de CS avec l'adversaire direct
- Premier sang

### Combats et impact
- KDA
- Dégâts infligés aux champions
- Dégâts reçus
- % des dégâts d'équipe
- Kill participation

### Vision
- Vision score total
- Wards posées / détruites
- Temps de vision de contrôle active

### Objectifs
- Tourelles détruites
- Participation dragons/Barons
- Dégâts aux structures

### Économie et farm
- CS par minute (partie entière)
- Or par minute
- Temps sans farm actif

### Survie
- Temps mort total
- Morts évitables (approximation : morts solo loin de l'équipe)

### Macro
- Temps dans la jungle adverse
- Écart kills/morts par phase (early/mid/late)

## Affichage
Deux niveaux :
1. Résumé : 4-5 stats qui s'écartent le plus de mes moyennes personnelles
2. Détail : toutes les stats, organisées par catégorie

## Fonctionnement
Comparaison de chaque partie à mes propres moyennes passées.
Prévu plus tard : comparaison à la moyenne du rang.

## État d'avancement
(à mettre à jour au fil des sessions)