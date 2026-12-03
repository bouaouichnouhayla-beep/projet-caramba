# 09_correction_objectifs.py
# Phase 3 - Correction de f_objectif_ca dans data_v2.
# Decision validee D8 : regle uniforme. objectif(N) = CA historique(N-1) x 1,03, arrondi au millier,
# pour tout magasin ayant des ventes historiques en N-1 ET observe actif en N.
# Exception : 2015 n'est pas observee (simulee) -> un CA historique en 2014 suffit.
# Les 133 objectifs de la V1 sont conserves ; les objectifs ajoutes sont marques.
# Entree : data_v1/f_objectif_ca.csv (intact) + data_v2/f_vente_bonbon.csv. Script rejouable.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
pd.set_option("display.width", 200)


def lire(chemin):
    return pd.read_csv(chemin, sep=";", encoding="utf-8-sig", dtype=str)


obj_v1 = lire(RACINE / "data_v1" / "f_objectif_ca.csv")
ventes = lire(RACINE / "data_v2" / "f_vente_bonbon.csv")

# CA historique par magasin et par annee
hist = ventes[ventes["source"] == "ORIGINE"].copy()
hist["annee"] = hist["date_mois"].str[:4].astype(int)
hist["CA"] = hist["CA"].astype(float)
ca = hist.groupby(["nom_site", "annee"])["CA"].sum().reset_index()

# Regle uniforme : ventes historiques en N-1, et en N sauf pour 2015 (annee non observee)
ref = ca.rename(columns={"CA": "CA_ref"})
ref["annee"] = ref["annee"] + 1
actif_n = ref.merge(ca[["nom_site", "annee"]], on=["nom_site", "annee"])
regle = pd.concat([actif_n, ref[ref["annee"] == 2015]], ignore_index=True)
regle["objectif_regle"] = (regle["CA_ref"] * 1.03).round(-3).astype(int)

# Comparaison avec la V1
obj_v1["annee"] = obj_v1["annee"].astype(int)
obj_v1["objectif_ca"] = obj_v1["objectif_ca"].astype(int)
comp = regle.merge(obj_v1, on=["nom_site", "annee"], how="outer", indicator=True)

v1_hors_regle = comp[comp["_merge"] == "right_only"]
if len(v1_hors_regle) > 0:
    print("ARRET : des objectifs de la V1 ne respectent pas la regle uniforme :")
    print(v1_hors_regle.to_string(index=False))
    raise SystemExit(1)

communs = comp[comp["_merge"] == "both"]
print(f"Objectifs V1 reproduits a l'identique par la regle : "
      f"{(communs['objectif_regle'] == communs['objectif_ca']).sum()}/{len(obj_v1)}")

# Construction de la V2
v2 = comp[["nom_site", "annee", "objectif_regle"]].rename(columns={"objectif_regle": "objectif_ca"})
v2["origine_objectif"] = comp["_merge"].map({"both": "V1", "left_only": "Ajout V2 - regle uniforme"})
v2 = v2.sort_values(["nom_site", "annee"])
v2.to_csv(RACINE / "data_v2" / "f_objectif_ca.csv", sep=";", encoding="utf-8-sig",
          index=False, lineterminator="\r\n")

# Controles
v2_relu = lire(RACINE / "data_v2" / "f_objectif_ca.csv")
print(f"Lignes : V1 = {len(obj_v1)} | V2 = {len(v2_relu)}")
print(f"Doublons (nom_site, annee) : {v2_relu.duplicated(['nom_site', 'annee']).sum()}")
print(f"Origine : {v2_relu['origine_objectif'].value_counts().to_dict()}\n")
print("Objectifs ajoutes :")
print(v2_relu[v2_relu["origine_objectif"] != "V1"].to_string(index=False))