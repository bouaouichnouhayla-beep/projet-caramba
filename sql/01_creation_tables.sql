-- =====================================================================
-- Caramba - Entrepot de donnees : creation des 10 tables (Oracle)
-- Modele en constellation (flocon) : 2 tables de faits, 4 dimensions,
-- 4 tables de hierarchie. Source des donnees : data_v2/
-- =====================================================================

-- ---------- Hierarchie temporelle ----------
CREATE TABLE h_annee (
    annee        NUMBER(4)            CONSTRAINT pk_h_annee PRIMARY KEY
);

CREATE TABLE h_trimestriel (
    trimestre    VARCHAR2(6 CHAR)     CONSTRAINT pk_h_trimestriel PRIMARY KEY,
    annee        NUMBER(4)            NOT NULL
                 CONSTRAINT fk_trim_annee REFERENCES h_annee (annee)
);

CREATE TABLE d_periode (
    date_mois    DATE                 CONSTRAINT pk_d_periode PRIMARY KEY,
    mois         VARCHAR2(10 CHAR)    NOT NULL,
    trimestre    VARCHAR2(6 CHAR)     NOT NULL
                 CONSTRAINT fk_periode_trim REFERENCES h_trimestriel (trimestre),
    num_mois     NUMBER(2)            NOT NULL CHECK (num_mois BETWEEN 1 AND 12),
    nom_mois     VARCHAR2(10 CHAR)    NOT NULL,
    saison       VARCHAR2(10 CHAR)    NOT NULL,
    temps_fort   VARCHAR2(20 CHAR)    NOT NULL
);

-- ---------- Hierarchie geographique ----------
CREATE TABLE h_dpt_mag (
    departement  VARCHAR2(30 CHAR)    CONSTRAINT pk_h_dpt_mag PRIMARY KEY,
    region       VARCHAR2(40 CHAR)    NOT NULL
);

CREATE TABLE d_ville_mag (
    ville               VARCHAR2(30 CHAR)  CONSTRAINT pk_d_ville_mag PRIMARY KEY,
    departement         VARCHAR2(30 CHAR)  NOT NULL
                        CONSTRAINT fk_ville_dpt REFERENCES h_dpt_mag (departement),
    population          NUMBER(10),
    annee_population    NUMBER(4),
    unite_urbaine_insee VARCHAR2(60 CHAR),
    code_uu2020         VARCHAR2(5 CHAR),
    source_population   VARCHAR2(200 CHAR)
);

-- ---------- Hierarchie des types de magasin ----------
CREATE TABLE h_type_mag (
    libelle      VARCHAR2(20 CHAR)    CONSTRAINT pk_h_type_mag PRIMARY KEY,
    surface_min  NUMBER(6),
    surface_max  NUMBER(6)
);

-- ---------- Dimensions ----------
CREATE TABLE d_magasin (
    nom_site                 VARCHAR2(30 CHAR)  CONSTRAINT pk_d_magasin PRIMARY KEY,
    responsable              VARCHAR2(30 CHAR),
    adresse                  VARCHAR2(60 CHAR),
    code_postal              VARCHAR2(5 CHAR),
    ville                    VARCHAR2(30 CHAR)  NOT NULL
                             CONSTRAINT fk_mag_ville REFERENCES d_ville_mag (ville),
    libelle                  VARCHAR2(20 CHAR)  NOT NULL
                             CONSTRAINT fk_mag_type REFERENCES h_type_mag (libelle),
    premiere_vente_observee  DATE,
    derniere_vente_observee  DATE,
    date_ouverture_estimee   DATE,
    date_fermeture_estimee   DATE,
    statut_observe           VARCHAR2(40 CHAR),
    origine_info             VARCHAR2(250 CHAR)
);

CREATE TABLE d_type_bonbon (
    nom          VARCHAR2(30 CHAR)    CONSTRAINT pk_d_type_bonbon PRIMARY KEY
);

-- ---------- Table de faits 1 : ventes (grain = 1 vente) ----------
CREATE TABLE f_vente_bonbon (
    id_vente             NUMBER(10)          CONSTRAINT pk_f_vente PRIMARY KEY,
    nombre               NUMBER(10)          NOT NULL,
    poids                NUMBER(10)          NOT NULL,
    ca                   NUMBER(12,2)        NOT NULL,
    nom                  VARCHAR2(30 CHAR)   NOT NULL
                         CONSTRAINT fk_vente_produit REFERENCES d_type_bonbon (nom),
    nom_site             VARCHAR2(30 CHAR)   NOT NULL
                         CONSTRAINT fk_vente_magasin REFERENCES d_magasin (nom_site),
    date_mois            DATE                NOT NULL
                         CONSTRAINT fk_vente_periode REFERENCES d_periode (date_mois),
    source               VARCHAR2(10 CHAR)   NOT NULL
                         CONSTRAINT ck_vente_source CHECK (source IN ('ORIGINE','SIMULE')),
    qualite              VARCHAR2(10 CHAR)   NOT NULL
                         CONSTRAINT ck_vente_qualite CHECK (qualite IN ('OK','Anomalie')),
    motif_anomalie       VARCHAR2(150 CHAR),
    scenario_simulation  VARCHAR2(30 CHAR),
    modele_simulation    VARCHAR2(40 CHAR)
);

-- ---------- Table de faits 2 : objectifs (grain = magasin x annee) ----------
CREATE TABLE f_objectif_ca (
    nom_site          VARCHAR2(30 CHAR)  NOT NULL
                      CONSTRAINT fk_obj_magasin REFERENCES d_magasin (nom_site),
    annee             NUMBER(4)          NOT NULL
                      CONSTRAINT fk_obj_annee REFERENCES h_annee (annee),
    objectif_ca       NUMBER(12,2)       NOT NULL CHECK (objectif_ca > 0),
    origine_objectif  VARCHAR2(40 CHAR),
    CONSTRAINT pk_f_objectif_ca PRIMARY KEY (nom_site, annee)
);