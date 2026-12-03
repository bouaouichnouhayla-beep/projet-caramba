import csv
from pathlib import Path
from collections import Counter
ROOT = Path(__file__).resolve().parent

def lire(nom):
    with (ROOT / nom).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))

def index(lignes, *champs):
    resultat = {}
    for ligne in lignes:
        cle = tuple(ligne[c] for c in champs)
        if cle in resultat:
            raise ValueError(f"Clé en double : {cle}")
        resultat[cle] = ligne
    return resultat

def main():
    ventes = lire("f_vente_bonbon.csv")
    index(ventes, "id_vente")
    familles = index(lire("enrichissement/familles.csv"), "nom")
    campagnes = index(lire("enrichissement/campagnes_mensuelles.csv"), "nom", "mois")
    produits = index(lire("d_type_bonbon.csv"), "nom")
    calendrier = index(lire("d_periode.csv"), "mois")
    if familles.keys() != produits.keys():
        raise ValueError("Écart entre les libellés de produits et de familles")
    for produit, mois in campagnes:
        if (produit,) not in produits or (mois,) not in calendrier:
            raise ValueError(f"Campagne non rattachée : {produit}, {mois}")
    mois_fr = "janv févr mars avr mai juin juil août sept oct nov déc".split()
    resultat = []
    for v in ventes:
        nom, mois = v["nom"], v["mois"]
        if (mois,) not in calendrier:
            raise ValueError(f"Mois inconnu : {mois}")
        m, a = mois.split("-")
        date = f"{2000+int(a):04d}-{mois_fr.index(m)+1:02d}-01"
        c = campagnes.get((nom, mois), {})
        resultat.append(dict(id_vente=v["id_vente"], nom=nom,
            famille=familles[(nom,)]["famille"], nom_site=v["nom_site"],
            mois=mois, date_mois=date, nombre=v["nombre"], poids=v["poids"],
            CA=v["CA"], id_campagne=c.get("id_campagne", ""),
            campagne=c.get("campagne", "Aucune campagne recensée"), nature=c.get("nature", "")))
    sortie = ROOT / "enrichissement/ventes_enrichies.csv"
    with sortie.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(resultat[0]), delimiter=";")
        w.writeheader()
        w.writerows(resultat)
    print(len(resultat), "ventes ; CA =",sum(int(v["CA"]) for v in resultat))
    print(Counter(v["campagne"] for v in resultat))

if __name__ == "__main__":
    main()

