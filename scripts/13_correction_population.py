# 13_correction_population.py
# Phase 3 - Correction de d_ville_mag dans data_v2 (decision D9).
# Les 9 populations proviennent toutes du recalcul officiel (scripts/12_calcul_population_insee.py) :
# populations legales 2019 (PMUN) agregees selon le zonage en unites urbaines 2020 (geo 01/01/2021).
# Entree : data_v1/d_ville_mag.csv (intact) + references/insee/population_uu2020_pmun2019_calculee.csv
# Sortie : data_v2/d_ville_mag.csv. Script rejouable.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
pd.set_option("display.width", 220)


def lire(chemin):
    return pd.read_csv(chemin, sep=";", encoding="utf-8-sig", dtype=str)


v1 = lire(RACINE / "data_v1" / "d_ville_mag.csv")
calc = lire(RACINE / "references" / "insee" / "population_uu2020_pmun2019_calculee.csv")

v2 = v1.merge(calc[["LIBUU2020", "UU2020", "population_2019"]],
              left_on="unite_urbaine_insee", right_on="LIBUU2020", how="left")

# Securite : chaque ville doit avoir sa population recalculee
if v2["population_2019"].isna().any():
    print("ARRET : villes sans population recalculee :")
    print(v2.loc[v2["population_2019"].isna(), ["ville", "unite_urbaine_insee"]].to_string(index=False))
    raise SystemExit(1)

v2["population"] = v2["population_2019"]
v2["annee_population"] = "2019"
v2["code_uu2020"] = v2["UU2020"]
v2["source_population"] = ("INSEE - populations legales 2019 (population municipale), "
                           "agregees selon le zonage en unites urbaines 2020 (geographie au 01/01/2021)")
colonnes = ["ville", "departement", "population", "annee_population",
            "unite_urbaine_insee", "code_uu2020", "source_population"]
v2[colonnes].to_csv(RACINE / "data_v2" / "d_ville_mag.csv", sep=";", encoding="utf-8-sig",
                    index=False, lineterminator="\r\n")

# Controles avant / apres
relu = lire(RACINE / "data_v2" / "d_ville_mag.csv")
print(f"Lignes : V1 = {len(v1)} | V2 = {len(relu)}")
print(f"ville et departement inchanges : {v1[['ville', 'departement']].equals(relu[['ville', 'departement']])}")
print(f"Colonnes ajoutees : {[c for c in relu.columns if c not in v1.columns]}")
print(f"Annees de reference : {relu['annee_population'].value_counts().to_dict()}")
comp = v1[["ville", "population", "annee_population"]].merge(
    relu[["ville", "population", "annee_population", "code_uu2020"]], on="ville", suffixes=("_v1", "_v2"))
modif = comp[(comp["population_v1"] != comp["population_v2"]) |
             (comp["annee_population_v1"] != comp["annee_population_v2"])]
print(f"\nVilles modifiees : {len(modif)}")
print(modif.to_string(index=False))