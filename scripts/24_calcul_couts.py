# 24_calcul_couts.py
# Phase 5 - Enrichissement n9 : cout total et marge brute des produits vendus (ESTIMATION).
# Decisions : D20 taux de marque INSEE par type de commerce (references/taux_marque_insee.csv)
#             D21 epicerie et superette : 22 % (magasins non specialises, approximation)
# Formules : cout_unitaire = (CA / nombre) x (1 - taux) ; cout_total = nombre x cout_unitaire ;
#            marge_brute = CA - cout_total. Valeurs exprimees dans l'unite (inconnue) du CA.
# A executer APRES 17_tracage_simulation.py. Ajoute des colonnes, ne modifie aucune valeur existante.
# Script rejouable.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
FICHIER = RACINE / "data_v2" / "f_vente_bonbon.csv"
NOUVELLES = ["taux_marque_pct", "cout_unitaire", "cout_total", "marge_brute", "methode_cout"]
pd.set_option("display.width", 220)
pd.set_option("display.float_format", "{:.2f}".format)


def lire(chemin):
    return pd.read_csv(chemin, sep=";", encoding="utf-8-sig", dtype=str)


avant = lire(FICHIER)
ventes = avant.drop(columns=NOUVELLES, errors="ignore")
colonnes_existantes = list(ventes.columns)
mag = lire(RACINE / "data_v2" / "d_magasin.csv")
taux = lire(RACINE / "references" / "taux_marque_insee.csv")

t = ventes.merge(mag[["nom_site", "libelle"]], on="nom_site", how="left")
t = t.merge(taux[["type_magasin", "taux_marque_pct"]], left_on="libelle", right_on="type_magasin", how="left")
if t["taux_marque_pct"].isna().any():
    print("ARRET : types de magasin sans taux :", sorted(t.loc[t["taux_marque_pct"].isna(), "libelle"].unique()))
    raise SystemExit(1)

nombre = t["nombre"].astype(float)
ca = t["CA"].astype(float)
taux_dec = t["taux_marque_pct"].astype(float) / 100
cout_unitaire = (ca / nombre.where(nombre > 0)) * (1 - taux_dec)
cout_total = (nombre * cout_unitaire).fillna(0)          # nombre = 0 -> cout 0

ventes["taux_marque_pct"] = t["taux_marque_pct"].values
ventes["cout_unitaire"] = cout_unitaire.round(6).values
ventes["cout_total"] = cout_total.round(2).values
ventes["marge_brute"] = (ca - cout_total).round(2).values
ventes["methode_cout"] = "Estimation : taux de marge commerciale INSEE par type de commerce"
ventes[colonnes_existantes + NOUVELLES].to_csv(FICHIER, sep=";", encoding="utf-8-sig",
                                                index=False, lineterminator="\r\n")

# Controles
apres = lire(FICHIER)
print(f"Lignes : avant = {len(avant)} | apres = {len(apres)}")
print(f"Colonnes existantes identiques (valeurs comprises) : {avant[colonnes_existantes].equals(apres[colonnes_existantes])}")
print(f"Colonnes ajoutees : {NOUVELLES}")
for col in ["CA", "cout_total", "marge_brute"]:
    apres[col] = apres[col].astype(float)
print(f"Ecart maximal |CA - cout_total - marge_brute| : {(apres['CA'] - apres['cout_total'] - apres['marge_brute']).abs().max():.4f}")

h = apres[(apres["source"] == "ORIGINE") & (apres["qualite"] == "OK")].merge(mag[["nom_site", "libelle"]], on="nom_site")


def synthese(g):
    return pd.Series({"CA": g["CA"].sum(), "cout_total": g["cout_total"].sum(), "marge_brute": g["marge_brute"].sum(),
                      "taux_marque_pct": g["marge_brute"].sum() / g["CA"].sum() * 100})


print("\nVentes historiques OK - synthese globale :")
print(synthese(h).round(2).to_string())
for axe, titre in [("libelle", "type de magasin"), ("nom", "produit")]:
    print(f"\nPar {titre} (historique OK) :")
    print(h.groupby(axe).apply(synthese, include_groups=False).round(2).sort_values("taux_marque_pct", ascending=False).to_string())