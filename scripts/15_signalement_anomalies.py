# 15_signalement_anomalies.py
# Phase 3 - Signalement des ventes incoherentes dans data_v2/f_vente_bonbon.csv (decision D10).
# Aucune valeur n'est modifiee ni supprimee : on AJOUTE deux colonnes, qualite et motif_anomalie.
# Regles (medianes calculees sur les ventes historiques) :
#   R1 valeurs nulles | R2 volume < 50 % de la mediane
#   R3 prix unitaire a plus de 10 % de la mediane | R4 poids unitaire a plus de 50 % de la mediane
# Entree : data_v1/f_vente_bonbon.csv (intact). Sortie : data_v2/f_vente_bonbon.csv. Script rejouable.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
pd.set_option("display.width", 220)


def lire(chemin):
    return pd.read_csv(chemin, sep=";", encoding="utf-8-sig", dtype=str)


ventes = lire(RACINE / "data_v1" / "f_vente_bonbon.csv")
nombre = ventes["nombre"].astype(float)
poids = ventes["poids"].astype(float)
ca = ventes["CA"].astype(float)
prix_u = ca / nombre.where(nombre > 0)
poids_u = poids / nombre.where(nombre > 0)

hist = ventes["source"] == "ORIGINE"
med_nombre = nombre[hist].median()
med_prix = prix_u[hist].median()
med_poids = poids_u[hist].median()

regles = {
    "R1 valeurs nulles": nombre == 0,
    "R2 volume < 50 % mediane": (nombre > 0) & (nombre < 0.5 * med_nombre),
    "R3 prix unitaire hors +/-10 %": (prix_u - med_prix).abs() > 0.1 * med_prix,
    "R4 poids unitaire hors +/-50 %": (poids_u - med_poids).abs() > 0.5 * med_poids,
}
motifs = pd.Series("", index=ventes.index)
for nom_regle, masque in regles.items():
    motifs = motifs.where(~masque, motifs + nom_regle + " ; ")
ventes["motif_anomalie"] = motifs.str.rstrip(" ;")
ventes["qualite"] = ventes["motif_anomalie"].map(lambda m: "Anomalie" if m else "OK")

colonnes = [c for c in lire(RACINE / "data_v1" / "f_vente_bonbon.csv").columns] + ["qualite", "motif_anomalie"]
ventes[colonnes].to_csv(RACINE / "data_v2" / "f_vente_bonbon.csv", sep=";", encoding="utf-8-sig",
                        index=False, lineterminator="\r\n")

# Controles avant / apres
v1 = lire(RACINE / "data_v1" / "f_vente_bonbon.csv")
v2 = lire(RACINE / "data_v2" / "f_vente_bonbon.csv")
print(f"Lignes : V1 = {len(v1)} | V2 = {len(v2)}")
print(f"Colonnes d'origine identiques (valeurs comprises) : {v1.equals(v2[v1.columns])}")
print(f"Colonnes ajoutees : {[c for c in v2.columns if c not in v1.columns]}")
print(f"Qualite par source :\n{pd.crosstab(v2['source'], v2['qualite']).to_string()}\n")
print(v2.loc[v2["qualite"] == "Anomalie", ["id_vente", "nom", "nom_site", "date_mois",
                                           "nombre", "CA", "motif_anomalie"]].sort_values("date_mois").to_string(index=False))