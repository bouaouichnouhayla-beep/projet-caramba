# 00_copie_v1_vers_v2.py
# Copie les fichiers du 1er camarade (data_v1) vers notre version de travail (data_v2).
# Ne modifie jamais data_v1 et n'ecrase jamais un fichier deja present dans data_v2.

from pathlib import Path
import shutil
import hashlib

RACINE = Path(__file__).resolve().parent.parent   # dossier projet_caramba
SOURCE = RACINE / "data_v1"
CIBLE = RACINE / "data_v2"


def empreinte(fichier):
    """Calcule l'empreinte MD5 : deux fichiers identiques ont la meme empreinte."""
    return hashlib.md5(fichier.read_bytes()).hexdigest()


fichiers = sorted(SOURCE.glob("*.csv"))
print(f"{len(fichiers)} fichiers trouves dans data_v1\n")

# Copie
for f in fichiers:
    destination = CIBLE / f.name
    if destination.exists():
        print(f"DEJA PRESENT, non ecrase : {f.name}")
        continue
    shutil.copy2(f, destination)
    print(f"Copie : {f.name}")

# Verification
print("\nVerification des empreintes :")
nb_ok = 0
for f in fichiers:
    destination = CIBLE / f.name
    identique = destination.exists() and empreinte(f) == empreinte(destination)
    nb_ok += identique
    print(f"  {'OK    ' if identique else 'ERREUR'} {f.name}")

print(f"\n{nb_ok}/{len(fichiers)} fichiers identiques")