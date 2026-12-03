# 08_audit_objectifs.py
# Phase 2 - Audit de l'enrichissement n3 : table de faits f_objectif_ca (objectifs annuels par magasin).
# Regle annoncee : objectif(N) = CA(N-1) x 1,03. Lecture seule.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
pd.set_option("display.width", 200)


def lire(nom):
    return pd.read_csv(RACINE / "data_v2" / nom, sep=";", encoding="utf-8-sig", dtype=str)


obj = lire("f_objectif_ca.csv")
mag = lire("d_magasin.csv")
ann = lire("h_annee.csv")
ventes = lire("f_vente_bonbon.csv")

obj["annee"] = obj["annee"].astype(int)
obj["objectif_ca"] = obj["objectif_ca"].astype(float)
ventes["annee"] = ventes["date_mois"].str[:4].astype(int)
ventes["CA"] = ventes["CA"].astype(float)

print("1. Granularite et cles")
print(f"   Lignes : {len(obj)} | magasins : {obj['nom_site'].nunique()} | annees : {obj['annee'].min()} -> {obj['annee'].max()}")
print(f"   Doublons (nom_site, annee) : {obj.duplicated(['nom_site', 'annee']).sum()}  -> grain = 1 magasin x 1 annee")
print(f"   Magasins absents de d_magasin : {sorted(set(obj['nom_site']) - set(mag['nom_site'])) or 'aucun'}")
print(f"   Annees absentes de h_annee    : {sorted(set(obj['annee'].astype(str)) - set(ann['annee'])) or 'aucune'}")

print("\n2. Verification de la regle objectif(N) = CA(N-1) x 1,03")
ca = ventes.groupby(["nom_site", "annee", "source"])["CA"].sum().reset_index()
ref = ca.rename(columns={"annee": "annee_ref", "CA": "CA_ref", "source": "source_ref"})
ref["annee"] = ref["annee_ref"] + 1
m = obj.merge(ref, on=["nom_site", "annee"], how="left")
m["calcul"] = m["CA_ref"] * 1.03
print(f"   Objectifs sans CA de reference l'annee precedente : {m['CA_ref'].isna().sum()}")
print(f"   Source du CA de reference : {m['source_ref'].value_counts().to_dict()}")
print(f"   Ecart maximal objectif - calcul : {(m['objectif_ca'] - m['calcul']).abs().max():.2f}")
print(f"   Objectif = calcul arrondi au millier : {(m['objectif_ca'] == m['calcul'].round(-3)).sum()}/{len(m)}")

print("\n3. Couverture : magasin-annees avec ventes historiques mais sans objectif")
ca_hist = ca[ca["source"] == "ORIGINE"][["nom_site", "annee"]]
sans = ca_hist.merge(obj, on=["nom_site", "annee"], how="left")
sans = sans[sans["objectif_ca"].isna()]
print(f"   {len(sans)} cas ; par annee : {sans.groupby('annee').size().to_dict()}")
print(sans[sans["annee"] > 2000].to_string(index=False))

print("\n4. Objectifs pour une annee sans aucune vente du magasin")
avec_ventes = ca[["nom_site", "annee"]].drop_duplicates()
vide = obj.merge(avec_ventes, on=["nom_site", "annee"], how="left", indicator=True)
vide = vide[vide["_merge"] == "left_only"]
print(vide[["nom_site", "annee", "objectif_ca"]].to_string(index=False) if len(vide) else "   aucun")

print("\n5. Annee de reference incomplete (moins de 12 mois avec ventes en N-1)")
mois = ventes.groupby(["nom_site", "annee"])["date_mois"].nunique().reset_index(name="nb_mois_ref")
mois["annee"] = mois["annee"] + 1
inc = obj.merge(mois, on=["nom_site", "annee"], how="left")
print(f"   Objectifs calcules sur une annee de moins de 12 mois : {(inc['nb_mois_ref'] < 12).sum()}/{len(inc)}")
print(f"   Repartition du nombre de mois en N-1 : {inc['nb_mois_ref'].value_counts().sort_index().to_dict()}")