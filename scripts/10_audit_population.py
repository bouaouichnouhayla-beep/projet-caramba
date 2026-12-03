# 10_audit_population.py
# Phase 2 - Audit de l'enrichissement n4 : population des agglomerations (d_ville_mag).
# Lecture seule.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
pd.set_option("display.width", 200)


def lire(dossier, nom):
    return pd.read_csv(RACINE / dossier / nom, sep=";", encoding="utf-8-sig", dtype=str)


ville_o = lire("data_originales", "d_ville_mag.csv")
ville = lire("data_v2", "d_ville_mag.csv")
mag = lire("data_v2", "d_magasin.csv")
dpt = lire("data_v2", "h_dpt_mag.csv")

print("1. Contenu complet de d_ville_mag (V2)")
print(ville.to_string(index=False))

print("\n2. Colonnes d'origine modifiees ?")
m = ville_o.merge(ville, on="ville", suffixes=("_o", "_v2"))
print(f"   Villes communes : {len(m)}/{len(ville_o)} | departement modifie : "
      f"{(m['departement_o'] != m['departement_v2']).sum()}")

print("\n3. Hierarchie ville -> departement -> region")
print(f"   Villes des magasins absentes de d_ville_mag : {sorted(set(mag['ville']) - set(ville['ville'])) or 'aucune'}")
print(f"   Villes sans aucun magasin                   : {sorted(set(ville['ville']) - set(mag['ville'])) or 'aucune'}")
print(f"   Departements absents de h_dpt_mag           : {sorted(set(ville['departement']) - set(dpt['departement'])) or 'aucun'}")

print("\n4. Qualite des valeurs de population")
pop = pd.to_numeric(ville["population"], errors="coerce")
print(f"   Valeurs non numeriques ou vides : {pop.isna().sum()}")
print(f"   Annees de reference : {ville['annee_population'].value_counts().to_dict()}")
print(f"   Population totale des 9 agglomerations : {int(pop.sum()):,}".replace(",", " "))

print("\n5. Nombre de magasins par ville (utile pour le CA par habitant)")
print(mag.groupby("ville")["nom_site"].agg(["count", list]).to_string())