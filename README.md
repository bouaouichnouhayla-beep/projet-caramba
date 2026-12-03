# Projet Caramba - Entrepot de donnees, HOLAP et Power BI

Projet de Master 2 SISE (Universite Lumiere Lyon 2) : conception, enrichissement et exploitation
d'un entrepot de donnees pour Caramba, entreprise de vente de bonbons (Oracle, HOLAP, Power BI).
Projet realise en groupe de quatre etudiants.

## Etat d'avancement

| Phase | Statut |
|---|---|
| 1. Organisation et inventaire | Termine |
| 2-3. Audit et corrections de la V1 | Termine (D1 a D12) |
| 4. Familles et campagnes | Termine (D13 a D16) |
| 5. Classification ABC et cout total | Termine (D17 a D21) |
| 6. Validation de la V2 et modelisation | Termine (39/39 tests, docs/modele_entrepot.md) |
| 7. Oracle et HOLAP | A faire |
| 8-10. Power BI, documentation, soutenance | A faire |

## Organisation du depot

| Dossier | Contenu | Regle |
|---|---|---|
| data_originales/ | 9 fichiers CSV fournis par le professeur | Jamais modifies (reference de controle) |
| data_v1/ | 10 fichiers enrichis par le 1er camarade | Jamais modifies |
| data_v2/ | Version finale (dimensions, hierarchies, 4 tables de faits) | Produite uniquement par les scripts |
| references/ | Referentiels externes : familles et campagnes (2e camarade), INSEE, taux de marque | Sources documentees |
| scripts/ | Audits (lecture seule) et transformations, numerotes | Rejouables |
| docs/ | Journal des modifications et documents des camarades | |
| sql/, powerbi/, tests/ | Phases suivantes | |

## Les 9 enrichissements de data_v2

| N | Enrichissement | Table |
|---|---|---|
| 1 | Saisons et temps forts commerciaux | d_periode |
| 2 | Cycle de vie observe des magasins | d_magasin |
| 3 | Objectifs annuels de CA (hypothese : CA N-1 + 3 %) | f_objectif_ca |
| 4 | Population des agglomerations (INSEE 2019) | d_ville_mag |
| 5 | Ventes 2015 simulees (scenario, separees de l'historique) | f_vente_bonbon |
| 6 | Campagnes publicitaires documentees | f_campagne |
| 7 | Familles de bonbons | d_type_bonbon |
| 8 | Classification ABC annuelle | f_abc_produit_annee |
| 9 | Cout total et marge brute (estimation INSEE) | f_vente_bonbon |

## Reproduire data_v2

Prerequis : Python 3.12, pandas, openpyxl, python-calamine.

    pip install pandas openpyxl python-calamine
    python scripts/executer_chaine.py

La chaine relance les 12 scripts de transformation dans l'ordre
(00, 05, 07, 09, 12, 13, 15, 17, 19, 21, 22, 24) et verifie que les fichiers produits
sont identiques (empreinte MD5).

## Regles d'analyse importantes

- Historique = ventes 2000-2014 (source = ORIGINE). L'annee 2015 est entierement simulee.
- 8 ventes de 2007 sont signalees en anomalie : filtrer sur qualite = 'OK'.
- Cout et marge sont des ESTIMATIONS (taux de marge commerciale INSEE par type de commerce).
- Le taux de marque et la population ne s'additionnent pas : ils se recalculent au bon grain.

Toutes les decisions (D1 a D21), leurs justifications et leurs limites sont dans
docs/journal_modifications.md.