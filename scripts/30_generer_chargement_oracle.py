"""
Genere sql/02_chargement_donnees.sql a partir des CSV de data_v2/.
Le script SQL produit vide puis recharge les 10 tables Caramba dans Oracle.
Execution (depuis la racine du projet) : python scripts/30_generer_chargement_oracle.py
"""
from pathlib import Path
import csv

RACINE = Path(__file__).resolve().parent.parent
DATA = RACINE / "data_v2"
SORTIE = RACINE / "sql" / "02_chargement_donnees.sql"

# Ordre de chargement : parents avant enfants (cles etrangeres)
TABLES = [
    "h_annee", "h_trimestriel", "d_periode",
    "h_dpt_mag", "d_ville_mag", "h_type_mag",
    "d_magasin", "d_type_bonbon",
    "f_vente_bonbon", "f_objectif_ca",
]
NUMERIQUES = {"annee", "num_mois", "population", "annee_population",
              "surface_min", "surface_max", "id_vente", "nombre",
              "poids", "ca", "objectif_ca"}
DATES = {"date_mois", "premiere_vente_observee", "derniere_vente_observee",
         "date_ouverture_estimee", "date_fermeture_estimee"}


def valeur_sql(colonne, valeur):
    if valeur is None or valeur.strip() == "":
        return "NULL"
    if colonne in NUMERIQUES:
        return valeur.strip()
    if colonne in DATES:
        return f"TO_DATE('{valeur.strip()}', 'YYYY/MM/DD')"
    return "'" + valeur.replace("'", "''") + "'"


def main():
    lignes = [
        "-- Fichier genere par scripts/30_generer_chargement_oracle.py : ne pas modifier a la main",
        "SET DEFINE OFF",
        "SET FEEDBACK OFF",
        "",
        "-- 1. Vidage (enfants avant parents)",
    ]
    for t in reversed(TABLES):
        lignes.append(f"DELETE FROM {t};")
    lignes.append("")
    comptes = {}
    for t in TABLES:
        with open(DATA / f"{t}.csv", encoding="utf-8-sig", newline="") as f:
            lecteur = csv.DictReader(f, delimiter=";")
            colonnes = [c.lower() for c in lecteur.fieldnames]
            lignes.append(f"-- 2. Chargement de {t}")
            n = 0
            for ligne in lecteur:
                valeurs = [valeur_sql(c, ligne[orig]) for c, orig in zip(colonnes, lecteur.fieldnames)]
                lignes.append(f"INSERT INTO {t} ({', '.join(colonnes)}) VALUES ({', '.join(valeurs)});")
                n += 1
            comptes[t] = n
            lignes.append("")
    lignes += ["COMMIT;", "SET FEEDBACK ON", "",
               "-- 3. Controle : nombre de lignes attendu par table"]
    lignes.append("SELECT t, attendu, reel, CASE WHEN attendu = reel THEN 'OK' ELSE 'ECART' END AS statut FROM (")
    parties = [f"  SELECT '{t}' AS t, {n} AS attendu, (SELECT COUNT(*) FROM {t}) AS reel FROM dual"
               for t, n in comptes.items()]
    lignes.append("\n  UNION ALL\n".join(parties))
    lignes.append(");")
    SORTIE.parent.mkdir(exist_ok=True)
    SORTIE.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"Fichier ecrit : {SORTIE}")
    for t, n in comptes.items():
        print(f"  {t:16s} {n:5d} lignes")
    print(f"  TOTAL            {sum(comptes.values()):5d} lignes")


if __name__ == "__main__":
    main()