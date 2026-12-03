# 05_correction_paques.py
# Phase 3 - Correction : rattache le temps fort "Pâques" au mois du dimanche de Pâques
# (calcul officiel via dateutil) dans data_v2/d_periode.csv.
# Decision validee : Paques = mois du dimanche de Paques. Vacances d'ete conserve.
# Script rejouable : le relancer donne toujours le meme resultat.

from pathlib import Path
import pandas as pd
from dateutil.easter import easter

RACINE = Path(__file__).resolve().parent.parent
FICHIER_V2 = RACINE / "data_v2" / "d_periode.csv"
FICHIER_V1 = RACINE / "data_v1" / "d_periode.csv"


def lire(chemin):
    return pd.read_csv(chemin, sep=";", encoding="utf-8-sig", dtype=str)


per = lire(FICHIER_V2)
annee = per["date_mois"].str[:4].astype(int)
num_mois = per["num_mois"].astype(int)

# 1. Mois du dimanche de Paques pour chaque ligne
mois_paques = annee.map(lambda a: easter(a).month)
est_mois_paques = num_mois == mois_paques

# 2. Securite : on ne doit ecraser aucun autre temps fort
conflits = per[est_mois_paques & ~per["temps_fort"].isin(["Aucun", "Pâques"])]
if len(conflits) > 0:
    print("ARRET : le mois de Paques porte deja un autre temps fort :")
    print(conflits[["date_mois", "temps_fort"]].to_string(index=False))
    raise SystemExit(1)

# 3. Correction
per.loc[per["temps_fort"] == "Pâques", "temps_fort"] = "Aucun"
per.loc[est_mois_paques, "temps_fort"] = "Pâques"

# 4. Ecriture (meme format que la V1 : ';', UTF-8 avec BOM, fins de ligne Windows)
per.to_csv(FICHIER_V2, sep=";", encoding="utf-8-sig", index=False, lineterminator="\r\n")

# 5. Controle avant / apres par rapport a la V1
v1 = lire(FICHIER_V1)
v2 = lire(FICHIER_V2)
print(f"Lignes : V1 = {len(v1)} | V2 = {len(v2)}")
print(f"Colonnes identiques : {list(v1.columns) == list(v2.columns)}")
for col in v1.columns:
    nb = (v1[col] != v2[col]).sum()
    if nb:
        print(f"Colonne modifiee : {col} ({nb} lignes)")
diff = v1["temps_fort"] != v2["temps_fort"]
print("\nDetail des modifications :")
print(pd.DataFrame({"date_mois": v1.loc[diff, "date_mois"],
                    "avant (V1)": v1.loc[diff, "temps_fort"],
                    "apres (V2)": v2.loc[diff, "temps_fort"]}).to_string(index=False))
print(f"\nNombre de mois etiquetes Paques en V2 : {(v2['temps_fort'] == 'Pâques').sum()} (attendu : 16)")