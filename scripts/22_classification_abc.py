# 22_classification_abc.py
# Phase 5 - Enrichissement n8 : classification ABC des produits par annee (contribution au CA).
# Decisions : D17 regle du "cumul avant" : A si cumul avant le produit < 80 %, B si < 95 %, sinon C
#             D18 ventes historiques uniquement (source = ORIGINE) et qualite = 'OK'
#             D19 une ligne par produit et par annee ; produit sans vente = classe "Non vendu"
# Egalite de CA : departage par ordre alphabetique du produit (resultat deterministe).
# Entree : data_v2 (ventes, produits, annees). Sortie : data_v2/f_abc_produit_annee.csv. Script rejouable.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
pd.set_option("display.width", 220)
SEUIL_A, SEUIL_B = 80.0, 95.0


def lire(nom):
    return pd.read_csv(RACINE / "data_v2" / nom, sep=";", encoding="utf-8-sig", dtype=str)


ventes = lire("f_vente_bonbon.csv")
produits = lire("d_type_bonbon.csv")
annees = lire("h_annee.csv")

hist = ventes[(ventes["source"] == "ORIGINE") & (ventes["qualite"] == "OK")].copy()
hist["annee"] = hist["date_mois"].str[:4]
hist["CA"] = hist["CA"].astype(float)
annees_hist = sorted(a for a in annees["annee"] if a in set(hist["annee"]))

# Grille complete produit x annee (D19), puis CA historique
grille = pd.MultiIndex.from_product([produits["nom"], annees_hist], names=["nom", "annee"]).to_frame(index=False)
ca = hist.groupby(["nom", "annee"], as_index=False)["CA"].sum()
abc = grille.merge(ca, on=["nom", "annee"], how="left").fillna({"CA": 0})

lignes = []
for annee, g in abc.groupby("annee"):
    vendus = g[g["CA"] > 0].sort_values(["CA", "nom"], ascending=[False, True]).copy()
    total = vendus["CA"].sum()
    vendus["rang"] = range(1, len(vendus) + 1)
    vendus["part_CA_pct"] = vendus["CA"] / total * 100
    vendus["part_cumulee_pct"] = vendus["part_CA_pct"].cumsum()
    vendus["part_cumulee_avant_pct"] = vendus["part_cumulee_pct"] - vendus["part_CA_pct"]
    vendus["classe_abc"] = vendus["part_cumulee_avant_pct"].map(
        lambda x: "A" if x < SEUIL_A else ("B" if x < SEUIL_B else "C"))
    non_vendus = g[g["CA"] == 0].copy()
    non_vendus["classe_abc"] = "Non vendu"
    lignes += [vendus, non_vendus]

abc = pd.concat(lignes, ignore_index=True)
for col in ["part_CA_pct", "part_cumulee_avant_pct", "part_cumulee_pct"]:
    abc[col] = abc[col].round(4)
abc["CA"] = abc["CA"].astype(int)
abc["rang"] = abc["rang"].astype("Int64")
colonnes = ["nom", "annee", "CA", "rang", "part_CA_pct", "part_cumulee_avant_pct", "part_cumulee_pct", "classe_abc"]
abc = abc[colonnes].sort_values(["annee", "rang", "nom"])
abc.to_csv(RACINE / "data_v2" / "f_abc_produit_annee.csv", sep=";", encoding="utf-8-sig",
           index=False, lineterminator="\r\n")

# Controles
r = lire("f_abc_produit_annee.csv")
r["CA"] = r["CA"].astype(float)
r["part_CA_pct"] = r["part_CA_pct"].astype(float)
print(f"Lignes : {len(r)} (attendu {len(produits)} produits x {len(annees_hist)} annees = {len(produits) * len(annees_hist)})")
print(f"Doublons (nom, annee) : {r.duplicated(['nom', 'annee']).sum()}")
print(f"Annees : {r['annee'].min()} -> {r['annee'].max()}")
ca_ctrl = hist.groupby("annee")["CA"].sum()
print(f"CA par annee identique aux ventes historiques OK : {(r.groupby('annee')['CA'].sum() - ca_ctrl).abs().max() < 0.5}")
print(f"Somme des parts = 100 % chaque annee : {(r.groupby('annee')['part_CA_pct'].sum() - 100).abs().max() < 0.01}")
part_a = r[r["classe_abc"] == "A"].groupby("annee")["part_CA_pct"].sum()
print(f"Part de la classe A : min {part_a.min():.1f} % | max {part_a.max():.1f} %  (toujours >= 80 % avec la regle D17)")
print(f"Repartition des classes : {r['classe_abc'].value_counts().to_dict()}\n")
print("Evolution de la classe de chaque produit :")
print(r.pivot(index="nom", columns="annee", values="classe_abc").replace("Non vendu", "-").to_string())