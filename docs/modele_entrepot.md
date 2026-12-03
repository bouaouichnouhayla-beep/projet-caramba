# Modele de l'entrepot Caramba V2

Type : constellation en flocon. 2 tables de faits partagent les dimensions Magasin et Temps ;
les hierarchies sont normalisees dans des tables h_ (structure initiale conservee).
Perimetre : V1 corrigee (decision D22).
Validation : tests/test_integrite_v2.py -> 29/29 tests reussis.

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
```

## Tables de faits

| Table | Grain | Cle primaire | Cles etrangeres | Mesures | Lignes |
|---|---|---|---|---|---|
| f_vente_bonbon | ligne de vente | id_vente | nom, nom_site, date_mois | nombre, poids, CA (additives) | 5 580 |
| f_objectif_ca | magasin x annee | (nom_site, annee) | nom_site, annee | objectif_ca (additive) | 140 |

Attributs de qualite et de tracabilite dans f_vente_bonbon (dimensions degenerees) :
source, qualite, motif_anomalie, scenario_simulation, modele_simulation.

## Dimensions et hierarchies

| Axe | Hierarchie (du plus fin au plus agrege) | Tables |
|---|---|---|
| Temps | Mois -> Trimestre -> Annee (+ saison, temps_fort) | d_periode -> h_trimestriel -> h_annee |
| Produit | Produit (pas de hierarchie) | d_type_bonbon |
| Geographie | Magasin -> Ville -> Departement -> Region | d_magasin -> d_ville_mag -> h_dpt_mag |
| Type de magasin | Magasin -> Type | d_magasin -> h_type_mag |

Dimensions conformes : d_magasin (ventes, objectifs) et h_annee (objectifs, et ventes via d_periode).

## Regles d'utilisation

1. Ne jamais joindre directement les deux tables de faits : agreger les ventes au grain magasin x annee,
   puis rapprocher des objectifs (drill-across).
2. Analyses historiques : source = 'ORIGINE' et qualite = 'OK'.
3. Population (non additive) : toujours au grain de la ville.

## Points a decider en phase 7 (Oracle)
- Cles naturelles (noms) ou cles de substitution numeriques.
- Types Oracle de chaque colonne (VARCHAR2, NUMBER, DATE pour date_mois).
- Repartition HOLAP : donnees detaillees (relationnel) et agregats (vues materialisees).