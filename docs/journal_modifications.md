# Journal des modifications - Caramba V2

Base de developpement : data_v1 (version V1), copiee dans data_v2 par scripts/00_copie_v1_vers_v2.py.
Reference de controle : data_originales (fichiers initiaux), jamais modifiee.

## Phase 1 - Organisation
- Arborescence creee dans C:\Users\PC\projet_caramba (hors OneDrive).
- data_v2 cree par script : 10/10 fichiers identiques a data_v1 (empreinte MD5).

## Phase 2 - Audit de la V1 (lecture seule)

| Script | Controle | Resultat |
|---|---|---|
| 01_audit_inventaire.py | Structure originaux vs V1 | 5 enrichissements presents, 1 nouveau fichier (f_objectif_ca) |
| 02_audit_ventes.py | Integrite des ventes | 4970/4970 ventes initiales identiques ; 610 ventes SIMULE, toutes en 2015 |
| 03_audit_hierarchie_temps.py | Hierarchie mois > trimestre > annee | Rupture dans les donnees initiales (trimestres 2015 absents), corrigee par la V1 |
| 04_audit_saisons_evenements.py | Saisons et temps forts | Saisons coherentes ; Paques toujours fixe en avril |

Faits importants :
- Les donnees historiques couvrent 2000-2014. L'annee 2015 est entierement simulee.

## Decisions validees

| N | Decision | Justification |
|---|---|---|
| D1 | Analyses historiques et ABC limitees a 2000-2014 | 2015 = 100 % simule (colonne source) |
| D2 | Saisons : convention meteorologique conservee | Hiver = dec-fev, etc. ; adaptee a une maille mensuelle |
| D3 | Paques rattache au mois du dimanche de Paques | Fete mobile ; date calculee avec dateutil.easter |
| D4 | "Vacances d'ete" conserve comme temps fort | Periode commerciale mensuelle, distincte de l'enrichissement vacances scolaires (non retenu) |

## Phase 3 - Corrections appliquees a data_v2

| Script | Fichier | Modification | Lignes |
|---|---|---|---|
| 05_correction_paques.py | d_periode.csv | temps_fort : Paques deplace en mars pour 2002, 2005, 2008, 2013 | 8 |

## Mise a jour - Audit et correction des magasins

