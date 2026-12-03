# executer_chaine.py
# Relance, dans l'ordre, tous les scripts qui CONSTRUISENT data_v2 (les audits ne sont pas relances).
# S'arrete au premier script en erreur.
# Controle de reproductibilite : compare l'empreinte MD5 de chaque fichier de data_v2 avant et apres.

from pathlib import Path
import hashlib
import os
import subprocess
import sys

RACINE = Path(__file__).resolve().parent.parent
SCRIPTS = RACINE / "scripts"
DATA_V2 = RACINE / "data_v2"

CHAINE = [
    ("00_copie_v1_vers_v2.py", "Copie initiale de la V1 (n'ecrase rien)"),
    ("05_correction_paques.py", "D3 - Paques au mois du dimanche de Paques"),
    ("07_correction_magasins.py", "D5 D6 D7 - Cycle de vie des magasins, Bron_H"),
    ("09_correction_objectifs.py", "D8 - Regle uniforme des objectifs"),
    ("12_calcul_population_insee.py", "D9 - Recalcul des populations depuis l'INSEE"),
    ("13_correction_population.py", "D9 - Populations 2019 dans d_ville_mag"),
    ("15_signalement_anomalies.py", "D10 - Signalement des ventes incoherentes"),
    ("17_tracage_simulation.py", "D12 - Tracabilite de la simulation 2015"),
    ("19_integration_familles.py", "D13 - Familles de bonbons dans d_type_bonbon"),
    ("21_integration_campagnes.py", "D14 D15 D16 - Campagnes (f_campagne)"),
    ("22_classification_abc.py", "D17 D18 D19 - Classification ABC par produit et par annee"),
    ("24_calcul_couts.py", "D20 D21 - Cout total et marge brute (estimation INSEE)"),

]


def empreintes():
    return {f.name: hashlib.md5(f.read_bytes()).hexdigest() for f in sorted(DATA_V2.glob("*.csv"))}


avant = empreintes()
env = {**os.environ, "PYTHONIOENCODING": "utf-8"}

for numero, (script, role) in enumerate(CHAINE, start=1):
    print(f"[{numero}/{len(CHAINE)}] {script} : {role}")
    resultat = subprocess.run([sys.executable, str(SCRIPTS / script)], capture_output=True,
                              text=True, encoding="utf-8", errors="replace", env=env)
    if resultat.returncode != 0:
        print(f"\nECHEC de {script}. Sortie :\n{resultat.stdout}\n{resultat.stderr}")
        raise SystemExit(1)

apres = empreintes()
print("\nControle de reproductibilite (data_v2 avant / apres la chaine) :")
for nom in sorted(set(avant) | set(apres)):
    etat = "identique" if avant.get(nom) == apres.get(nom) else "MODIFIE"
    print(f"   {nom:22s} : {etat}")
nb = sum(avant.get(n) == apres.get(n) for n in apres)
print(f"\n{nb}/{len(apres)} fichiers identiques apres relance complete de la chaine")