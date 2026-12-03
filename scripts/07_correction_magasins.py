# 07_correction_magasins.py
# Phase 3 - Correction de d_magasin (cycle de vie + Bron_H) dans data_v2.
# Decisions validees :
#   D5 Bron_H conserve, valeurs geographiques marquees comme deduites (colonne origine_info)
#   D6 Dates observees recalculees sur les seules ventes historiques (source = ORIGINE)
#   D7 Statut observe a la place de "Ferme"/"Ouverture_2015" ; dates d'ouverture/fermeture renommees "_estimee"
# Entree : data_v1/d_magasin.csv (jamais modifie) + data_v2/f_vente_bonbon.csv
# Sortie : data_v2/d_magasin.csv. Script rejouable.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 20)
pd.set_option("display.max_colwidth", 60)


def lire(chemin):
    return pd.read_csv(chemin, sep=";", encoding="utf-8-sig", dtype=str)


mag = lire(RACINE / "data_v1" / "d_magasin.csv")
ventes = lire(RACINE / "data_v2" / "f_vente_bonbon.csv")

# D6 - Dates observees sur l'historique uniquement
hist = ventes[ventes["source"] == "ORIGINE"].groupby("nom_site")["date_mois"].agg(["min", "max"])
mag["premiere_vente_observee"] = mag["nom_site"].map(hist["min"])
mag["derniere_vente_observee"] = mag["nom_site"].map(hist["max"])

# D7 - Dates estimees : on garde l'estimation de la V1 uniquement si elle repose sur l'historique
mag["date_ouverture_estimee"] = mag["date_ouverture"].where(mag["date_ouverture"] == mag["premiere_vente_observee"])
mag["date_fermeture_estimee"] = mag["date_fermeture"].where(mag["date_fermeture"] == mag["derniere_vente_observee"])


def statut(derniere):
    if pd.isna(derniere):
        return "Aucune vente historique"
    if derniere[:4] == "2014":
        return "Actif en 2014"
    return f"Sans vente apres {derniere[:7]}"


mag["statut_observe"] = mag["derniere_vente_observee"].map(statut)

# D5 - Tracabilite de l'origine de l'information
mag["origine_info"] = "Referentiel du professeur"
mag.loc[mag["nom_site"] == "Bron_H", "origine_info"] = (
    "Absent du referentiel du professeur, ajoute en V1 ; ville, code_postal et libelle "
    "deduits du nom : prefixe Bron (Bron_E, Bron_S = Lyon 69500), suffixe _H (hypermarche)"
)

colonnes = ["nom_site", "responsable", "adresse", "code_postal", "ville", "libelle",
            "premiere_vente_observee", "derniere_vente_observee",
            "date_ouverture_estimee", "date_fermeture_estimee", "statut_observe", "origine_info"]
mag[colonnes].to_csv(RACINE / "data_v2" / "d_magasin.csv", sep=";", encoding="utf-8-sig",
                     index=False, lineterminator="\r\n")

# Controles avant / apres
v1 = lire(RACINE / "data_v1" / "d_magasin.csv")
v2 = lire(RACINE / "data_v2" / "d_magasin.csv")
print(f"Lignes : V1 = {len(v1)} | V2 = {len(v2)}")
communes = ["nom_site", "responsable", "adresse", "code_postal", "ville", "libelle"]
print(f"Colonnes d'origine inchangees : {v1[communes].equals(v2[communes])}")
print(f"Colonnes retirees : {[c for c in v1.columns if c not in v2.columns]}")
print(f"Colonnes ajoutees : {[c for c in v2.columns if c not in v1.columns]}")
dates = v2[["premiere_vente_observee", "derniere_vente_observee",
            "date_ouverture_estimee", "date_fermeture_estimee"]]
print(f"Dates en 2015 (simulation) restantes : {dates.apply(lambda c: c.str[:4] == '2015').sum().sum()} (attendu : 0)")
print(f"Statuts : {v2['statut_observe'].value_counts().to_dict()}\n")
print(v2.drop(columns=["responsable", "adresse", "origine_info"]).fillna("-").to_string(index=False))
print(f"\norigine_info de Bron_H : {v2.loc[v2['nom_site'] == 'Bron_H', 'origine_info'].iloc[0]}")