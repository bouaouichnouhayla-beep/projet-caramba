# 03_audit_hierarchie_temps.py
# Phase 2 - Audit : coherence de la hierarchie Mois -> Trimestre -> Annee
# dans les fichiers du professeur et dans la V1. Lecture seule.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent


def lire(dossier, nom):
    return pd.read_csv(RACINE / dossier / nom, sep=";", encoding="utf-8-sig", dtype=str)


for dossier in ["data_originales", "data_v1"]:
    print("=" * 60)
    print(dossier)
    print("=" * 60)
    per = lire(dossier, "d_periode.csv")
    tri = lire(dossier, "h_trimestriel.csv")
    ann = lire(dossier, "h_annee.csv")

    mois_orphelins = sorted(set(per["trimestre"]) - set(tri["trimestre"]))
    tri_orphelins = sorted(set(tri["annee"]) - set(ann["annee"]))
    print(f"  Trimestres utilises par d_periode mais absents de h_trimestriel : {mois_orphelins or 'aucun'}")
    print(f"  Annees utilisees par h_trimestriel mais absentes de h_annee      : {tri_orphelins or 'aucune'}")
    print(f"  Doublons : mois={per['mois'].duplicated().sum()}, "
          f"trimestre={tri['trimestre'].duplicated().sum()}, annee={ann['annee'].duplicated().sum()}")
    print(f"  Annees presentes : {ann['annee'].min()} -> {ann['annee'].max()} ({len(ann)} annees)")

# Comparaison original / V1
print("=" * 60)
print("Ce que la V1 a ajoute")
print("=" * 60)
for nom, cle in [("h_trimestriel.csv", "trimestre"), ("h_annee.csv", "annee")]:
    o, v = lire("data_originales", nom), lire("data_v1", nom)
    print(f"  {nom} : ajouts = {sorted(set(v[cle]) - set(o[cle]))}, "
          f"retraits = {sorted(set(o[cle]) - set(v[cle])) or 'aucun'}")

# Le rattachement mois -> trimestre a-t-il change ?
o, v = lire("data_originales", "d_periode.csv"), lire("data_v1", "d_periode.csv")
m = o.merge(v[["mois", "trimestre"]], on="mois", suffixes=("_orig", "_v1"))
print(f"  d_periode : mois dont le trimestre a change = {(m['trimestre_orig'] != m['trimestre_v1']).sum()}")

# La nouvelle colonne date_mois est-elle coherente avec le mois et le trimestre ?
annee_mois = "20" + v["mois"].str[-2:]
annee_date = v["date_mois"].str[:4]
annee_tri = "20" + v["trimestre"].str[-2:]
mois_date = v["date_mois"].str[5:7].astype(int)
num_tri_attendu = (mois_date - 1) // 3 + 1
num_tri = v["trimestre"].str[0].astype(int)
print(f"  date_mois incoherente avec 'mois' (annee)     : {(annee_mois != annee_date).sum()}")
print(f"  date_mois incoherente avec 'trimestre' (annee): {(annee_tri != annee_date).sum()}")
print(f"  mois range dans le mauvais trimestre          : {(num_tri != num_tri_attendu).sum()}")
print(f"  num_mois incoherent avec date_mois            : {(v['num_mois'].astype(int) != mois_date).sum()}")