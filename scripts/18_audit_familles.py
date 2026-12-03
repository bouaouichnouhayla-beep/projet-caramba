# 18_audit_familles.py
# Phase 4 - Audit de l'enrichissement n7 : familles de bonbons (references/familles.csv, 2e camarade).
# Lecture seule.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
pd.set_option("display.width", 220)
pd.set_option("display.max_colwidth", 70)


def lire(chemin):
    return pd.read_csv(chemin, sep=";", encoding="utf-8-sig", dtype=str)


fam = lire(RACINE / "references" / "familles.csv")
produits = lire(RACINE / "data_v2" / "d_type_bonbon.csv")
ventes = lire(RACINE / "data_v2" / "f_vente_bonbon.csv")

print("1. Structure")
print(f"   Lignes : {len(fam)} | colonnes : {list(fam.columns)}")
print(f"   Doublons de produit : {fam['nom'].duplicated().sum()}")
print(f"   Valeurs manquantes : {fam.isna().sum()[fam.isna().sum() > 0].to_dict() or 'aucune'}")

print("\n2. Correspondance des libelles avec la dimension produit (d_type_bonbon)")
print(f"   Produits sans famille       : {sorted(set(produits['nom']) - set(fam['nom'])) or 'aucun'}")
print(f"   Familles sans produit connu : {sorted(set(fam['nom']) - set(produits['nom'])) or 'aucun'}")
print(f"   Produits des ventes absents : {sorted(set(ventes['nom']) - set(fam['nom'])) or 'aucun'}")

print("\n3. Repartition des familles")
print(fam.groupby("famille")["nom"].apply(lambda x: ", ".join(x)).to_string())
print(f"\n   Classes avec certitude : {(fam['famille'] != 'À confirmer').sum()} | 'À confirmer' : {(fam['famille'] == 'À confirmer').sum()}")

print("\n4. Justifications et sources")
fam["type_source"] = fam["source"].map(lambda s: "Web" if str(s).startswith("http") else "Fichier du TP")
print(fam[["nom", "famille", "type_source", "justification"]].to_string(index=False))
print("\n   Sources distinctes :")
for src, grp in fam.groupby("source")["nom"]:
    print(f"   - {src}  ->  {', '.join(grp)}")