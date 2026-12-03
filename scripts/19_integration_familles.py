# 19_integration_familles.py
# Phase 4 - Integration de l'enrichissement n7 (familles) dans data_v2/d_type_bonbon.csv (decision D13).
# Famille : references/familles.csv (referentiels externes).
# Statut : resultat de NOTRE verification des sources (03/12/2026), voir docs/journal_modifications.md.
# Entree : data_v1/d_type_bonbon.csv (intact) + references/familles.csv. Sortie : data_v2/d_type_bonbon.csv.
# Script rejouable.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
pd.set_option("display.width", 220)
pd.set_option("display.max_colwidth", 60)

# Niveau de certitude etabli en lisant chaque source (verification du 03/12/2026)
STATUT_VERIFIE = {
    "Malabar": "Confirmé par le fabricant",
    "Dragibus": "Confirmé par le fabricant",
    "Fraise tagada": "Confirmé par le fabricant",
    "Arlequin": "Confirmé par le fabricant",
    "Carambar": "Confirmé indirectement",
    "Krema": "Confirmé indirectement",
    "Guimauve": "Déduit du libellé",
    "Réglis": "À confirmer",
    "Langue de chat": "À confirmer",
}


def lire(chemin):
    return pd.read_csv(chemin, sep=";", encoding="utf-8-sig", dtype=str)


produits = lire(RACINE / "data_v1" / "d_type_bonbon.csv")
fam = lire(RACINE / "references" / "familles.csv")

v2 = produits.merge(fam[["nom", "famille", "source"]], on="nom", how="left")
v2["statut_famille"] = v2["nom"].map(STATUT_VERIFIE)
v2 = v2.rename(columns={"source": "source_famille"})

# Securites
manquants = v2[v2["famille"].isna() | v2["statut_famille"].isna()]
if len(manquants) > 0:
    print("ARRET : produits sans famille ou sans statut verifie :")
    print(manquants["nom"].tolist())
    raise SystemExit(1)
incoherents = v2[(v2["famille"] == "À confirmer") != (v2["statut_famille"] == "À confirmer")]
if len(incoherents) > 0:
    print("ARRET : famille et statut 'À confirmer' incoherents :", incoherents["nom"].tolist())
    raise SystemExit(1)

colonnes = ["nom", "famille", "statut_famille", "source_famille"]
v2[colonnes].to_csv(RACINE / "data_v2" / "d_type_bonbon.csv", sep=";", encoding="utf-8-sig",
                    index=False, lineterminator="\r\n")

# Controles avant / apres
relu = lire(RACINE / "data_v2" / "d_type_bonbon.csv")
print(f"Lignes : V1 = {len(produits)} | V2 = {len(relu)}")
print(f"Produits identiques et dans le meme ordre : {produits['nom'].equals(relu['nom'])}")
print(f"Colonnes ajoutees : {[c for c in relu.columns if c not in produits.columns]}")
print(f"Statuts : {relu['statut_famille'].value_counts().to_dict()}\n")
print(relu.to_string(index=False))