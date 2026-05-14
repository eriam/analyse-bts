# Inventaire des sources — Dashboard BTS SIO V2

**Date de constitution :** 2026-05-14
**Auteur :** projet personnel, prof BTS SIO Algoud-Laffemas Valence
**Périmètre :** sources de données pour enrichir le dashboard V1 (effectifs élèves) en vue d'en faire une référence sur la filière BTS SIO en France
**Méthode :** recherche WebSearch + vérification WebFetch des fiches officielles (dates de mise à jour, schémas, licences confirmés au 2026-05-14)

## Cadre éthique non négociable (rappel)

- **Aucune donnée nominative sur des personnes physiques identifiables** — ni étudiants, ni enseignants, ni chefs d'établissement, ni journalistes cités, ni dirigeants nommés
- **Aucun scraping de réseau social**
- **Aucun contournement d'authentification**
- **Respect strict robots.txt et CGU**. Si interdit, on écarte.
- **User-agent identifiable**, rate limiting 1-2s minimum sur un même domaine
- Pour les sources mixtes entité+personnes (Sirene avec EI), pipeline de filtrage PII obligatoire et documenté

## Table des matières

- [A.1 — Sources open data nationales (éducation)](#a1--sources-open-data-nationales-éducation)
- [A.1bis — Sources open data territoriales et économiques](#a1bis--sources-open-data-territoriales-et-économiques)
- [A.2 — Sources OSINT sur entités](#a2--sources-osint-sur-entités)
- [Synthèse globale et reco priorisation](#synthèse-globale-et-reco-priorisation)

---

# A.1 — Sources open data nationales (éducation)

## InserJeunes — Voie professionnelle scolaire (CAP à BTS, formation fine)
- **Catégorie** : open data
- **Type d'accès** : téléchargement direct CSV/XLSX/JSON/Parquet (data.gouv.fr) + API OpenDataSoft v2 sur data.education.gouv.fr
- **URL principale** : https://www.data.gouv.fr/datasets/inserjeunes-voie-professionnelle-scolaire-par-etablissement-relevant-du-ministere-de-leducation-nationale-et-par-niveau-de-formation-de-cap-a-bts/
- **URL fichier(s) data** : CSV — https://www.data.gouv.fr/api/1/datasets/r/d6106615-de8f-4803-ba3a-78672e9e66ea ; variante "formation fine" exposée sur data.education.gouv.fr (dataset id `fr-en-inserjeunes-lycee_pro-formation-fine`)
- **Producteur** : DEPP (Ministère de l'Éducation nationale) en lien avec la DARES
- **Authentification** : aucune
- **Coût** : gratuit
- **Robots.txt et CGU** : data.gouv.fr autorise l'accès public ; CGU = Licence Ouverte 2.0
- **Rate limits** : aucun sur téléchargement direct ; quotas standards OpenDataSoft sur l'API (≈ 10 000 records/appel)
- **Format des données** : CSV (4,8 Mo), JSON, Parquet, XLSX, RDF
- **Fréquence de mise à jour** : annuelle (avril-mai sur le millésime N/N-1 cumulé)
- **Dernière mise à jour constatée** : 2026-04-29
- **Licence** : Licence Ouverte 2.0
- **Schéma** : `annee, uai, libelle, region, code_formation_mefstat11, type_diplome, libelle_formation, duree_formation, diplome_renove_ou_nouveau, part_en_poursuite_d_etudes, part_en_emploi_6_mois_apres_la_sortie, part_des_autres_situations, taux_poursuite_etudes, taux_emploi_6_mois, taux_emploi_12_mois, taux_emploi_18_mois, taux_emploi_24_mois` (18 colonnes, séparateur `;`)
- **Volume** : ≈ quelques dizaines de milliers de lignes
- **Données entités vs personnes** : agrégats par établissement et diplôme, jamais nominatif ; effectifs sous-seuil (≤ 20 sortants) masqués
- **Clé de jointure** : `uai` + `code_formation_mefstat11`
- **Valeur ajoutée** : taux d'emploi à 6/12/18/24 mois et taux de poursuite d'études pour le BTS SIO Valence et toutes les cibles de mobilité — **indicateur phare V2**
- **Effort d'intégration** : faible (CSV plat, UAI déjà aligné)
- **Stabilité** : très stable (dispositif officiel depuis 2022)
- **Limites repérées** : **pas de salaire net médian ni de taux CDI dans ce CSV** (diffusés sur le site grand public mais pas en open data à la maille établissement) ; valeurs masquées pour les petits effectifs
- **Recommandation** : **intégrer en priorité** — cœur de la V2

## InserSup — Insertion professionnelle dans le supérieur
- **Catégorie** : open data
- **Type d'accès** : téléchargement direct CSV/JSON
- **URL principale** : https://www.data.gouv.fr/datasets/insertion-professionnelle-des-diplomes-des-etablissements-denseignement-superieur-dispositif-insersup
- **Producteur** : SIES — MESR
- **Authentification** : aucune ; **Coût** : gratuit ; **Licence** : LO 2.0
- **Dernière mise à jour constatée** : 2026-02-02
- **Schéma** : code diplôme, type diplôme, établissement, année universitaire, genre, nationalité, régime d'inscription, indicateurs emploi/CDI/CDD, salaire net mensuel
- **Données entités vs personnes** : pas de PII
- **Valeur ajoutée** : **aucune directe pour le BTS SIO** — InserSup couvre Licence/LP/Master/BUT/ingénieurs (Bac+3 à Bac+5), PAS les BTS
- **Recommandation** : **écarter pour le BTS SIO**. Reconsidérer si volet "poursuite d'études" ajouté ultérieurement

## IVAL — Lycées d'enseignement professionnel (DEPP)
- **Catégorie** : open data
- **Type d'accès** : téléchargement direct CSV/XLSX/Parquet + API OpenDataSoft
- **URL principale** : https://www.data.gouv.fr/datasets/indicateurs-de-valeur-ajoutee-des-lycees-denseignement-professionnels
- **Producteur** : DEPP ; **Licence** : LO 2.0 ; **Dernière MAJ** : 2026-02-10
- **Schéma** : taux de réussite bruts, taux attendus, valeur ajoutée pour **bac pro et CAP uniquement**
- **Valeur ajoutée** : **aucune pour le BTS SIO** — IVAL couvre la réussite bac pro/CAP, pas le BTS. Confirmé : pas d'IVAL-BTS officiel publié à ce jour
- **Recommandation** : **écarter**. Surveiller publication éventuelle IVAL-BTS

## IPS — Indices de Position Sociale des lycées (à partir de 2023)
- **Catégorie** : open data
- **Type d'accès** : téléchargement direct CSV/XLSX/JSON/Parquet + API
- **URL principale** : https://www.data.gouv.fr/datasets/ips-lycees-a-partir-de-2023
- **Producteur** : DEPP ; **Licence** : Licence Ouverte 2.0 ; **Dernière MAJ** : 2026-04-14
- **Format** : CSV (3,5 Mo), JSON (16 Mo), Parquet (420 Ko)
- **Schéma** : `rentree_scolaire, code_region, code_academie, academie, code_du_departement, departement, code_insee_de_la_commune, nom_de_la_commune, uai, nom_de_l_etablissement, secteur, type_de_lycee, ips_voie_gt, ips_voie_pro, ips_post_bac, ips_etab, ecart_type_*` + références nationales/académiques/départementales
- **Volume** : ≈ 1 ligne par lycée × rentrée (≈ 4 000 lycées × N années)
- **Clé de jointure** : `uai` — alignement direct avec V1
- **Valeur ajoutée** : **colonne `ips_post_bac` couvre spécifiquement les sections post-bac/BTS** ; contextualise socialement le recrutement et permet la comparaison aux cibles de mobilité
- **Effort d'intégration** : faible
- **Limites** : IPS post-bac est agrégé sur TOUTES les STS du lycée (pas BTS SIO spécifiquement)
- **Recommandation** : **intégrer en priorité**

## Parcoursup — Voie scolaire (campagne annuelle)
- **Catégorie** : open data
- **Type d'accès** : téléchargement CSV/JSON/ZIP + API OpenDataSoft (`fr-esr-parcoursup`)
- **URL principale** : https://www.data.gouv.fr/datasets/parcoursup-2025-voeux-de-poursuite-detudes-et-de-reorientation-dans-lenseignement-superieur-et-reponses-des-etablissements
- **Producteur** : SIES / Parcoursup (MESR) ; **Licence** : LO 2.0 ; **Dernière MAJ** : 2026-03-09 (campagne 2025)
- **Format** : CSV (12,3 Mo), JSON (40 Mo), ZIP (5,8 Mo)
- **Schéma** : 130 colonnes — extraits clés : `session, contrat_etab, cod_uai, g_ea_lib_vx, dep, region_etab_aff, acad_mies, ville_etab, lib_for_voe_ins, select_form, fili, form_lib_voe_acc, fil_lib_voe_acc, capa_fin, voe_tot, voe_tot_f, nb_voe_pp, nb_voe_pp_bg/bt/bp/at (+ _brs), nb_cla_pp, prop_tot, acc_tot, acc_tot_f, acc_mention_*, acc_neobac, acc_brs, taux_acces_ens, part_acces_gen/tec/pro, lien_form_psup`
- **Volume** : 14 000 à 23 000 lignes par campagne ; campagne 2025 = 1 015 200 candidats
- **Données entités vs personnes** : agrégats par formation × établissement, pas de PII
- **Clé de jointure** : `cod_uai` + `fil_lib_voe_acc`
- **Valeur ajoutée** : capacité, attractivité, tension, profil des admis (mention bac, type G/T/P, % boursiers, % filles), taux d'accès — comparaisons BTS SIO Valence vs cibles
- **Effort d'intégration** : moyen (130 colonnes à élaguer, filtrage SIO option A/B sur libellé texte)
- **Stabilité** : très stable depuis 2020
- **Limites** : un dataset par année à concaténer ; libellés filière non normalisés
- **Recommandation** : **intégrer en priorité** — source la plus riche pour attractivité et profil

## Parcoursup — Apprentissage (campagne annuelle)
- **Catégorie** : open data
- **Type d'accès** : téléchargement CSV/JSON
- **URL principale** : https://www.data.gouv.fr/datasets/parcoursup-apprentissage-voeux-de-poursuite-detudes-et-de-reorientation-dans-lenseignement-superieur-et-reponses-des-etablissements
- **Producteur** : SIES (MESR) ; **Licence** : LO 2.0 ; **Dernière MAJ** : 2026-02-18
- **Format** : CSV (21,7 Mo), JSON (52,1 Mo)
- **Schéma** : nom établissement, **n°UAI**, région, académie, département, formation, sélectivité, capacité, vœux (par sexe et série de bac), propositions, statuts "recherche de contrat", refus
- **Données entités vs personnes** : agrégats, pas de PII
- **Clé de jointure** : `n°UAI` du CFA / lycée support
- **Valeur ajoutée** : volet apprentissage du BTS SIO (de plus en plus prégnant) ; comparaison voie scolaire vs apprentissage par établissement
- **Effort d'intégration** : moyen (harmonisation avec voie scolaire)
- **Limites** : limité aux formations Parcoursup-apprentissage (certains CFA hors Parcoursup absents)
- **Recommandation** : **intégrer en priorité**

## Synthèse A.1
- **Immédiatement intégrables (V2 priorité 1)** : InserJeunes voie pro CAP-BTS (formation fine), IPS lycées 2023+, Parcoursup voie scolaire, Parcoursup apprentissage. UAI-compatibles, LO 2.0, MAJ T1 2026, couvrent BTS SIO.
- **Effort modéré** : Parcoursup voie scolaire (130 colonnes, nettoyage libellés SIO) ; harmonisation voie scolaire ↔ apprentissage
- **Écartées et pourquoi** : **IVAL** ne couvre pas les BTS (bac pro/CAP uniquement) ; **InserSup** ne couvre pas les BTS (Bac+3 à Bac+5)
- **Manque dans le périmètre national open data** : pas de taux CDI / salaire médian à la maille établissement × formation dans InserJeunes ; pas d'IVAL-BTS ; pas d'open data sur abandon BTS en cours de cursus
- **Pistes complémentaires** : `fr-esr-cartographie_formations_parcoursup` (référentiel formation MAJ quotidienne), enquêtes Céreq Génération, portail #dataESR/SIES

---

# A.1bis — Sources open data territoriales et économiques

## Enquête Besoins en Main-d'Œuvre (BMO) — France Travail
- **Catégorie** : open data
- **Type d'accès** : téléchargement XLSX + dataviz statistiques.francetravail.org
- **URL principale** : https://www.data.gouv.fr/datasets/enquete-besoins-en-main-doeuvre-bmo
- **URL data** : 12 ressources XLSX + portail https://statistiques.francetravail.org/bmo
- **Producteur** : France Travail (terrain CREDOC) ; **Licence** : LO 2.0
- **Dernière MAJ constatée** : 2026-04-21 (BMO 2026)
- **Format** : XLSX multi-onglets
- **Fréquence** : annuelle (avril)
- **Schéma** : projets de recrutement, % difficiles à pourvoir, % saisonniers, ventilation par bassin d'emploi / département / région / secteur, métier en nomenclature **FAP2021**
- **Volume** : ~12 fichiers, total < 50 Mo
- **Clé de jointure** : code bassin d'emploi FT ou code département ; **code FAP2021** (nécessite table de passage FAP↔ROME)
- **Valeur ajoutée** : indicateur "tension recrutement informatique" sur le bassin de chaque BTS SIO
- **Effort d'intégration** : moyen (XLSX multi-onglets + table FAP→ROME)
- **Limites** : maille bassin FT spécifique, nomenclature FAP (pas ROME), enquête déclarative
- **Recommandation** : **intégrer en priorité (V2)**

## API Marché du Travail — France Travail
- **Catégorie** : open data
- **Type d'accès** : API REST officielle
- **URL principale** : https://www.data.gouv.fr/dataservices/api-marche-du-travail (doc : https://francetravail.io/produits-partages/catalogue/marche-travail)
- **Producteur** : France Travail (données FT, ACOSS, CCMSA, DARES)
- **Authentification** : OAuth2 client_credentials (compte gratuit sur francetravail.io)
- **Rate limits** : 10 req/s
- **Format** : JSON ; **Fréquence** : trimestrielle ; **Licence** : LO 2.0
- **Schéma** : demandeurs d'emploi par métier/compétence, nouveaux inscrits trimestriels et 12m, offres par secteur, dynamique d'embauche, indicateur tension recrutement, salaires proposés
- **Clé de jointure** : code **ROME** + code département (ou bassin FT)
- **Valeur ajoutée** : "dynamique d'emploi tech" par département ; volume offres ROME M18xx ; tension — complément quantitatif au BMO
- **Effort d'intégration** : moyen (OAuth2, doc dispersée à finaliser à l'intégration)
- **Stabilité** : SLA 99,8 %
- **Limites** : maille département le plus souvent (pas commune) ; token à renouveler
- **Recommandation** : **intégrer en priorité (V2)** — couvre la dimension ROME absente du BMO

## Base Sirene — INSEE (téléchargement stock)
- **Catégorie** : open data
- **Type d'accès** : téléchargement direct (ZIP / Parquet mensuels) + API complémentaire
- **URL principale** : https://www.data.gouv.fr/datasets/base-sirene-des-entreprises-et-de-leurs-etablissements-siren-siret
- **URL data** : `StockEtablissement_utf8.zip` et `StockUniteLegale_utf8.zip`
- **Producteur** : INSEE ; **Licence** : LO 2.0 ; **Dernière MAJ** : 2026-05-01
- **Format** : CSV UTF-8 / Parquet
- **Fréquence** : mensuelle (stock complet) + MAJ quotidiennes via API
- **Schéma établissements** (~32M lignes) : `siret, siren, denominationUsuelleEtablissement, activitePrincipaleEtablissement` (NAF rev2), `activitePrincipaleNAF25Etablissement`, `codePostalEtablissement, codeCommuneEtablissement, dateCreationEtablissement, trancheEffectifsEtablissement, statutDiffusionEtablissement` (O/P)
- **Volume** : ~2,6 Go décompressé (établissements) ; ~111 Mo (unités légales)
- **Données entités vs personnes** : **contient PII pour entrepreneurs individuels** (nom, prénoms, adresse). **Procédure de filtrage obligatoire** : (1) exclure `statutDiffusionEtablissement = 'P'` ; (2) ne conserver que colonnes entité, ignorer `nomUniteLegale, prenom1..4UniteLegale, nomUsageUniteLegale, sexeUniteLegale`. Depuis 2023-03-21 les anciens "non diffusibles" sont passés en "P".
- **Clé de jointure** : NAF (62.01Z, 62.02A/B, 62.03Z, 62.09Z, 63.11Z, 63.12Z) + code commune INSEE / code postal
- **Valeur ajoutée** : densité d'entreprises tech par commune/département dans le bassin de chaque BTS SIO ; dynamique de création 3 ans ; taille moyenne
- **Effort d'intégration** : élevé (2,6 Go → DuckDB sur Parquet ; filtrage PII rigoureux)
- **Limites** : volumétrie, PII à filtrer, transition NAF rev2 ↔ NAF25 (2025-12)
- **Recommandation** : **intégrer en priorité (V2)** — pré-agréger en batch (densité par commune), **jamais distribuer le stock brut**

## API Sirene (complément, requêtes ciblées)
- **Type d'accès** : API REST INSEE
- **URL** : https://portail-api.insee.fr/catalog/api/2ba0e549-5587-3ef1-9082-99cd865de66f
- **Endpoints** : `https://api.insee.fr/entreprises/sirene/V3/siret`, `/siren`
- **Authentification** : clé API gratuite ; **Rate limit** : **30 requêtes/minute**
- **Recommandation** : écarter pour batch (préférer stock) ; garder en V3 pour enrichissement ponctuel

## Effectifs élèves en lycée GT (STI2D) — DEPP
- **URL** : https://data.education.gouv.fr/explore/dataset/fr-en-lycee_gt-effectifs-niveau-sexe-lv/
- **Producteur** : DEPP ; **Licence** : LO 2.0 ; **Dernière MAJ** : 2026-04-16 (observation 01/10/2024)
- **Format** : CSV/JSON/Parquet ; **Volume** : ~15 137 lignes
- **Schéma** : 200+ colonnes ventilées par niveau et sexe (`2ndes_gt, 1eres_g, terminales_g, 1eres_sti2d, terminales_sti2d`, etc.)
- **Clé de jointure** : UAI + département
- **Valeur ajoutée** : lister les lycées du département offrant Bac STI2D — continuum amont
- **Limites** : **spécialité STI2D SIN non distinguée** (effectifs STI2D global) ; pour identifier les lycées SIN il faut croiser avec annuaire ONISEP (545 établissements SIN)
- **Recommandation** : **intégrer V2** (volume STI2D global) ; enrichir V3 avec liste qualitative SIN

## Effectifs élèves lycée professionnel (Bac Pro SN) — DEPP
- **URL** : https://data.education.gouv.fr/explore/dataset/fr-en-lycee_pro-effectifs-niveau-sexe-mef/ (déjà utilisé en V1)
- **Producteur** : DEPP ; **Licence** : LO 2.0 ; **Dernière MAJ** : 2026-04-07
- **Volume** : 312 462 lignes, ~50 Mo
- **Schéma** : `rentree_scolaire, numero_d_etablissement (UAI), patronyme, code_postal, commune_d_implantation, secteur_d_enseignement_lib_l, mef_bcp_11, mef_bcp_11_lib_l, mef_bcp_6, nombre_d_eleves_total/filles/garcons`
- **Clé de jointure** : UAI + code postal/département
- **Valeur ajoutée** : code MEF permet d'identifier précisément le **Bac Pro Systèmes Numériques** (options A SSIHT, B ARED, C RISC) — continuum amont fort
- **Effort d'intégration** : faible (dataset déjà utilisé V1, juste filtrer codes MEF Bac Pro SN)
- **Recommandation** : **intégrer en priorité (V2)**

## Principaux diplômes et formations supérieur public (BUT, LP) — MESR
- **URL** : https://www.data.gouv.fr/datasets/principaux-diplomes-et-formations-prepares-dans-les-etablissements-publics-sous-tutelle-du-ministere-en-charge-de-lenseignement-superieur
- **Producteur** : MESR / SIES (système SISE) ; **Licence** : LO 2.0 ; **Dernière MAJ** : 2025-11-07
- **Schéma** : établissement, localisation (jusqu'à commune), discipline formation, sexe, année universitaire (2006-2024), effectifs
- **Clé de jointure** : UAI + département/commune INSEE
- **Valeur ajoutée** : pour chaque BTS SIO, identifier IUT proposant BUT Info, BUT R&T, BUT MMI + licences pro informatique dans la même région — continuum aval
- **Effort d'intégration** : moyen (filtrage par discipline "informatique" à valider, codes SISE pas toujours intuitifs)
- **Limites** : limité aux établissements publics MESR (IUT/universités OK, écoles privées absentes) ; latence ~12 mois
- **Recommandation** : **intégrer en priorité (V2)** — meilleure source disponible pour continuum BTS→BUT

## OPIIEC — Observatoire branche numérique (Numeum/Syntec)
- **URL** : https://www.opiiec.fr/secteur/numerique
- **Format** : PDF ; **Licence** : non explicite (par défaut copyright, citation autorisée)
- **Valeur ajoutée** : citations qualitatives (volume emplois numériques par région)
- **Recommandation** : **écarter pour automatisation** ; garder en source documentaire

## Synthèse A.1bis

- **4 sources prioritaires** : BMO (XLSX, FAP2021), API Marché du travail France Travail (REST OAuth2, ROME), stock Sirene INSEE (Parquet 2,6 Go, PII à filtrer), dataset DEPP Lycée Pro pour Bac Pro SN (extension naturelle V1)
- **Continuum STI2D SIN** : volume global disponible, mais spé SIN non isolée — manque qualitatif à compléter V3
- **Continuum aval BUT/LP** : dataset MESR couvre le besoin ; dictionnaire codes discipline à creuser à l'intégration
- **Point nomenclature** : BMO utilise FAP2021, API marché et V1 utilisent ROME 4.0 — prévoir table de passage FAP↔ROME (DARES)
- **Écartées** : OPIIEC/Numeum non open data (PDF, copyright)

---

# A.2 — Sources OSINT sur entités

## API France Travail (Offres d'emploi v2)
- **Type d'accès** : API REST + OAuth2
- **URL** : https://francetravail.io/ — endpoint `https://api.francetravail.io/partenaire/offresdemploi/v2/offres/search`
- **Producteur** : France Travail ; **Authentification** : OAuth2 client_credentials (scopes `api_offresdemploiv2 o2dsoffre`)
- **CGU** : API ouverte partenaires (inscription + acceptation CDU) ; données LO 2.0
- **Rate limits** : ~10 req/s, quotas variables
- **Format** : JSON ; **Fréquence** : temps réel ; **Dispo** : 99.8%
- **Schéma** : `id, intitule, description, dateCreation, dateActualisation, lieuTravail (libelle, latitude, longitude, codePostal, commune), romeCode, romeLibelle, appellationlibelle, entreprise (nom, description), typeContrat, experienceExige, salaire, qualificationCode, secteurActivite (NAF)` — **pas de PII candidat**
- **Volume** : centaines de milliers d'offres actives
- **Clé de jointure** : code ROME (M1801, M1802, M1805, M1810) + code commune INSEE + SIRET (champ `entreprise.siret`)
- **Valeur ajoutée** : volume et géolocalisation des recrutements informatique par académie/région ; corrélation offres↔flux étudiants BTS SIO ; tension marché ROME
- **Effort d'intégration** : moyen (création compte partenaire 1-5j, OAuth, pagination 3000 max/req)
- **Recommandation** : **intégrer en priorité**

## API Sirene (INSEE)
- **URL** : https://portail-api.insee.fr/catalog/api/2ba0e549-5587-3ef1-9082-99cd865de66f (V3.11)
- **Authentification** : compte gratuit + jeton 24h ; **Rate limits** : 30 req/min ; **Licence** : LO 2.0 depuis 2017
- **Données entités vs personnes** : **point d'attention** EI nominatives — filtrer obligatoirement `categorieJuridiqueUniteLegale != 1000` ou statuts non diffusables
- **Clé de jointure** : SIREN/SIRET, NAF (62.01Z, 62.02A, 62.03Z, 62.09Z), code postal/commune INSEE
- **Valeur ajoutée** : cartographie entreprises numériques par territoire ; corrélation densité tissu ESN ↔ insertion BTS SIO
- **Effort d'intégration** : faible-moyen (création compte + jeton, Swagger fourni)
- **Recommandation** : **intégrer en priorité**

## ONISEP Open Data (Idéo formations + métiers)
- **URL** : https://opendata.onisep.fr/ — API `https://api.opendata.onisep.fr/api/1.0/`
- **Authentification** : compte gratuit + token JWT 24h ; header `Application-ID` requis
- **CGU** : datasets sous **ODbL** (réutilisation libre commerciale, attribution + partage à l'identique)
- **Format** : JSON/CSV/XML/Excel ; **Fréquence** : ~10/an ; **Dernière MAJ structurelle** : 2026-01-20 (17 datasets)
- **Schéma Idéo-Formations-Initiales** : `code_nsf, code_formation_diplome (BCN), type_formation, libelle_formation_principal, duree, niveau_sortie_indicatif, code_rncp, niveau_certification, ministere_tutelle, url_et_id_onisep`, domaine/sous-domaine
- **Volume** : 5 829 formations référencées
- **Clé de jointure** : code formation/diplôme, UAI (via dataset établissements ONISEP), code ROME, code RNCP
- **Valeur ajoutée** : métiers types et débouchés BTS SIO (SISR/SLAM), niveau sortie, liens fiches détaillées
- **Effort d'intégration** : faible
- **Recommandation** : **intégrer en priorité**

## Annuaire de l'Éducation Nationale (data.education.gouv.fr)
- **URL** : https://data.education.gouv.fr/explore/dataset/fr-en-annuaire-education/
- **API** : `https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/fr-en-annuaire-education/records`
- **Producteur** : MEN/DNE (sources ONISEP + RAMSESE) ; **Licence** : LO 2.0
- **Format** : JSON/CSV (38.9 Mo)/GeoJSON/ZIP/KML/GPX ; **Dernière MAJ** : 2026-05-12
- **Schéma** : 58 champs dont `identifiant_de_l_etablissement (UAI), nom_etablissement, type_etablissement, code_postal, code_commune, code_departement, code_region, code_academie, telephone, mail (générique), latitude/longitude, secteur_public_prive, web (URL site officiel), nombre_d_eleves`
- **Volume** : 66 000+ établissements
- **Données entités vs personnes** : entités uniquement — pas de nom de chef d'établissement, mail générique
- **Clé de jointure** : UAI (clé maître), code commune, académie, région
- **Valeur ajoutée** : **annuaire de référence des lycées + URL site web** pour scraping ciblé conditionnel
- **Effort d'intégration** : faible
- **Limites** : champ `web` partiellement renseigné (à mesurer sur sous-ensemble BTS SIO)
- **Recommandation** : **intégrer en priorité** — colonne vertébrale de la jointure UAI

## Sites web des établissements (scraping ciblé)
- **Type d'accès** : scraping HTML (à autoriser au cas par cas)
- **CGU** : à vérifier par domaine ; sites académiques (`ac-*.fr`) en général ouverts ; user-agent honnête + 1-2s entre requêtes obligatoire
- **Données entités vs personnes** : **filtrage strict requis** (pages contiennent souvent noms profs/proviseurs)
- **Schéma** : pages "BTS SIO", options SISR/SLAM, partenariats, label "Lycée des métiers"
- **Volume** : ~300-400 lycées avec BTS SIO
- **Effort d'intégration** : **élevé** (HTML hétérogène, parser tolérant, filtres PII)
- **Stabilité** : très fragile
- **Recommandation** : **V2 phase pilote** sur 10-20 lycées pour mesurer ratio signal/bruit. Si bruit PII trop élevé : **écarter**

## APEC — études et baromètres
- **URL** : https://corporate.apec.fr/home/nos-etudes/toutes-nos-etudes.html
- **CGU** : copyright APEC — **pas de licence ouverte** ; citation d'extraits courts seulement
- **Format** : PDF ; **Fréquence** : trimestrielle/annuelle
- **Recommandation** : **V2 usage manuel uniquement** (citations PDF avec attribution). Pas d'automatisation. Pas de scraping de Data Cadres.

## Open data territorial (régional)
- **Méta-portail** : https://opendatafrance.fr/
- **Exemples** : data.iledefrance.fr, open-datara.fr, data.bretagne.bzh, opendata.hautsdefrance.fr, trouver.datasud.fr, datagrandest.fr
- **Licence** : LO 2.0 majoritaire (parfois ODbL)
- **Dataset clé identifié** : `campus-metiers-et-qualifications` sur data.gouv.fr (MAJ 2025-02-21)
- **Volume** : 15 000+ datasets locaux recensés
- **Clé de jointure** : code région INSEE, SIREN, UAI
- **Valeur ajoutée** : aides régionales aux entreprises tech, Campus des métiers numérique par région, conventions État-Région
- **Recommandation** : **intégrer en priorité** le dataset national Campus des métiers ; **V2** pour 3-4 portails régionaux pilotes (IDF, ARA, Bretagne, Hauts-de-France)

## Presse régionale (flux RSS)
- **URL** : Ouest-France `https://www.ouest-france.fr/rss/une`, filtrage commune `?insee=CODE_INSEE` ; recensement https://atlasflux.saynete.net/
- **CGU** : **point critique** — copyright presse, droit de courte citation uniquement, GIE Panorama PQR gère les droits. **Pas de stockage massif, pas de republication.**
- **Format** : XML RSS 2.0 (titre, lien, date, résumé)
- **Données entités vs personnes** : **NER strict obligatoire** — extraire UNIQUEMENT entités ÉTABLISSEMENT/ORGANISATION, exclure PERSONNES
- **Clé de jointure** : nom établissement → UAI (fuzzy), code commune INSEE
- **Valeur ajoutée** : signal qualitatif (label obtenu, salon, partenariat annoncé)
- **Effort d'intégration** : élevé (NER + filtre PII + fuzzy UAI + comptage, sans stocker corps d'articles)
- **Recommandation** : **V2 prototype** sur 2-3 titres avec stockage limité (titres + dates + UAI mentionné). Pas de corps d'articles. Si pression juridique : **écarter immédiatement**

## Référentiels et politique pédagogique (Eduscol + Réseau Certa + BOEN)
- **URLs** :
  - Référentiel officiel : https://enqdip.sup.adc.education.fr/bts/referentiel/BTS_ServicesInformatiquesOrganisations.pdf
  - Eduscol STI : https://sti.eduscol.education.fr/
  - Réseau Certa : https://www.reseaucerta.org/sio2019/
  - BO : https://www.education.gouv.fr/bo
- **Producteur** : DGESCO + Réseau Certa ; **Licence** : LO 2.0 (textes officiels) ; ressources Certa réutilisables en contexte pédagogique
- **Format** : PDF (référentiel, BO), HTML (Certa, Eduscol)
- **Schéma** : référentiel = blocs compétences SISR/SLAM, savoirs, épreuves ; BO = arrêtés ; Certa = sujets d'examen par session/académie
- **Clé de jointure** : code diplôme (32031409), académie (sujets)
- **Valeur ajoutée** : ancrage référentiel, historique évolutions, comparaison sujets d'examen par académie
- **Effort d'intégration** : faible
- **Recommandation** : **intégrer en priorité** — base sémantique du dashboard

## Sites d'entreprises ESN (Capgemini, Sopra Steria, Thales, Atos)
- **Recommandation** : **écarter pour V2** — partenariats majoritairement écoles d'ingé/business school, peu/pas de mentions lycées BTS SIO, CGU corporate ambiguës, ROI très faible

## Synthèse A.2
- **Priorité 1 (effort raisonnable, base structurante)** : API France Travail, API Sirene INSEE, API ONISEP Idéo, Annuaire de l'Éducation Nationale (UAI ↔ établissement ↔ URL site)
- **Priorité 1 pédagogique** : référentiels BTS SIO (Eduscol, Réseau Certa, BOEN) + dataset Campus des métiers
- **V2 avec prudence** : portails open data régionaux (3-4 régions pilotes), scraping sites de lycées avec filtre PII strict, flux RSS PQR (2-3 titres, stockage minimal)
- **Manuel uniquement** : études APEC (copyright, droit de courte citation)
- **Écartées** : sites ESN (hors cible BTS, ROI nul)

---

# Synthèse globale et reco priorisation

## Ce qui est immédiatement intégrable et structurant (Itération 1-2)

| Source | Famille | UAI/jointure | Effort | Valeur |
|---|---|---|---|---|
| InserJeunes voie pro CAP-BTS | éducation | UAI + MEF | faible | **★★★** insertion |
| Parcoursup voie scolaire 2020-2025 | éducation | cod_uai | moyen | **★★★** attractivité, profil admis |
| Parcoursup apprentissage | éducation | UAI CFA | moyen | **★★** alternance |
| IPS lycées 2023+ (ips_post_bac) | éducation | UAI | faible | **★★** contexte sociologique |
| Annuaire Éducation Nationale | OSINT | UAI | faible | **★★★** référentiel + URL site |
| ONISEP Idéo (API) | OSINT | code formation BCN + UAI | faible | **★★** sémantique référentiel |
| Référentiel BTS SIO + Certa | OSINT | code diplôme | faible | **★★** ancrage pédagogique |

## Ce qui est précieux mais demande effort (Itération 3-4)

| Source | Famille | Effort | Pourquoi à ce stade |
|---|---|---|---|
| API France Travail (offres + ROME) | OSINT | moyen (OAuth+validation compte) | tension marché par bassin, indicateur original |
| BMO France Travail (XLSX FAP2021) | territorial | moyen (XLSX + table FAP↔ROME) | volumes projets de recrutement |
| API Marché du travail France Travail | territorial | moyen (OAuth) | dynamique offres ROME M18xx |
| Stock Sirene INSEE (Parquet) | territorial | élevé (2,6 Go, PII à filtrer) | densité tissu tech par commune |
| Dataset Bac Pro SN (continuum amont) | territorial | faible | extension naturelle V1 |
| BUT/Licence pro informatique (MESR) | territorial | moyen | continuum aval |
| Campus des métiers (data.gouv.fr) | OSINT | faible | labellisation territoriale |

## Ce qui est exploratoire ou à risque (Itération 5+)

| Source | Pourquoi |
|---|---|
| Effectifs STI2D global (DEPP) | spé SIN non isolée |
| Portails open data régionaux | hétérogénéité, choisir 3-4 régions pilotes |
| Scraping sites lycées | fragile, mélange PII, à piloter sur 10-20 |
| Flux RSS PQR | droit de courte citation strict, stockage minimal |

## Écartées définitivement
- **IVAL** (bac pro/CAP, pas BTS)
- **InserSup** (Bac+3 à +5, pas BTS)
- **Sirene API ponctuelle** pour le batch (30 req/min — préférer le stock)
- **APEC automatisée** (copyright, droit de courte citation seulement)
- **Sites ESN** (partenariats hors cible BTS)
- **OPIIEC industrialisé** (PDF, pas open data)

## Manques structurels constatés
1. **Pas de taux CDI ni salaire net médian** à la maille établissement × formation pour le BTS dans InserJeunes (info diffusée sur site grand public, pas en open data fin)
2. **Pas d'IVAL-BTS officiel** publié à ce jour (annoncé plusieurs fois par la DEPP)
3. **Pas d'open data sur l'abandon BTS** en cours de cursus à la maille établissement
4. **Spé STI2D SIN** non isolée dans les effectifs DEPP (visible uniquement via annuaire ONISEP qualitatif)
5. **Partenariats lycée-entreprise** rarement structurés publiquement (à reconstruire indirectement via sites lycées, presse, ou plate-formes pédagogiques)

## Points d'attention juridiques et techniques transversaux
- **Sirene** : filtrage `statutDiffusionEtablissement` et colonnes EI obligatoire avant tout enrichissement
- **Presse RSS** : stockage limité au strict nécessaire (titre + date + UAI mentionné), jamais le corps d'article
- **Sites lycées** : robots.txt à vérifier par domaine, user-agent identifiable + email contact, rate limit 1-2s minimum
- **APEC** : pas de scraping, citations PDF manuelles uniquement
- **Nomenclatures à réconcilier** : FAP2021 ↔ ROME 4.0 (DARES publie la table), NAF rev2 ↔ NAF25 (transition 2025-2026)
- **Périmètre national stable** : UAI = clé maître pour tout ce qui touche aux établissements
