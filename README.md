# Projet Caramba - Entrepot de donnees, HOLAP et tableaux de bord

Projet de Master 2 SISE (Universite Lumiere Lyon 2) : conception, enrichissement et exploitation
d'un entrepot de donnees pour Caramba, entreprise de vente de bonbons (Oracle, HOLAP, tableaux de bord).
Projet realise en groupe de quatre etudiants.

## Etat d'avancement

| Phase | Statut |
|---|---|
| 1. Organisation et inventaire | Termine |
| 2-3. Audit et corrections de la V1 | Termine (D1 a D12) |
| Perimetre final : V1 corrigee | Decide (D22) |
| 6. Validation de la V2 et modelisation | Termine (29/29 tests, docs/modele_entrepot.md) |
| 7. Oracle et HOLAP | A faire |
| 8-10. Tableaux de bord, documentation, soutenance | A faire |

## Organisation du depot

| Dossier | Contenu | Regle |
|---|---|---|
| data_originales/ | 9 fichiers CSV initiaux | Jamais modifies (reference de controle) |
| data_v1/ | 10 fichiers de la version V1 (premier enrichissement) | Jamais modifies |
| data_v2/ | Version finale : V1 corrigee (10 tables, 2 tables de faits) | Produite uniquement par les scripts |
| references/ | Fichiers INSEE et referentiels externes | Sources documentees |
| scripts/ | Audits (lecture seule) et transformations, numerotes | Rejouables |
| tests/ | Tests d'integrite de data_v2 | Lecture seule |
| docs/ | Journal des decisions, modele de l'entrepot, documents de reference | |

## Les 5 enrichissements de data_v2 (V1 corrigee)

| N | Enrichissement | Table |
|---|---|---|
| 1 | Saisons et temps forts commerciaux | d_periode |
| 2 | Cycle de vie observe des magasins | d_magasin |
| 3 | Objectifs annuels de CA (hypothese : CA N-1 + 3 %) | f_objectif_ca |
| 4 | Population des agglomerations (INSEE 2019) | d_ville_mag |
| 5 | Ventes 2015 simulees (scenario, separees de l'historique) | f_vente_bonbon |

Hors perimetre (decision D22) : familles, campagnes, classification ABC, cout et marge.
Leurs scripts (18 a 24) restent dans scripts/ mais ne sont plus executes.

## Reproduire data_v2

Prerequis : Python 3.12, pandas, openpyxl, python-calamine.

    pip install pandas openpyxl python-calamine
    python scripts/executer_chaine.py
    python tests/test_integrite_v2.py

La chaine relance les 8 scripts de transformation dans l'ordre (00, 05, 07, 09, 12, 13, 15, 17)
et verifie que les fichiers produits sont identiques (empreinte MD5).

## Regles d'analyse importantes

- Historique = ventes 2000-2014 (source = ORIGINE). L'annee 2015 est entierement simulee.
- 8 ventes de 2007 sont signalees en anomalie : filtrer sur qualite = 'OK'.
- Ne jamais joindre directement les ventes et les objectifs : agreger d'abord au grain magasin x annee.
- La population ne s'additionne pas : elle se calcule au grain de la ville.

Toutes les decisions, leurs justifications et leurs limites sont dans docs/journal_modifications.md.