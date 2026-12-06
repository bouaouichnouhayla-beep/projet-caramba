-- =====================================================================
-- Caramba - Partie HOLAP : agregats stockes (vues materialisees)
-- Detail (ROLAP)  : F_VENTE_BONBON, 5 580 ventes
-- Agregats (MOLAP): vues materialisees ci-dessous, utilisees de facon
--                   transparente par Oracle grace au QUERY REWRITE
-- Droits necessaires : CREATE MATERIALIZED VIEW, GLOBAL QUERY REWRITE
-- =====================================================================

-- ---------------------------------------------------------------------
-- MV1. CA par mois x magasin (analyses temps, magasins, regions)
-- 5 580 ventes -> 1 670 lignes. Controle : CA total 1 126 678 432
-- ---------------------------------------------------------------------
CREATE MATERIALIZED VIEW mv_ca_mois_magasin
BUILD IMMEDIATE
REFRESH COMPLETE ON DEMAND
ENABLE QUERY REWRITE
AS
SELECT v.date_mois, v.nom_site, v.source, v.qualite,
       SUM(v.ca) AS ca, SUM(v.nombre) AS nombre,
       COUNT(v.ca) AS nb_ca, COUNT(*) AS nb_ventes
FROM f_vente_bonbon v
GROUP BY v.date_mois, v.nom_site, v.source, v.qualite;

-- ---------------------------------------------------------------------
-- MV2. CA par mois x produit (analyses produits)
-- 5 580 ventes -> 1 146 lignes. Controle : CA total 1 126 678 432
-- ---------------------------------------------------------------------
CREATE MATERIALIZED VIEW mv_ca_mois_produit
BUILD IMMEDIATE
REFRESH COMPLETE ON DEMAND
ENABLE QUERY REWRITE
AS
SELECT v.date_mois, v.nom, v.source, v.qualite,
       SUM(v.ca) AS ca, SUM(v.nombre) AS nombre,
       COUNT(v.ca) AS nb_ca, COUNT(*) AS nb_ventes
FROM f_vente_bonbon v
GROUP BY v.date_mois, v.nom, v.source, v.qualite;

-- ---------------------------------------------------------------------
-- Actualisation apres un rechargement des donnees (02_chargement_donnees.sql)
-- 'C' = rafraichissement complet
-- ---------------------------------------------------------------------
-- EXEC DBMS_MVIEW.REFRESH('MV_CA_MOIS_MAGASIN', 'C');
-- EXEC DBMS_MVIEW.REFRESH('MV_CA_MOIS_PRODUIT', 'C');

-- ---------------------------------------------------------------------
-- Preuve du query rewrite : la requete porte sur F_VENTE_BONBON,
-- le plan doit afficher MAT_VIEW REWRITE ACCESS FULL | MV_CA_MOIS_MAGASIN
-- ---------------------------------------------------------------------
-- ALTER SESSION SET query_rewrite_enabled = TRUE;
-- EXPLAIN PLAN FOR
--   SELECT nom_site, SUM(ca) FROM f_vente_bonbon
--   WHERE source = 'ORIGINE' AND qualite = 'OK' GROUP BY nom_site;
-- SELECT * FROM TABLE(DBMS_XPLAN.DISPLAY);