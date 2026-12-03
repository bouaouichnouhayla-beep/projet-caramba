# 11_inspection_insee.py
# Phase 2 - Inspection (lecture seule) de la structure des fichiers INSEE telecharges.
# Objectif : connaitre les colonnes et les lignes d'en-tete avant d'ecrire le recalcul.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
INSEE = RACINE / "references" / "insee"
pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 20)

print("=" * 70)
print("1. Populations legales 2019 : donnees_communes.csv")
print("=" * 70)
pop = pd.read_csv(INSEE / "ensemble" / "donnees_communes.csv", sep=";", dtype=str, nrows=5)
print(f"Colonnes : {list(pop.columns)}")
print(pop.to_string(index=False))

print("\n" + "=" * 70)
print("2. Base des unites urbaines 2020 : UU2020_au_01-01-2021.xlsx")
print("=" * 70)
fichier_uu = INSEE / "UU2020_au_01-01-2021" / "UU2020_au_01-01-2021.xlsx"
onglets = pd.ExcelFile(fichier_uu, engine="calamine").sheet_names
print(f"Onglets : {onglets}")
for onglet in onglets:
    print(f"\n--- Onglet '{onglet}' : 8 premieres lignes brutes ---")
    brut = pd.read_excel(fichier_uu, sheet_name=onglet, header=None, nrows=8, dtype=str, engine="calamine")
    print(brut.to_string())