### Audit (06_audit_magasins.py, lecture seule)
- Bron_H : 666 ventes historiques (13,4 % des ventes et du CA) pointent vers un magasin absent
  du referentiel initial (rupture d'integrite referentielle). La V1 l'a ajoute.
- Valeurs de Bron_H en V1 : responsable et adresse "Non renseigne" ; Lyon / 69500 / hypermarche deduits du nom.
- Dates premiere/derniere vente de la V1 calculees AVEC 2015 simule (18/18 magasins).
- Statut "Ferme" (4 magasins) deduit de l'arret des ventes ; "Ouverture_2015" (6 magasins)
  deduit uniquement des ventes simulees.
- 6 magasins du referentiel n'ont aucune vente historique : la simulation 2015 leur cree une activite.

### Decisions validees

| N | Decision | Justification |
|---|---|---|
| D5 | Bron_H conserve ; geographie marquee comme deduite (colonne origine_info) | Le supprimer ferait perdre 13,4 % de l'historique ; deduction appuyee sur la convention de nommage (Bron_E, Bron_S = Lyon 69500 ; suffixe _H = hypermarche) |
| D6 | Dates observees recalculees sur les seules ventes ORIGINE | Une date observee ne peut pas reposer sur des donnees simulees |
| D7 | Statut observe (Actif en 2014 / Sans vente apres AAAA/MM / Aucune vente historique) ; dates renommees date_ouverture_estimee, date_fermeture_estimee | Une absence de ventes ne prouve pas une fermeture |

### Correction (07_correction_magasins.py)
- Entree : data_v1/d_magasin.csv (intact). Sortie : data_v2/d_magasin.csv. Script rejouable.
- 18 lignes conservees, 6 colonnes d'origine inchangees.
- Colonnes remplacees : premiere_vente, derniere_vente, date_ouverture, date_fermeture, statut
  -> premiere_vente_observee, derniere_vente_observee, date_ouverture_estimee,
     date_fermeture_estimee, statut_observe, origine_info.
- Controle : 0 date issue de la simulation 2015.

## Mise a jour - Audit et correction des objectifs commerciaux

### Audit (08_audit_objectifs.py, lecture seule)
- Grain : 1 magasin x 1 annee (0 doublon) ; cles valides vers d_magasin et h_annee.
- Modele en constellation : grain different de f_vente_bonbon (produit x magasin x mois).
  Toute comparaison CA / objectif se fait apres agregation des ventes au niveau magasin x annee.
- Regle verifiee : objectif(N) = CA historique(N-1) x 1,03, arrondi au millier (133/133 en V1).
- Aucun objectif ne repose sur la simulation 2015.
- Exclusions implicites non documentees en V1 : annee suivant l'ouverture (3 cas)
  et derniere annee de ventes (4 cas, biais d'anticipation).
- 84/140 objectifs reposent sur une annee de reference ou certains mois n'ont aucune vente
  (caracteristique des donnees, et non un signe de fermeture).

### Decision validee

| N | Decision | Justification |
|---|---|---|
| D8 | Regle uniforme : objectif si ventes historiques en N-1 et activite observee en N (2015 : CA 2014 suffit) | Supprime le biais d'anticipation ; regle appliquee de facon coherente a tous les magasins |

### Correction (09_correction_objectifs.py)
- Entree : data_v1/f_objectif_ca.csv (intact). Sortie : data_v2/f_objectif_ca.csv. Script rejouable.
- 133 objectifs V1 reproduits a l'identique + 7 ajoutes (colonne origine_objectif).
- Controle (08 relance) : 140/140 conformes ; 12 couples sans objectif, tous sans annee N-1.
- Limite : le taux d'atteinte n'est un fait que pour 2001-2014 ; en 2015, c'est un scenario (CA simule).

## Mise a jour - Attribution des documents

| Document | Auteur | Contenu |
|---|---|---|
| docs/Synthese_enrichissement.pdf | V1 | Resume de la V1 (10 fichiers charges dans Oracle) |
| docs/Guide_enrichissement_Caramba.pdf | referentiels externes | Guide de reproduction des familles et campagnes |
| references/reproduire.py | referentiels externes | Script cite dans le Guide |

Elements de la Synthese a verifier : doublons de Guimauve en decembre consideres comme
"reassorts de Noel" (hypothese non retenue d'office), anomalie Langue de chat / La_pause_bonbon 2007.

## Mise a jour - Audit et correction de la population (enrichissement n4)

### Audit (10_audit_population.py, lecture seule)
- Hierarchie ville -> departement -> region complete ; aucun departement d'origine modifie.
- Population non sourcee precisement dans la V1 ; Vannes en 2022, les 8 autres villes en 2019.
- La population est un attribut NON ADDITIF de la dimension Ville : le CA par habitant
  se calcule au grain de la ville (Lyon a 3 magasins).

### Sources officielles telechargees (references/insee/)
- Populations legales 2019, France hors Mayotte : https://www.insee.fr/fr/statistiques/6011070
  (ensemble.zip -> donnees_communes.csv, colonne PMUN = population municipale)
- Base des unites urbaines 2020, geographie au 01/01/2021, mise en ligne le 21/03/2025 :
  https://www.insee.fr/fr/information/4802589 (UU2020_au_01-01-2021.zip, lue avec le moteur calamine)
- Le dossier fonds_uu2020_2021 (fonds de cartes) n'est pas utilise.

### Recalcul (11_inspection_insee.py, 12_calcul_population_insee.py)
- Methode : population de l'unite urbaine = somme des PMUN 2019 de ses communes (jointure sur CODGEO).
- Piege traite : Paris, Lyon et Marseille sont publies par arrondissement municipal
  (751xx, 6938x, 132xx) ; rattaches aux codes communaux 75056, 69123, 13055.
- Controles : 0 commune sans population ; 9/9 unites urbaines avec le nombre officiel de communes.
- Resultat : 7/9 villes identiques a la V1 a l'unite pres ; Paris -5 631 (-0,05 %),
  Vannes -1 934 (valeur 2022 dans la V1).
- Hypothese non prouvee pour Paris : version de la base UU anterieure a la correction INSEE de 2023.

### Decision validee

| N | Decision | Justification |
|---|---|---|
| D9 | Les 9 populations proviennent du recalcul INSEE 2019 ; ajout de code_uu2020 et source_population | Meme annee, meme source, calcul reproductible |

### Correction (13_correction_population.py)
- Entree : data_v1/d_ville_mag.csv (intact) + references/insee/population_uu2020_pmun2019_calculee.csv.
- Sortie : data_v2/d_ville_mag.csv. 2 villes modifiees (Paris, Vannes) ; annee 2019 pour les 9.
- Limite : population 2019 utilisee pour des ventes 2000-2014 (approximation acceptable
  pour comparer les villes entre elles, pas pour une analyse d'evolution).

## Mise a jour - Qualite des ventes historiques

### Audit (14_audit_qualite_ventes.py, lecture seule)

Ventes repetees (cle produit x magasin x mois) :
- 63 lignes en 27 groupes (18 paires, 9 triplets) ; 100 % Guimauve, 100 % en decembre.
- Identifiants distincts, valeurs differentes (0 ligne strictement identique), ratios normaux.
- Ce sont des ventes distinctes, PAS des doublons techniques. Elles sont toutes conservees.
- L'explication "reassorts de Noel" (Synthese de la V1) n'est pas prouvee par les donnees :
  on ecrit "plusieurs ventes enregistrees le meme mois, cause inconnue".
- Consequence de modelisation : le grain de f_vente_bonbon est la LIGNE DE VENTE ;
  la cle primaire est id_vente (le trio produit-magasin-mois n'est pas unique).

Anomalie Langue de chat / La_pause_bonbon 2007 :
- 4 regles basees sur la mediane des ventes historiques :
  R1 valeurs nulles ; R2 volume < 50 % de la mediane (50 000) ;
  R3 prix unitaire (CA/nombre) a plus de 10 % de la mediane (4,0442) ;
  R4 poids unitaire (poids/nombre) a plus de 50 % de la mediane (0,02005).
- Resultat : exactement 8 lignes sur 4 970, toutes Langue de chat a La_pause_bonbon, mars a octobre 2007.
- Indices d'une anomalie (et non d'une vraie baisse d'activite) : prix unitaire divise par 10,
  volumes divises par 10, 100 ou 1 000, 3 ventes a zero, puis retour a la normale en novembre ;
  les 8 lignes sont regroupees a la fin des ventes historiques (ajout probable apres coup).
- Impact sans traitement : CA 2007 de ce couple = 225 055 contre environ 1,8 million en 2005-2006.

### Decisions validees

| N | Decision | Justification |
|---|---|---|
| D10 | Les 8 lignes sont conservees, valeurs inchangees, et signalees (colonnes qualite et motif_anomalie) | Ni suppression ni invention ; filtre reversible (qualite = 'OK') dans les analyses |
| D11 | Objectif 2008 de La_pause_bonbon conserve (8 361 000) | Les lignes signalees ne pesent que 0,28 % du CA 2007 ; les ventes reellement manquantes ne peuvent pas etre estimees sans inventer |

### Correction (15_signalement_anomalies.py)
- Entree : data_v1/f_vente_bonbon.csv (intact). Sortie : data_v2/f_vente_bonbon.csv. Script rejouable.
- 5 580 lignes conservees ; colonnes d'origine identiques valeur par valeur.
- Qualite : ORIGINE = 8 Anomalie / 4 962 OK ; SIMULE = 0 Anomalie / 610 OK.
- Limite : l'objectif 2008 de La_pause_bonbon repose sur une annee 2007 incomplete pour Langue de chat ;
  a rappeler lors de l'analyse des objectifs.

## Mise a jour - Audit et tracabilite de la simulation 2015 (enrichissement n5)

### Audit (16_audit_simulation.py, lecture seule)
Methode retrouvee par comparaison ligne a ligne ("signature" : produit, mois, nombre, poids, CA) :
100 % des 610 lignes simulees sont des copies exactes de ventes historiques.

| Groupe | Magasins | Modele copie |
|---|---|---|
| Reconduction (8 magasins actifs en 2014) | Bastille_E, Bonbons_bordeaux, Bron_H, Bubble_bonbon, Cassis_E, Cassis_H, La_pause_bonbon, Roubaix_H | Leur propre annee 2014 |
| Ouverture simulee (hypermarche) | Bordeaux_H, Nantes_h | Roubaix_H 2014 |
| Ouverture simulee (supermarche) | Bron_S, Rennes_S | Bonbons_bordeaux 2014 |
| Ouverture simulee (confiserie) | Le_bon_thabor | La_pause_bonbon 2014 |
| Ouverture simulee (superette) | Strasbourg_supp | Neuilly_Sup 2012 |

Consequences :
- Perimetre constant : 2015 = 2014 a l'identique (evolution 0 % par magasin).
- CA simule 2015 = 123 338 787 contre 68 544 770 en 2014 (+79,9 %) : hausse entierement due
  aux 6 ouvertures (271 lignes, 54 794 017, soit 44 % du CA simule).
- Ouvertures au niveau d'un magasin mature des janvier ; clones identiques
  (Bordeaux_H = Nantes_h ; Bron_S = Rennes_S). Le choix des modeles n'est pas documente par la V1.

### Decision validee

| N | Decision | Justification |
|---|---|---|
| D12 | Simulation conservee ; ajout de scenario_simulation (Historique / Reconduction 2014 / Ouverture simulee) et modele_simulation | Scenario naif mais lisible ; methode desormais tracee ligne par ligne ; separation perimetre constant / ouvertures |

### Correction (17_tracage_simulation.py)
- A executer APRES 15_signalement_anomalies.py (le script 15 repart de data_v1).
- Modeles recalcules par comparaison (aucune correspondance codee a la main) ; arret si 0 ou plusieurs modeles.
- 5 580 lignes ; colonnes existantes identiques ; ORIGINE = Historique (4 970) ;
  SIMULE = Reconduction 2014 (339) + Ouverture simulee (271).

## Bilan des phases 2 et 3 (audit et corrections de la V1)
- Decisions D1 a D12 validees.
- Aucune vente historique modifiee ni supprimee (prouve a chaque etape).
- Ordre d'execution des scripts de correction : 00 -> 05 -> 07 -> 09 -> 12 -> 13 -> 15 -> 17
  (scripts 01, 02, 03, 04, 06, 08, 10, 11, 14, 16 : audits en lecture seule).

## Phase 4 - Integration des familles de bonbons (enrichissement n7)

### Choix d'integration
- Le script de reference (references/reproduire.py) produit une table a plat (ventes_enrichies.csv)
  a partir des fichiers initiaux. On ne la reprend pas : elle ne respecte pas le modele en etoile
  et perdrait les corrections de la V2. On reprend ses referentiels (familles.csv, campagnes_mensuelles.csv).
- La famille devient un attribut de la dimension produit : hierarchie Produit -> Famille.
- Distinction : type de bonbon (produit vendu) / famille (categorie technique, stable) /
  classe ABC (classement commercial, variable selon l'annee, Phase 5).

### Audit (18_audit_familles.py, lecture seule)
- 9 lignes, 0 doublon, aucune valeur manquante ; 9/9 libelles identiques a d_type_bonbon et aux ventes.

### Verification des sources (lecture des pages, 03/12/2026)

| Produit | Famille | Constat | Statut retenu |
|---|---|---|---|
| Malabar | Bubble-gums | Page fabricant : chewing-gum, titre "Bubble gum" | Confirme par le fabricant |
| Dragibus | Drageifies | FAQ Haribo : rubrique des drageifies | Confirme par le fabricant |
| Fraise tagada | Gelifies aeres | FAQ Haribo : Tagada parmi les gelifies aeres | Confirme par le fabricant |
| Arlequin | Bonbons acidules | Page fabricant : bonbon Lutti aux gouts acidules (format non precise) | Confirme par le fabricant |
| Carambar, Krema | Pates a macher | Page service conso : pas de classement explicite, seulement "la texture de la pate a macher" | Confirme indirectement |
| Guimauve | Guimauves | Libelle du TP | Deduit du libelle |
| Reglis, Langue de chat | A confirmer | Libelles trop vagues pour identifier le produit | A confirmer |

Limite : pages consultees en 2026 pour des ventes 2000-2014 (acceptable : la famille d'un produit est stable).

### Decision validee

| N | Decision | Justification |
|---|---|---|
| D13 | Ajout de famille, statut_famille et source_famille dans d_type_bonbon | Niveau de certitude verifie conserve dans la donnee ; "A confirmer" maintenu |

### Integration (19_integration_familles.py)
- Entree : data_v1/d_type_bonbon.csv (intact) + references/familles.csv. Sortie : data_v2/d_type_bonbon.csv.
- 9 produits conserves dans le meme ordre ; statuts : 4 confirmes par le fabricant, 2 indirectement,
  1 deduit du libelle, 2 a confirmer.
- Ajoute a la chaine : ordre officiel 00 -> 05 -> 07 -> 09 -> 12 -> 13 -> 15 -> 17 -> 19
  (executer_chaine.py ; relance complete : 10/10 fichiers identiques).

## Phase 4 - Integration des campagnes publicitaires (enrichissement n6)

### Audit (20_audit_campagnes.py, lecture seule)
- 6 lignes, 5 campagnes (BLG12 couvre 2 mois) ; aucune valeur manquante.
- 0 doublon (nom, mois) : au plus une campagne par produit et par mois.
- Produits et mois tous rattaches aux dimensions ; periode : mars 2011 -> mars 2013.
- Jointure avec les ventes : 5 580 lignes avant = 5 580 apres (aucune duplication) ;
  25 ventes en periode de campagne (chiffre identique au Guide), toutes historiques et OK.

### Verification des sources (03/12/2026)

| Campagne | Mois | Constat | Statut retenu |
|---|---|---|---|
| HAL12 | oct-12 | Document cite : pub TV Halloween du 3 au 31 octobre 2012, offre promotionnelle | Confirmee par la source citee |
| JO12 | juin-12 | Page citee : film "J.O." diffuse en juin 2012 | Confirmee par la source citee |
| FIN13 | mars-13 | Source citee (Le Monde) non consultable ; operation couverte par d'autres medias (annonce ~21/03, revelation 25/03/2013) | Confirmee par d'autres sources |
| MAB11 | mars-11 | Source citee (La Depeche) non consultable ; premiere pub TV avec Mabulle datee du 16/03/2011 | Confirmee par d'autres sources |
| BLG12 | avr-12 | Video YouTube non consultable ; un blog du 17/03/2012 annonce la saison 2 du concours au 1er avril 2012 | Confirmee par d'autres sources |
| BLG12 | mars-12 | La meme source situe le debut au 1er avril, ce qui contredit "du 1er mars au 30 avril" | Non verifiee |

Points d'interpretation :
- Campagnes simultanees a des temps forts : HAL12 (Halloween), BLG12 avril et FIN13 (Paques ;
  pour FIN13, revele par la correction D3). Effet campagne et effet evenement non separables.
- JO12 ne concerne qu'une vente dans un seul magasin : aucune conclusion possible.
- Absence de campagne recensee ne signifie pas absence de campagne.
- Une hausse des ventes pendant une campagne ne prouve pas que la campagne en est la cause.

### Decisions validees

| N | Decision | Justification |
|---|---|---|
| D14 | Table de faits sans mesure f_campagne (grain produit x mois), reliee aux dimensions Produit et Periode ; f_vente_bonbon non modifiee | Modele en constellation ; aucune duplication possible des ventes, meme avec plusieurs campagnes |
| D15 | BLG12 mars 2012 conservee avec le statut "Non verifiee" | Statut par mois ; exclusion possible par filtre |
| D16 | MAB11 : nature corrigee en "Nouvelle mascotte" ; valeur d'origine tracee dans remarque_verification | Malabar existait deja : il s'agissait d'une nouvelle mascotte (Mabulle) |

### Integration (21_integration_campagnes.py)
- Entree : references/campagnes_mensuelles.csv (intact) + data_v2/d_periode.csv. Sortie : data_v2/f_campagne.csv.
- Colonnes : id_campagne, nom, date_mois, campagne, nature, periode_attestee, source,
  statut_verification, source_complementaire, remarque_verification.
- Statuts : 3 confirmees par d'autres

## Phase 5 - Classification ABC (enrichissement n8, notre enrichissement)

### Methode
- Grain : 1 produit x 1 annee, 2000 a 2014 (ventes historiques uniquement).
- Pour chaque annee : CA par produit, tri decroissant, part du CA, part cumulee, part cumulee AVANT le produit.
- Seuils : A = premiers 80 % du CA cumule, B = 15 % suivants, C = 5 % restants.
- Table dediee data_v2/f_abc_produit_annee.csv (et non une colonne de d_type_bonbon) :
  la classe change selon l'annee. C'est aussi une table d'agregat pre-calcule (utile pour HOLAP).
- Egalite de CA : departage par ordre alphabetique (resultat deterministe).

### Decisions validees

| N | Decision | Justification |
|---|---|---|
| D17 | Regle du "cumul avant" : A si cumul avant le produit < 80 %, B si < 95 %, sinon C | Le produit qui franchit le seuil reste dans la classe superieure ; la classe A couvre toujours au moins 80 % du CA |
| D18 | Calcul sur les ventes historiques (ORIGINE) de qualite OK | Coherent avec D1 (2015 simule) et D10 (anomalies exclues des analyses) |
| D19 | Une ligne par produit et par annee ; produit sans vente = "Non vendu" | Evolution de chaque produit lisible sur toute la periode |

Comparaison des regles sur les donnees (9 produits) : "cumul avant" donne typiquement 6 A / 2 B / 1 C,
"cumul apres" 5 A / 2 B / 2 C ; avec "cumul apres", la classe A peut representer moins de 80 % du CA.

### Calcul (22_classification_abc.py)
- Sortie : data_v2/f_abc_produit_annee.csv ; colonnes : nom, annee, CA, rang, part_CA_pct,
  part_cumulee_avant_pct, part_cumulee_pct, classe_abc.
- Controles : 135 lignes (9 x 15), 0 doublon, CA identique aux ventes historiques OK,
  somme des parts = 100 % par annee, part de la classe A entre 80,7 % et 90,3 %.
- Repartition : 80 A, 35 B, 16 C, 4 Non vendu (Krema en 2004, 2005, 2007 ; Langue de chat en 2000).
- Chaine : ... -> 19 -> 21 -> 22 ; relance complete : 12/12 fichiers identiques.

### Premiers constats (descriptifs, pas d'explication causale)
- CA peu concentre : 5 a 6 produits sur 9 pour atteindre 80 % (gamme equilibree, loin du 20/80).
- Piliers stables en A sur 15 ans : Arlequin, Carambar, Dragibus.
- Ascension de la Guimauve : C en 2005-2006, A sans interruption depuis 2009.
- Krema marginal : B ou C, absent 3 annees.
- Les campagnes recensees portent sur Carambar et Malabar, deja en classe A.

## Phase 5 - Cout total et marge brute (enrichissement n9, notre enrichissement)

### Audit des unites (23_audit_unites.py, lecture seule)
- Chaque vente historique OK : environ 50 000 unites, 1 000 de poids, 202 000 de CA
  (coefficients de variation : nombre 0,20 %, poids 4,92 %, CA 0,30 %).
- CA / nombre = 4,04 pour les 9 produits, les 5 types de magasin et les 15 annees :
  pas d'inflation, pas de rupture en 2002 (le CA n'est pas en francs avant 2002).
- Poids / nombre = 0,020 (20 g par unite si le poids est en kg).
- Conclusion : donnees synthetiques ; unite monetaire et unite de poids non identifiables.
  Un cout reel absolu (EUR/kg, EUR/unite) serait incompatible : le cout est exprime
  comme proportion du CA, donc dans la meme unite que le CA.

### Recherche de sources
- Couts d'achat par produit : non publies (information commerciale confidentielle).
- Taux de marge commerciale (= taux de marque, marge / ventes de marchandises HT), INSEE :
  - Insee Focus n45 (2015, donnees 2012), famille pain, patisserie, confiserie :
    commerces specialises 35 % (ensemble du secteur), hypermarches 22 %, supermarches 18 %.
    https://www.insee.fr/fr/statistiques/1304045
  - Insee Focus n284 (donnees 2020) : magasins non specialises 22 %.
    https://www.insee.fr/fr/statistiques/6685791
- Referentiel : references/taux_marque_insee.csv (type, taux, annee, perimetre, statut, source).

### Decisions validees

| N | Decision | Justification |
|---|---|---|
| D20 | Cout estime par type de commerce : cout_unitaire = prix unitaire x (1 - taux) ; cout_total = nombre x cout_unitaire ; marge = CA - cout | Seule methode coherente avec des unites inconnues ; taux officiels et sources |
| D21 | Epicerie et superette : 22 % (magasins non specialises) | Taux non publie pour ces formats en confiserie ; approximation documentee |

### Calcul (24_calcul_couts.py)
- Ajout dans data_v2/f_vente_bonbon.csv : taux_marque_pct, cout_unitaire, cout_total, marge_brute,
  methode_cout ("Estimation : taux de marge commerciale INSEE par type de commerce").
- Controles : 5 580 lignes ; colonnes existantes identiques ; CA - cout - marge = 0.
- Ventes 0 (anomalies 2007) : cout unitaire vide, cout total 0.
- Historique OK : CA 1 003 316 773 ; cout 756 437 116 ; marge 246 879 657 ; taux de marque 24,61 %.
- Par produit : de 22,00 % (Carambar) a 29,48 % (Guimauve). Ces ecarts viennent UNIQUEMENT
  de la repartition des ventes entre types de magasins (effet mix), pas d'une marge propre au produit.

### Limites
- Taux moyens de secteur (2012 et 2020), pas les couts reels de Caramba ; constants sur 2000-2014.
- Meme taux pour tous les produits d'un type de magasin.
- CA HT ou TTC inconnu (taux INSEE calcules sur des ventes HT).
- Regle de restitution : le taux de marque ne s'additionne jamais ; il se recalcule (marge totale / CA total).

## Bilan de la phase 5 et des 9 enrichissements
| N | Enrichissement | Table(s) dans data_v2 | Decisions |
|---|---|---|---|
| 1 | Saisons et evenements | d_periode | D2, D3, D4 |
| 2 | Cycle de vie des magasins | d_magasin | D5, D6, D7 |
| 3 | Objectifs commerciaux | f_objectif_ca | D8, D11 |
| 4 | Population | d_ville_mag | D9 |
| 5 | Simulation 2015 | f_vente_bonbon (scenario_simulation) | D1, D12 |
| 6 | Campagnes | f_campagne | D14, D15, D16 |
| 7 | Familles | d_type_bonbon | D13 |
| 8 | Classification ABC | f_abc_produit_annee | D17, D18, D19 |
| 9 | Cout total et marge | f_vente_bonbon (cout_total, marge_brute) | D20, D21 |
Qualite des donnees initiales : D10 (8 ventes signalees), cle primaire des ventes = id_vente.
Chaine officielle : 00 -> 05 -> 07 -> 09 -> 12 -> 13 -> 15 -> 17 -> 19 -> 21 -> 22 -> 24
(scripts/executer_chaine.py ; relance complete : 12/12 fichiers identiques).

## Decision D22 - Perimetre final : V1 corrigee

| N | Decision | Justification |
|---|---|---|
| D22 | Perimetre reduit a la V1 corrigee : 5 enrichissements de la V1 + corrections D1 a D12 | Decision du groupe : 4 tables de faits jugees trop nombreuses, dont une sans mesure (f_campagne) |

- Retires de data_v2 : familles (19), campagnes (21), classification ABC (22), cout et marge (24).
  Decisions D13 a D21 abandonnees ; leurs scripts restent dans scripts/ et dans l'historique Git.
- Modele : 10 tables, 2 tables de faits (f_vente_bonbon, f_objectif_ca).
- Consequence : l'axe Produit n'a pas de hierarchie (comme dans les donnees initiales).
- Reconstruction : data_v2 vide puis chaine relancee (8 etapes : 00, 05, 07, 09, 12, 13, 15, 17).
- Tests adaptes : 29 tests (perimetre, 10 cles primaires, 10 cles etrangeres, 7 domaines, conservation).
- Documentation et scripts rendus neutres (aucune mention de personnes).