# Modele de l'entrepot Caramba V2

Type : constellation en flocon. 4 tables de faits partagent des dimensions conformes ;
les hierarchies sont normalisees dans des tables h_ (flocon, structure du professeur conservee).
Validation : tests/test_integrite_v2.py -> 39/39 tests reussis.

## Schema

```mermaid
erDiagram
  h_annee ||--o{ h_trimestriel : contient
  h_trimestriel ||--o{ d_periode : contient
  h_dpt_mag ||--o{ d_ville_mag : contient
  d_ville_mag ||--o{ d_magasin : localise
  h_type_mag ||--o{ d_magasin : type
  d_type_bonbon ||--o{ f_vente_bonbon : produit
  d_magasin ||--o{ f_vente_bonbon : magasin
  d_periode ||--o{ f_vente_bonbon : mois
  d_magasin ||--o{ f_objectif_ca : magasin
  h_annee ||--o{ f_objectif_ca : annee
  d_type_bonbon ||--o{ f_campagne : produit
  d_periode ||--o{ f_campagne : mois
  d_type_bonbon ||--o{ f_abc_produit_annee : produit
  h_annee ||--o{ f_abc_produit_annee : annee
```

## Tables de faits

| Table | Grain | Cle primaire | Cles etrangeres | Mesures | Lignes |
|---|---|---|---|---|---|
| f_vente_bonbon | ligne de vente | id_vente | nom, nom_site, date_mois | nombre, poids, CA, cout_total, marge_brute (additives) ; taux_marque_pct, cout_unitaire (non additives) | 5 580 |
| f_objectif_ca | magasin x annee | (nom_site, annee) | nom_site, annee | objectif_ca (additive) | 140 |
| f_campagne | produit x mois | (nom, date_mois) | nom, date_mois | aucune (faits sans mesure) | 6 |
| f_abc_produit_annee | produit x annee | (nom, annee) | nom, annee | CA (additive) ; parts et classe_abc (non additives) | 135 |

Attributs de qualite et de tracabilite dans f_vente_bonbon (dimensions degenerees) :
source, qualite, motif_anomalie, scenario_simulation, modele_simulation, methode_cout.

## Dimensions et hierarchies

| Axe | Hierarchie (du plus fin au plus agrege) | Tables |
|---|---|---|
| Temps | Mois -> Trimestre -> Annee (+ saison, temps_fort) | d_periode -> h_trimestriel -> h_annee |
| Produit | Produit -> Famille | d_type_bonbon |
| Geographie | Magasin -> Ville -> Departement -> Region | d_magasin -> d_ville_mag -> h_dpt_mag |
| Type de magasin | Magasin -> Type | d_magasin -> h_type_mag |

Dimensions conformes : d_type_bonbon (ventes, campagnes, ABC), d_magasin (ventes, objectifs),
h_annee (objectifs, ABC, et ventes via d_periode).

## Regles d'utilisation

1. Ne jamais joindre directement deux tables de faits : agreger chacune au grain commun,
   puis rapprocher par la dimension partagee (drill-across).
2. Analyses historiques : source = 'ORIGINE' et qualite = 'OK'.
3. Mesures non additives (taux de marque, parts ABC, population) : toujours recalculer
   a partir des totaux, jamais additionner ni moyenner les pourcentages.
4. Cout et marge sont des estimations (methode_cout).

## Points a decider en phase 7 (Oracle)
- Cles naturelles (noms) ou cles de substitution numeriques.
- Types Oracle de chaque colonne (VARCHAR2, NUMBER, DATE pour date_mois).
- Repartition HOLAP : donnees detaillees (ROLAP) et agregats (vues materialisees).