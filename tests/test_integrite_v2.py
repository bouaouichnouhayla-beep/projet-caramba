# test_integrite_v2.py
# Phase 6 - Tests d'integrite globaux de Caramba V2 (lecture seule).
# Perimetre D22 : V1 corrigee (D1 a D12), 2 tables de faits.
# Verifie : cles primaires (grain), cles etrangeres, domaines de valeurs, conservation des ventes initiales.
# Code de sortie 1 si au moins un test echoue.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
V2 = RACINE / "data_v2"


def lire(dossier, nom):
    return pd.read_csv(RACINE / dossier / nom, sep=";", encoding="utf-8-sig", dtype=str)


t = {f.stem: lire("data_v2", f.name) for f in sorted(V2.glob("*.csv"))}
resultats = []


def test(categorie, description, ok, detail=""):
    resultats.append((categorie, description, bool(ok), detail))


# 0. Perimetre : exactement les 10 tables attendues
ATTENDUES = {"f_vente_bonbon", "f_objectif_ca", "d_type_bonbon", "d_magasin", "d_periode", "d_ville_mag",
             "h_type_mag", "h_dpt_mag", "h_trimestriel", "h_annee"}
test("Perimetre", "data_v2 contient exactement les 10 tables attendues", set(t) == ATTENDUES,
     f"en trop : {sorted(set(t) - ATTENDUES) or 'aucune'}, manquantes : {sorted(ATTENDUES - set(t)) or 'aucune'}")

# 1. Cles primaires : unicite et absence de valeur vide (= granularite de chaque table)
CLES_PRIMAIRES = {
    "f_vente_bonbon": ["id_vente"],
    "f_objectif_ca": ["nom_site", "annee"],
    "d_type_bonbon": ["nom"],
    "d_magasin": ["nom_site"],
    "d_periode": ["date_mois"],
    "d_ville_mag": ["ville"],
    "h_type_mag": ["libelle"],
    "h_dpt_mag": ["departement"],
    "h_trimestriel": ["trimestre"],
    "h_annee": ["annee"],
}
for table, cle in CLES_PRIMAIRES.items():
    df = t[table]
    vides = int(df[cle].isna().any(axis=1).sum())
    doublons = int(df.duplicated(cle).sum())
    test("Cle primaire", f"{table} ({', '.join(cle)})", vides == 0 and doublons == 0,
         f"{len(df)} lignes, {doublons} doublon(s), {vides} cle(s) vide(s)")

# 2. Cles etrangeres : toute valeur doit exister dans la table referencee
CLES_ETRANGERES = [
    ("f_vente_bonbon", "nom", "d_type_bonbon", "nom"),
    ("f_vente_bonbon", "nom_site", "d_magasin", "nom_site"),
    ("f_vente_bonbon", "date_mois", "d_periode", "date_mois"),
    ("f_objectif_ca", "nom_site", "d_magasin", "nom_site"),
    ("f_objectif_ca", "annee", "h_annee", "annee"),
    ("d_magasin", "ville", "d_ville_mag", "ville"),
    ("d_magasin", "libelle", "h_type_mag", "libelle"),
    ("d_ville_mag", "departement", "h_dpt_mag", "departement"),
    ("d_periode", "trimestre", "h_trimestriel", "trimestre"),
    ("h_trimestriel", "annee", "h_annee", "annee"),
]
for enfant, col, parent, col_p in CLES_ETRANGERES:
    orphelins = sorted(set(t[enfant][col].dropna()) - set(t[parent][col_p]))
    vides = int(t[enfant][col].isna().sum())
    test("Cle etrangere", f"{enfant}.{col} -> {parent}.{col_p}", not orphelins and vides == 0,
         f"orphelins : {orphelins[:5] or 'aucun'}, vides : {vides}")

# 3. Domaines de valeurs
v = t["f_vente_bonbon"]
test("Domaine", "source dans {ORIGINE, SIMULE}", set(v["source"]) <= {"ORIGINE", "SIMULE"}, str(sorted(set(v["source"]))))
test("Domaine", "qualite dans {OK, Anomalie}", set(v["qualite"]) <= {"OK", "Anomalie"}, str(sorted(set(v["qualite"]))))
test("Domaine", "SIMULE uniquement en 2015",
     set(v.loc[v["source"] == "SIMULE", "date_mois"].str[:4]) == {"2015"}
     and "2015" not in set(v.loc[v["source"] == "ORIGINE", "date_mois"].str[:4]))
for col in ["nombre", "poids", "CA"]:
    num = pd.to_numeric(v[col], errors="coerce")
    test("Domaine", f"f_vente_bonbon.{col} numerique et >= 0", num.notna().all() and (num >= 0).all(),
         f"min = {num.min()}")
obj = pd.to_numeric(t["f_objectif_ca"]["objectif_ca"], errors="coerce")
test("Domaine", "f_objectif_ca.objectif_ca numerique et > 0", obj.notna().all() and (obj > 0).all())

# 4. Conservation des ventes initiales
orig = lire("data_originales", "f_vente_bonbon.csv")
per = t["d_periode"][["mois", "date_mois"]]
o = orig.merge(per, on="mois", how="left")
m = o.merge(v[v["source"] == "ORIGINE"], on="id_vente", suffixes=("_o", "_v2"))
identiques = all((m[c + "_o"] == m[c + "_v2"]).all() for c in ["nombre", "poids", "CA", "nom", "nom_site", "date_mois"])
test("Conservation", "Les ventes initiales sont toutes presentes et identiques",
     len(m) == len(orig) == (v["source"] == "ORIGINE").sum() and identiques,
     f"{len(m)}/{len(orig)} ventes comparees")

# Rapport
rapport = pd.DataFrame(resultats, columns=["categorie", "test", "ok", "detail"])
for cat, g in rapport.groupby("categorie", sort=False):
    print(f"\n{cat} ({g['ok'].sum()}/{len(g)})")
    for _, r in g.iterrows():
        print(f"   [{'OK' if r['ok'] else 'ECHEC'}] {r['test']}" + (f"  - {r['detail']}" if r["detail"] else ""))
nb_ok, nb = int(rapport["ok"].sum()), len(rapport)
print(f"\nRESULTAT : {nb_ok}/{nb} tests reussis")
if nb_ok < nb:
    raise SystemExit(1)