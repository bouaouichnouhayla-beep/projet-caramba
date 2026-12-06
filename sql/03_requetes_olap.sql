-- =====================================================================
-- Caramba - Requetes decisionnelles OLAP (Oracle)
-- Perimetre : ventes historiques (source = 'ORIGINE', qualite = 'OK')
-- Resultats verifies contre data_v2 (scripts Python)
-- =====================================================================

-- ---------------------------------------------------------------------
-- Q1. ROLLUP - CA par annee et region, avec sous-totaux (2013-2014)
-- Operation OLAP : roll-up le long des hierarchies temps et geographie
-- Navigation dans le flocon : vente > periode > trimestre (annee)
--                             vente > magasin > ville > departement (region)
-- Controle : sous-totaux 72,98 M (2013) et 68,54 M (2014), total 141,52 M
-- ---------------------------------------------------------------------
SELECT CASE WHEN GROUPING(t.annee) = 1 THEN 'TOTAL' ELSE TO_CHAR(t.annee) END AS annee,
       CASE WHEN GROUPING(t.annee) = 1 THEN 'TOTAL GENERAL'
            WHEN GROUPING(h.region) = 1 THEN 'Sous-total annee'
            ELSE h.region END AS region,
       ROUND(SUM(v.ca) / 1e6, 2) AS ca_millions
FROM f_vente_bonbon v
JOIN d_periode     p ON p.date_mois   = v.date_mois
JOIN h_trimestriel t ON t.trimestre   = p.trimestre
JOIN d_magasin     m ON m.nom_site    = v.nom_site
JOIN d_ville_mag   w ON w.ville       = m.ville
JOIN h_dpt_mag     h ON h.departement = w.departement
WHERE v.source = 'ORIGINE' AND v.qualite = 'OK'
  AND t.annee IN (2013, 2014)
GROUP BY ROLLUP (t.annee, h.region)
ORDER BY t.annee, h.region;

-- ---------------------------------------------------------------------
-- Q2. CUBE - CA 2014 par type de magasin et saison, toutes combinaisons
-- Operation OLAP : cube complet (permet le pivot type x saison)
-- Controle : total 68,54 M ; hypermarches 29,52 M ; automne 24,67 M
-- ---------------------------------------------------------------------
SELECT CASE WHEN GROUPING(m.libelle) = 1 THEN 'TOUS TYPES' ELSE m.libelle END AS type_magasin,
       CASE WHEN GROUPING(p.saison) = 1 THEN 'TOUTES SAISONS' ELSE p.saison END AS saison,
       ROUND(SUM(v.ca) / 1e6, 2) AS ca_millions
FROM f_vente_bonbon v
JOIN d_periode p ON p.date_mois = v.date_mois
JOIN d_magasin m ON m.nom_site  = v.nom_site
WHERE v.source = 'ORIGINE' AND v.qualite = 'OK'
  AND EXTRACT(YEAR FROM v.date_mois) = 2014
GROUP BY CUBE (m.libelle, p.saison)
ORDER BY GROUPING(m.libelle), m.libelle, GROUPING(p.saison), p.saison;

-- ---------------------------------------------------------------------
-- Q3. GROUPING SETS - CA 2014 par produit ET par temps fort (separement)
-- Operation OLAP : agregats cibles, sans le croisement produit x temps fort
-- Controle : Dragibus 14,56 M ; Arlequin 13,75 M ; Noel 2,63 M
-- ---------------------------------------------------------------------
SELECT CASE WHEN GROUPING(v.nom) = 0 THEN 'Produit' ELSE 'Temps fort' END AS axe,
       COALESCE(v.nom, p.temps_fort) AS valeur,
       ROUND(SUM(v.ca) / 1e6, 2) AS ca_millions
FROM f_vente_bonbon v
JOIN d_periode p ON p.date_mois = v.date_mois
WHERE v.source = 'ORIGINE' AND v.qualite = 'OK'
  AND EXTRACT(YEAR FROM v.date_mois) = 2014
GROUP BY GROUPING SETS ((v.nom), (p.temps_fort))
ORDER BY axe, ca_millions DESC;