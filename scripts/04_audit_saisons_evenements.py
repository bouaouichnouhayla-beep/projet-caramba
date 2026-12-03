# 04_audit_saisons_evenements.py
# Phase 2 - Audit de l'enrichissement n1 : saisons et temps forts commerciaux (d_periode V1).
# Lecture seule.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
per = pd.read_csv(RACINE / "data_v1" / "d_periode.csv", sep=";", encoding="utf-8-sig", dtype=str)
per["num_mois"] = per["num_mois"].astype(int)

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)

print("1. Valeurs distinctes")
print(f"   saison     : {sorted(per['saison'].unique())}")
print(f"   temps_fort : {sorted(per['temps_fort'].unique())}\n")

print("2. Saison selon le numero du mois (16 = le mois a la meme saison les 16 annees)")
print(pd.crosstab(per["num_mois"], per["saison"]).to_string(), "\n")

print("3. Temps fort selon le numero du mois")
print(pd.crosstab(per["num_mois"], per["temps_fort"]).to_string(), "\n")

print("4. Un mois change-t-il de saison ou de temps fort selon les annees ?")
for col in ["saison", "temps_fort"]:
    variable = per.groupby("num_mois")[col].nunique()
    print(f"   {col:10s} : mois concernes = {variable[variable > 1].index.tolist() or 'aucun'}")

print("\n5. Detail annee par annee pour Paques")
print(per.loc[per["temps_fort"] == "Pâques", ["date_mois", "mois", "temps_fort"]].to_string(index=False))