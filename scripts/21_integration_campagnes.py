# 21_integration_campagnes.py
# Phase 4 - Integration de l'enrichissement n6 (campagnes publicitaires) : creation de data_v2/f_campagne.csv.
# Decisions : D14 table de faits sans mesure au grain produit x mois (f_vente_bonbon n'est pas modifiee)
#             D15 BLG12 mars 2012 conservee avec le statut "Non verifiee"
#             D16 MAB11 : nature corrigee en "Nouvelle mascotte", valeur d'origine tracee
# Entree : references/campagnes_mensuelles.csv (referentiels externes, intact) + data_v2/d_periode.csv.
# Sortie : data_v2/f_campagne.csv. Script rejouable.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
pd.set_option("display.width", 250)
pd.set_option("display.max_colwidth", 40)

# Resultat de NOTRE verification des sources (03/12/2026), par campagne ET par mois
VERIFICATION = {
    ("MAB11", "mars-11"): ("Confirmée par d'autres sources",
                           "https://www.jeanmarcmorandini.com/article-51333-malabar-la-1ere-pub-avec-le-chat-mabulle-regardez.html",
                           "Source citée non consultable ; nature d'origine 'Lancement de marque' corrigée (Malabar existait déjà)"),
    ("BLG12", "mars-12"): ("Non vérifiée",
                           "http://paristempslibre.blogspot.com/2012/03/concours-carambar.html",
                           "Une source situe le début du concours (saison 2) au 1er avril 2012"),
    ("BLG12", "avr-12"): ("Confirmée par d'autres sources",
                          "http://paristempslibre.blogspot.com/2012/03/concours-carambar.html",
                          "Vidéo YouTube citée non consultable"),
    ("JO12", "juin-12"): ("Confirmée par la source citée", "", ""),
    ("HAL12", "oct-12"): ("Confirmée par la source citée", "", ""),
    ("FIN13", "mars-13"): ("Confirmée par d'autres sources",
                           "https://www.lalibre.be/lifestyle/magazine/2013/03/25/carambar-les-coulisses-dune-blague-5BVT2IS5FFB4FLUBELZUXSMICQ/",
                           "Source citée non consultable"),
}
NATURE_CORRIGEE = {"MAB11": "Nouvelle mascotte"}


def lire(chemin):
    return pd.read_csv(chemin, sep=";", encoding="utf-8-sig", dtype=str)


camp = lire(RACINE / "references" / "campagnes_mensuelles.csv")
periode = lire(RACINE / "data_v2" / "d_periode.csv")
produits = lire(RACINE / "data_v2" / "d_type_bonbon.csv")
ventes = lire(RACINE / "data_v2" / "f_vente_bonbon.csv")

# Traduction du mois (format initial) en date_mois (format de la V2)
f = camp.merge(periode[["mois", "date_mois"]], on="mois", how="left")

# Verification et corrections tracees
cles = list(zip(f["id_campagne"], f["mois"]))
f["statut_verification"] = [VERIFICATION.get(c, (None, "", ""))[0] for c in cles]
f["source_complementaire"] = [VERIFICATION.get(c, (None, "", ""))[1] for c in cles]
f["remarque_verification"] = [VERIFICATION.get(c, (None, "", ""))[2] for c in cles]
f["nature"] = f["id_campagne"].map(NATURE_CORRIGEE).fillna(f["nature"])

# Securites
erreurs = []
if f["date_mois"].isna().any():
    erreurs.append(f"mois inconnus : {f.loc[f['date_mois'].isna(), 'mois'].tolist()}")
if not set(f["nom"]) <= set(produits["nom"]):
    erreurs.append(f"produits inconnus : {sorted(set(f['nom']) - set(produits['nom']))}")
if f["statut_verification"].isna().any():
    erreurs.append(f"lignes sans verification : {f.loc[f['statut_verification'].isna(), ['id_campagne', 'mois']].values.tolist()}")
if f.duplicated(["nom", "date_mois"]).any():
    erreurs.append("plusieurs campagnes pour un meme produit et un meme mois")
if erreurs:
    print("ARRET :", " | ".join(erreurs))
    raise SystemExit(1)

colonnes = ["id_campagne", "nom", "date_mois", "campagne", "nature", "periode_attestee", "source",
            "statut_verification", "source_complementaire", "remarque_verification"]
f[colonnes].sort_values(["date_mois", "nom"]).to_csv(RACINE / "data_v2" / "f_campagne.csv", sep=";",
                                                     encoding="utf-8-sig", index=False, lineterminator="\r\n")

# Controles
relu = lire(RACINE / "data_v2" / "f_campagne.csv")
print(f"f_campagne : {len(relu)} lignes | {relu['id_campagne'].nunique()} campagnes | "
      f"doublons (nom, date_mois) : {relu.duplicated(['nom', 'date_mois']).sum()}")
print(f"Statuts : {relu['statut_verification'].value_counts().to_dict()}")
jointe = ventes.merge(relu[["nom", "date_mois", "id_campagne"]], on=["nom", "date_mois"], how="left")
print(f"Test de non-duplication : ventes = {len(ventes)} | apres jointure = {len(jointe)} | "
      f"ventes en periode de campagne = {jointe['id_campagne'].notna().sum()}\n")
print(relu[["id_campagne", "nom", "date_mois", "nature", "statut_verification"]].to_string(index=False))