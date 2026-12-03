# 06_audit_magasins.py
# Phase 2 - Audit de l'enrichissement n2 (cycle de vie des magasins) et du cas Bron_H.
# Lecture seule.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 20)


def lire(dossier, nom):
    return pd.read_csv(RACINE / dossier / nom, sep=";", encoding="utf-8-sig", dtype=str)


mag_o = lire("data_originales", "d_magasin.csv")
mag_v1 = lire("data_v1", "d_magasin.csv")
ventes_o = lire("data_originales", "f_vente_bonbon.csv")
ventes_v1 = lire("data_v1", "f_vente_bonbon.csv")
villes_v1 = lire("data_v1", "d_ville_mag.csv")
types_v1 = lire("data_v1", "h_type_mag.csv")

print("1. Integrite referentielle dans les DONNEES INITIALES")
orph = sorted(set(ventes_o["nom_site"]) - set(mag_o["nom_site"]))
print(f"   Magasins presents dans les ventes mais absents de d_magasin : {orph or 'aucun'}")
for m in orph:
    n = (ventes_o["nom_site"] == m).sum()
    print(f"   -> {m} : {n} ventes historiques sans magasin de reference")

print("\n2. Integrite referentielle dans la V1")
print(f"   Ventes -> magasins absents   : {sorted(set(ventes_v1['nom_site']) - set(mag_v1['nom_site'])) or 'aucun'}")
print(f"   Magasins -> villes absentes  : {sorted(set(mag_v1['ville']) - set(villes_v1['ville'])) or 'aucune'}")
print(f"   Magasins -> types absents    : {sorted(set(mag_v1['libelle']) - set(types_v1['libelle'])) or 'aucun'}")
print(f"   Doublons de nom_site         : {mag_v1['nom_site'].duplicated().sum()}")

print("\n3. Magasins ajoutes par la V1")
ajout = mag_v1[~mag_v1["nom_site"].isin(mag_o["nom_site"])]
print(ajout.to_string(index=False))

print("\n4. Colonnes d'origine modifiees par la V1 pour les magasins existants")
communes = list(mag_o.columns)
m = mag_o.merge(mag_v1[communes], on="nom_site", suffixes=("_o", "_v1"))
for c in communes[1:]:
    print(f"   {c:12s} : {(m[c + '_o'] != m[c + '_v1']).sum()} difference(s)")

print("\n5. Cycle de vie : dates de la V1 comparees aux ventes reelles")
hist = ventes_v1[ventes_v1["source"] == "ORIGINE"].groupby("nom_site")["date_mois"].agg(["min", "max"])
tout = ventes_v1.groupby("nom_site")["date_mois"].agg(["min", "max"])
cv = mag_v1.set_index("nom_site")[["premiere_vente", "derniere_vente",
                                   "date_ouverture", "date_fermeture", "statut"]]
cv = cv.join(hist.add_prefix("hist_")).join(tout.add_prefix("toutes_"))
print(cv.fillna("-").to_string())

print("\n6. Les dates premiere/derniere vente de la V1 incluent-elles 2015 simule ?")
print(f"   premiere_vente = min de TOUTES les ventes    : {(cv['premiere_vente'] == cv['toutes_min']).sum()}/{len(cv)}")
print(f"   derniere_vente = max de TOUTES les ventes    : {(cv['derniere_vente'] == cv['toutes_max']).sum()}/{len(cv)}")
print(f"   derniere_vente = max des ventes HISTORIQUES  : {(cv['derniere_vente'] == cv['hist_max']).sum()}/{len(cv)}")
print(f"\n   Valeurs de statut : {mag_v1['statut'].value_counts().to_dict()}")