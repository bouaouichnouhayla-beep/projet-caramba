# 16_audit_simulation.py
# Phase 2 - Audit de l'enrichissement n5 : ventes simulees 2015 (source = SIMULE).
# Objectif : retrouver la methode de simulation a partir des donnees elles-memes.
# Pour chaque magasin simule, on cherche un couple (magasin, annee) historique
# dont les ventes sont IDENTIQUES ligne a ligne (produit, mois, nombre, poids, CA).
# Lecture seule.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
pd.set_option("display.width", 220)

v = pd.read_csv(RACINE / "data_v2" / "f_vente_bonbon.csv", sep=";", encoding="utf-8-sig", dtype=str)
mag = pd.read_csv(RACINE / "data_v2" / "d_magasin.csv", sep=";", encoding="utf-8-sig", dtype=str)
v["annee"] = v["date_mois"].str[:4]
v["mois"] = v["date_mois"].str[5:7]
for col in ["nombre", "poids", "CA"]:
    v[col] = v[col].astype(float)
sim = v[v["source"] == "SIMULE"]
hist = v[v["source"] == "ORIGINE"]

print("1. Vue d'ensemble")
print(f"   Lignes simulees : {len(sim)} | magasins : {sim['nom_site'].nunique()} | mois : {sim['date_mois'].nunique()}")
print(f"   Identifiants : simules {sim['id_vente'].astype(int).min()} -> {sim['id_vente'].astype(int).max()} "
      f"| historiques max {hist['id_vente'].astype(int).max()}")
ca_2014 = hist.loc[hist["annee"] == "2014", "CA"].sum()
print(f"   CA historique 2014 : {ca_2014:,.0f} | CA simule 2015 : {sim['CA'].sum():,.0f} "
      f"| evolution : {(sim['CA'].sum() / ca_2014 - 1) * 100:+.1f} %".replace(",", " "))


def signature(df):
    """Ventes triees, sans identifiant ni magasin : deux signatures egales = ventes identiques."""
    return df.sort_values(["nom", "mois", "CA"])[["nom", "mois", "nombre", "poids", "CA"]].reset_index(drop=True)


print("\n2. Recherche du modele de chaque magasin simule")
resultats = []
for site in sorted(sim["nom_site"].unique()):
    s = signature(sim[sim["nom_site"] == site])
    modeles = []
    for (site_h, annee_h), groupe in hist.groupby(["nom_site", "annee"]):
        g = signature(groupe)
        if len(g) == len(s) and g.equals(s):
            modeles.append(f"{site_h} {annee_h}")
    statut = mag.loc[mag["nom_site"] == site, "statut_observe"].iloc[0]
    libelle = mag.loc[mag["nom_site"] == site, "libelle"].iloc[0]
    resultats.append({"magasin_simule": site, "type": libelle, "statut_observe": statut,
                      "lignes": len(s), "copie_exacte_de": ", ".join(modeles) or "AUCUN"})
res = pd.DataFrame(resultats)
print(res.to_string(index=False))

print("\n3. Synthese")
nouveaux = res["statut_observe"] == "Aucune vente historique"
print(f"   Magasins actifs en 2014 copies sur leur propre annee 2014 : "
      f"{(res.loc[~nouveaux, 'copie_exacte_de'] == res.loc[~nouveaux, 'magasin_simule'] + ' 2014').sum()}/{(~nouveaux).sum()}")
ventes_nouveaux = sim[sim["nom_site"].isin(res.loc[nouveaux, "magasin_simule"])]
ca_nouveaux = f"{ventes_nouveaux['CA'].sum():,.0f}".replace(",", " ")
print(f"   Magasins sans historique (ouvertures simulees) : {nouveaux.sum()} -> "
      f"{len(ventes_nouveaux)} lignes, CA {ca_nouveaux}")
print(f"   Magasins sans aucun modele identique : {(res['copie_exacte_de'] == 'AUCUN').sum()}")