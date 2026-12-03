# 01_audit_inventaire.py
# Phase 2 - Audit : compare la structure des fichiers originaux (professeur) et de la V1 (1er camarade).
# Lecture seule : aucun fichier n'est modifie.

from pathlib import Path
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
ORIG = RACINE / "data_originales"
V1 = RACINE / "data_v1"


def lire(chemin):
    """Lit un CSV Caramba : separateur ';', encodage tolerant au BOM, tout en texte."""
    return pd.read_csv(chemin, sep=";", encoding="utf-8-sig", dtype=str)


noms = sorted({f.name for f in ORIG.glob("*.csv")} | {f.name for f in V1.glob("*.csv")})

for nom in noms:
    print("=" * 70)
    print(nom)
    print("=" * 70)
    f_orig, f_v1 = ORIG / nom, V1 / nom

    if not f_orig.exists():
        df = lire(f_v1)
        print(f"  NOUVEAU FICHIER (absent chez le professeur)")
        print(f"  V1 : {len(df)} lignes, colonnes = {list(df.columns)}")
        print(f"  Valeurs manquantes : {df.isna().sum()[df.isna().sum() > 0].to_dict() or 'aucune'}")
        continue
    if not f_v1.exists():
        print("  ABSENT DE LA V1")
        continue

    o, v = lire(f_orig), lire(f_v1)
    print(f"  Lignes   : original = {len(o)} | V1 = {len(v)} | ecart = {len(v) - len(o):+d}")
    print(f"  Colonnes communes   : {[c for c in o.columns if c in v.columns]}")
    print(f"  Colonnes AJOUTEES   : {[c for c in v.columns if c not in o.columns] or 'aucune'}")
    print(f"  Colonnes SUPPRIMEES : {[c for c in o.columns if c not in v.columns] or 'aucune'}")
    manq = v.isna().sum()
    print(f"  Valeurs manquantes V1 : {manq[manq > 0].to_dict() or 'aucune'}")