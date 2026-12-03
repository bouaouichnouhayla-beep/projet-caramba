# 17_tracage_simulation.py
# Phase 3 - Tracabilite de la simulation 2015 dans data_v2/f_vente_bonbon.csv (decision D12).
# Aucune valeur n'est modifiee ni supprimee : on AJOUTE deux colonnes.
#   scenario_simulation : Historique | Reconduction 2014 | Ouverture simulee
#   modele_simulation   : couple (magasin, annee) historique dont les ventes simulees sont la copie exacte
# Le modele est RETROUVE par comparaison ligne a ligne (meme methode que 16_audit_simulation.py).
# A executer APRES 15_signalement_anomalies.py. Script rejouable.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
FICHIER = RACINE / "data_v2" / "f_vente_bonbon.csv"
pd.set_option("display.width", 220)


def lire(chemin):
    return pd.read_csv(chemin, sep=";", encoding="utf-8-sig", dtype=str)


avant = lire(FICHIER)
ventes = avant.drop(columns=["scenario_simulation", "modele_simulation"], errors="ignore")
colonnes_origine = list(ventes.columns)

# Copie de travail pour la comparaison (valeurs numeriques, annee, mois)
t = ventes.copy()
t["annee"] = t["date_mois"].str[:4]
t["mois"] = t["date_mois"].str[5:7]
for col in ["nombre", "poids", "CA"]:
    t[col] = t[col].astype(float)
hist = t[t["source"] == "ORIGINE"]
sim = t[t["source"] == "SIMULE"]


def signature(df):
    return df.sort_values(["nom", "mois", "CA"])[["nom", "mois", "nombre", "poids", "CA"]].reset_index(drop=True)


modeles = {}
for site in sim["nom_site"].unique():
    s = signature(sim[sim["nom_site"] == site])
    trouves = [f"{sh} {ah}" for (sh, ah), g in hist.groupby(["nom_site", "annee"])
               if len(g) == len(s) and signature(g).equals(s)]
    if len(trouves) != 1:
        print(f"ARRET : {site} a {len(trouves)} modele(s) identique(s) : {trouves}")
        raise SystemExit(1)
    modeles[site] = trouves[0]

ventes["modele_simulation"] = ventes["nom_site"].map(modeles).where(ventes["source"] == "SIMULE")
reconduction = ventes["modele_simulation"] == ventes["nom_site"] + " 2014"
ventes["scenario_simulation"] = "Historique"
ventes.loc[(ventes["source"] == "SIMULE") & reconduction, "scenario_simulation"] = "Reconduction 2014"
ventes.loc[(ventes["source"] == "SIMULE") & ~reconduction, "scenario_simulation"] = "Ouverture simulee"

ventes[colonnes_origine + ["scenario_simulation", "modele_simulation"]].to_csv(
    FICHIER, sep=";", encoding="utf-8-sig", index=False, lineterminator="\r\n")

# Controles avant / apres
apres = lire(FICHIER)
print(f"Lignes : avant = {len(avant)} | apres = {len(apres)}")
print(f"Colonnes existantes identiques (valeurs comprises) : {avant[colonnes_origine].equals(apres[colonnes_origine])}")
print(f"Colonnes ajoutees : {[c for c in apres.columns if c not in colonnes_origine]}")
print(f"\nScenario par source :\n{pd.crosstab(apres['source'], apres['scenario_simulation']).to_string()}\n")
resume = (apres[apres["source"] == "SIMULE"]
          .assign(CA=lambda d: d["CA"].astype(float))
          .groupby(["scenario_simulation", "modele_simulation"])
          .agg(magasins=("nom_site", lambda x: ", ".join(sorted(x.unique()))), lignes=("id_vente", "count"),
               CA=("CA", "sum")))
print(resume.to_string())