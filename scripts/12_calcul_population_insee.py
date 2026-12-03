
# 12_calcul_population_insee.py
# Phase 2/3 - Recalcul de la population 2019 des unites urbaines (decision D9).
# Sources officielles (references/insee) :
#   - Populations legales 2019, donnees_communes.csv (PMUN = population municipale)
#   - Base des unites urbaines 2020, geographie au 01/01/2021 (onglet Composition_communale)
# Sortie : references/insee/population_uu2020_pmun2019_calculee.csv (data_v2 n'est PAS modifie).

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
INSEE = RACINE / "references" / "insee"
FICHIER_UU = INSEE / "UU2020_au_01-01-2021" / "UU2020_au_01-01-2021.xlsx"
pd.set_option("display.width", 220)

# Lecture des sources
pop = pd.read_csv(INSEE / "ensemble" / "donnees_communes.csv", sep=";", dtype=str)
pop["CODGEO"] = pop["CODDEP"] + pop["CODCOM"]
pop["PMUN"] = pop["PMUN"].astype(int)
# Paris, Lyon et Marseille sont publies par arrondissement municipal :
# on rattache chaque arrondissement au code officiel de sa commune, puis on additionne.
arrondissements = {"751": "75056", "693": "69123", "132": "13055"}
for prefixe, code_commune in arrondissements.items():
    est_arr = pop["CODGEO"].str.startswith(prefixe) & pop["COM"].str.contains("Arrondissement")
    pop.loc[est_arr, "CODGEO"] = code_commune
pop = pop.groupby("CODGEO", as_index=False)["PMUN"].sum()

compo = pd.read_excel(FICHIER_UU, sheet_name="Composition_communale", skiprows=5,
                      dtype=str, engine="calamine")
uu = pd.read_excel(FICHIER_UU, sheet_name="UU2020", skiprows=5, dtype=str, engine="calamine")
ville = pd.read_csv(RACINE / "data_v2" / "d_ville_mag.csv", sep=";", encoding="utf-8-sig", dtype=str)

print("1. Controles de jointure")
print(f"   Communes (populations 2019) : {len(pop)} | doublons CODGEO : {pop['CODGEO'].duplicated().sum()}")
print(f"   Communes (composition UU)   : {len(compo)} | doublons CODGEO : {compo['CODGEO'].duplicated().sum()}")
manquantes = sorted(set(ville["unite_urbaine_insee"]) - set(compo["LIBUU2020"]))
print(f"   Libelles d'unite urbaine de la V1 introuvables a l'INSEE : {manquantes or 'aucun'}")

cibles = compo[compo["LIBUU2020"].isin(ville["unite_urbaine_insee"])]
m = cibles.merge(pop[["CODGEO", "PMUN"]], on="CODGEO", how="left")
print(f"   Communes de nos unites urbaines sans population 2019 : {m['PMUN'].isna().sum()}")


# Agregation : population de l'unite urbaine = somme des populations de ses communes
calc = (m.groupby(["UU2020", "LIBUU2020"])
         .agg(nb_communes=("CODGEO", "count"), population_2019=("PMUN", "sum"))
         .reset_index())
calc = calc.merge(uu[["UU2020", "NB_COM"]], on="UU2020", how="left")
conformes = (calc["nb_communes"] == calc["NB_COM"].astype(int)).sum()
print(f"   Nombre de communes conforme a la liste officielle : {conformes}/{len(calc)}")

calc["population_2019"] = calc["population_2019"].astype(int)
calc.to_csv(INSEE / "population_uu2020_pmun2019_calculee.csv", sep=";", encoding="utf-8-sig",
            index=False, lineterminator="\r\n")

# Comparaison avec la V1
print("\n2. Comparaison avec les valeurs de la V1")
comp = ville.merge(calc, left_on="unite_urbaine_insee", right_on="LIBUU2020", how="left")
comp["population_v1"] = comp["population"].astype(int)
comp["ecart"] = comp["population_2019"] - comp["population_v1"]
comp["ecart_pct"] = (comp["ecart"] / comp["population_2019"] * 100).round(3)
print(comp[["ville", "unite_urbaine_insee", "UU2020", "nb_communes", "annee_population",
            "population_v1", "population_2019", "ecart", "ecart_pct"]].to_string(index=False))