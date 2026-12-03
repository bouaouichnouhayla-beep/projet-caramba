# 02_audit_ventes.py
# Phase 2 - Audit : verifie que la V1 conserve toutes les ventes du professeur a l'identique
# et que les ventes simulees sont clairement identifiees. Lecture seule.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
ORIG = RACINE / "data_originales"
V1 = RACINE / "data_v1"


def lire(chemin):
    return pd.read_csv(chemin, sep=";", encoding="utf-8-sig", dtype=str)


orig = lire(ORIG / "f_vente_bonbon.csv")
v1 = lire(V1 / "f_vente_bonbon.csv")
periode = lire(V1 / "d_periode.csv")

print("1. Repartition des ventes V1 selon la colonne 'source'")
print(v1["source"].value_counts().to_string(), "\n")

print("2. Nombre de ventes par annee et par source (V1)")
v1["annee"] = v1["date_mois"].str[:4]
print(pd.crosstab(v1["annee"], v1["source"]).to_string(), "\n")

print("3. Doublons d'identifiant")
print(f"   original : {orig['id_vente'].duplicated().sum()}")
print(f"   V1       : {v1['id_vente'].duplicated().sum()}\n")

print("4. Ventes du professeur absentes de la V1")
absentes = orig[~orig["id_vente"].isin(v1["id_vente"])]
print(f"   {len(absentes)} vente(s) absente(s)\n")

print("5. Comparaison valeur par valeur des ventes communes")
# On traduit 'mois' (janv-00) en 'date_mois' grace a d_periode pour pouvoir comparer
orig = orig.merge(periode[["mois", "date_mois"]], on="mois", how="left")
print(f"   mois originaux sans correspondance dans d_periode : {orig['date_mois'].isna().sum()}")
comp = orig.merge(v1, on="id_vente", suffixes=("_orig", "_v1"))
print(f"   ventes comparees : {len(comp)}")
for col in ["nombre", "poids", "CA", "nom", "nom_site", "date_mois"]:
    diff = (comp[col + "_orig"] != comp[col + "_v1"]).sum()
    print(f"   {col:10s} : {diff} difference(s)")

print("\n6. Les ventes marquees ORIGINE sont-elles exactement celles du professeur ?")
ids_origine = set(v1.loc[v1["source"] == "ORIGINE", "id_vente"])
print(f"   {ids_origine == set(orig['id_vente'])}")
