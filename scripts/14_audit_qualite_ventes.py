# 14_audit_qualite_ventes.py
# Phase 2 - Audit de qualite des ventes HISTORIQUES (source = ORIGINE) :
#   A. Ventes repetees sur la meme cle produit x magasin x mois (cas Guimauve)
#   B. Valeurs nulles et ratios incoherents (prix unitaire, poids unitaire, volume)
#   C. Zoom sur l'anomalie signalee : Langue de chat a La_pause_bonbon en 2007
# Lecture seule.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
pd.set_option("display.width", 220)

ventes = pd.read_csv(RACINE / "data_v2" / "f_vente_bonbon.csv", sep=";", encoding="utf-8-sig", dtype=str)
ventes["ligne_fichier"] = ventes.index + 2          # +2 : ligne d'en-tete et numerotation a partir de 1
h = ventes[ventes["source"] == "ORIGINE"].copy()
for col in ["nombre", "poids", "CA"]:
    h[col] = h[col].astype(float)

# ---------------------------------------------------------------- A
print("A. Ventes repetees sur la meme cle (produit, magasin, mois)")
cle = ["nom", "nom_site", "date_mois"]
rep = h[h.duplicated(cle, keep=False)]
taille = rep.groupby(cle).size()
print(f"   Lignes concernees : {len(rep)} | groupes : {len(taille)} | taille des groupes : {taille.value_counts().to_dict()}")
print(f"   Produits : {rep['nom'].value_counts().to_dict()}")
print(f"   Mois de l'annee : {rep['date_mois'].str[5:7].value_counts().to_dict()}")
print(f"   Identifiants distincts : {rep['id_vente'].is_unique}")
identiques = h[h.duplicated(["nombre", "poids", "CA"] + cle, keep=False)]
print(f"   Lignes strictement identiques (hors id_vente) : {len(identiques)}")
print("   Exemple (premier groupe) :")
premier = rep.sort_values(cle).head(3)
print(premier[["id_vente", "nom", "nom_site", "date_mois", "nombre", "poids", "CA"]].to_string(index=False))

# ---------------------------------------------------------------- B
print("\nB. Valeurs nulles et ratios incoherents")
h["prix_unitaire"] = h["CA"] / h["nombre"]
h["poids_unitaire"] = h["poids"] / h["nombre"]
med = {c: h[c].median() for c in ["nombre", "prix_unitaire", "poids_unitaire"]}
print(f"   Medianes : nombre = {med['nombre']:.0f} | CA/nombre = {med['prix_unitaire']:.4f} "
      f"| poids/nombre = {med['poids_unitaire']:.5f}")
regles = {
    "valeurs nulles": h["nombre"] == 0,
    "volume < 50 % de la mediane": (h["nombre"] > 0) & (h["nombre"] < 0.5 * med["nombre"]),
    "prix unitaire a plus de 10 % de la mediane": (h["prix_unitaire"] - med["prix_unitaire"]).abs() > 0.1 * med["prix_unitaire"],
    "poids unitaire a plus de 50 % de la mediane": (h["poids_unitaire"] - med["poids_unitaire"]).abs() > 0.5 * med["poids_unitaire"],
}
suspect = pd.Series(False, index=h.index)
for nom_regle, masque in regles.items():
    print(f"   {nom_regle:45s} : {masque.sum()} ligne(s)")
    suspect |= masque
print(f"   TOTAL lignes suspectes (au moins une regle) : {suspect.sum()}")
print(f"   Combinaisons produit / magasin / annee concernees : "
      f"{h.loc[suspect, ['nom', 'nom_site']].assign(annee=h['date_mois'].str[:4]).drop_duplicates().values.tolist()}")

# ---------------------------------------------------------------- C
print("\nC. Langue de chat a La_pause_bonbon : historique annuel")
ldc = h[(h["nom"] == "Langue de chat") & (h["nom_site"] == "La_pause_bonbon")].copy()
ldc["annee"] = ldc["date_mois"].str[:4]
print(ldc.groupby("annee").agg(lignes=("id_vente", "count"), nombre=("nombre", "sum"),
                               CA=("CA", "sum")).to_string())
print("\n   Detail 2007, mois par mois :")
detail = ldc[ldc["annee"] == "2007"].sort_values("date_mois")
print(detail[["ligne_fichier", "id_vente", "date_mois", "nombre", "poids", "CA",
              "prix_unitaire", "poids_unitaire"]].round(4).to_string(index=False))
print(f"\n   Position des lignes suspectes dans le fichier : {sorted(h.loc[suspect, 'ligne_fichier'].tolist())}")
print(f"   Nombre total de lignes de ventes historiques : {len(h)} (derniere ligne historique : {h['ligne_fichier'].max()})")