# 23_audit_unites.py
# Phase 5 - Prealable a l'enrichissement n9 (cout total) : coherence des unites nombre / poids / CA.
# Ventes historiques de qualite OK uniquement. Lecture seule.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
pd.set_option("display.width", 220)


def lire(nom):
    return pd.read_csv(RACINE / "data_v2" / nom, sep=";", encoding="utf-8-sig", dtype=str)


v = lire("f_vente_bonbon.csv")
mag = lire("d_magasin.csv")
v = v[(v["source"] == "ORIGINE") & (v["qualite"] == "OK")].merge(mag[["nom_site", "libelle"]], on="nom_site")
for col in ["nombre", "poids", "CA"]:
    v[col] = v[col].astype(float)
v["annee"] = v["date_mois"].str[:4]

print("1. Distribution des trois mesures (une ligne de vente)")
print(v[["nombre", "poids", "CA"]].describe().round(1).to_string())
print(f"\n   Coefficient de variation : nombre {v['nombre'].std() / v['nombre'].mean() * 100:.2f} % | "
      f"poids {v['poids'].std() / v['poids'].mean() * 100:.2f} % | CA {v['CA'].std() / v['CA'].mean() * 100:.2f} %")


def ratios(g):
    return pd.Series({"lignes": len(g),
                      "CA_par_unite": g["CA"].sum() / g["nombre"].sum(),
                      "poids_par_unite_x1000": g["poids"].sum() / g["nombre"].sum() * 1000,
                      "CA_par_unite_de_poids": g["CA"].sum() / g["poids"].sum()})


for axe, titre in [("nom", "produit"), ("libelle", "type de magasin")]:
    print(f"\n2. Ratios par {titre}")
    print(v.groupby(axe).apply(ratios, include_groups=False).round(4).to_string())

print("\n3. Ratio CA / nombre par annee (inflation ? passage franc -> euro en 2002 ?)")
print(v.groupby("annee").apply(lambda g: g["CA"].sum() / g["nombre"].sum(), include_groups=False)
      .round(4).to_frame("CA_par_unite").T.to_string())