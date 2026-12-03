# 20_audit_campagnes.py
# Phase 4 - Audit de l'enrichissement n6 : campagnes publicitaires (references/campagnes_mensuelles.csv, 2e camarade).
# Lecture seule.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
pd.set_option("display.width", 220)
pd.set_option("display.max_colwidth", 45)


def lire(chemin):
    return pd.read_csv(chemin, sep=";", encoding="utf-8-sig", dtype=str)


camp = lire(RACINE / "references" / "campagnes_mensuelles.csv")
produits = lire(RACINE / "data_v2" / "d_type_bonbon.csv")
periode = lire(RACINE / "data_v2" / "d_periode.csv")
ventes = lire(RACINE / "data_v2" / "f_vente_bonbon.csv")

print("1. Structure et granularite")
print(f"   Lignes : {len(camp)} | campagnes distinctes : {camp['id_campagne'].nunique()} | colonnes : {list(camp.columns)}")
print(f"   Valeurs manquantes : {camp.isna().sum()[camp.isna().sum() > 0].to_dict() or 'aucune'}")
print(f"   Doublons (id_campagne, mois) : {camp.duplicated(['id_campagne', 'mois']).sum()}")
print(f"   Doublons (nom, mois)         : {camp.duplicated(['nom', 'mois']).sum()}  -> 0 = au plus une campagne par produit et par mois")
print(f"   Lignes par campagne : {camp['id_campagne'].value_counts().to_dict()}")

print("\n2. Rattachement aux dimensions")
print(f"   Produits inconnus de d_type_bonbon : {sorted(set(camp['nom']) - set(produits['nom'])) or 'aucun'}")
print(f"   Mois inconnus de d_periode         : {sorted(set(camp['mois']) - set(periode['mois'])) or 'aucun'}")
camp = camp.merge(periode[["mois", "date_mois", "temps_fort"]], on="mois", how="left")
print(f"   Periode couverte : {camp['date_mois'].min()} -> {camp['date_mois'].max()}")

print("\n3. Ventes concernees (produit x mois)")
v = ventes[["id_vente", "nom", "date_mois", "nom_site", "source", "qualite", "CA"]].copy()
v["CA"] = v["CA"].astype(float)
jointe = v.merge(camp[["nom", "date_mois", "id_campagne"]], on=["nom", "date_mois"], how="left")
print(f"   Lignes de ventes : avant jointure = {len(v)} | apres jointure = {len(jointe)}  -> doivent etre egales")
assoc = jointe[jointe["id_campagne"].notna()]
print(f"   Ventes associees a une campagne : {len(assoc)} (sources : {assoc['source'].value_counts().to_dict()}, "
      f"qualite : {assoc['qualite'].value_counts().to_dict()})")
detail = (camp.merge(assoc.groupby(["nom", "date_mois"]).agg(ventes=("id_vente", "count"),
                                                             magasins=("nom_site", "nunique"),
                                                             CA=("CA", "sum")).reset_index(),
                     on=["nom", "date_mois"], how="left")
          .fillna({"ventes": 0, "magasins": 0, "CA": 0}))
print(detail[["id_campagne", "nom", "date_mois", "temps_fort", "nature", "ventes", "magasins", "CA"]].to_string(index=False))

print("\n4. Sources")
for src, grp in camp.groupby("source")["id_campagne"]:
    print(f"   - {sorted(set(grp))} : {src}")