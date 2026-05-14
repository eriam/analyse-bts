# Pipeline d'enrichissement BTS SIO

Pipeline Python qui télécharge, parse et consolide les sources open data
référencées dans `inventaire_sources.md`, et produit un `output/data.json`
consommé par le dashboard `dashboard_bts_sio.html`.

## Installation

Python 3.11+ requis.

```bash
pip install --user requests pandas pyyaml
```

(Sur Fedora/Debian récents, `pip install --user` évite les conflits avec le
gestionnaire de paquets système.)

## Exécution

```bash
cd pipeline
python3 run.py
```

Premier lancement : télécharge les CSV depuis data.education.gouv.fr et
data.gouv.fr (quelques Mo). Les téléchargements suivants utilisent le cache
local (TTL configurable dans `config.yaml`, 30 jours par défaut).

Sortie : `output/data.json` (~1 Mo en V1, plafond visé 5 Mo gzippé).

## Structure

```
pipeline/
├── config.yaml           # sources activées, TTL, contact
├── run.py                # orchestrateur (point d'entrée)
├── sources/              # un module par source open data
│   └── inserjeunes.py    # actif (itération 1)
├── cache/                # CSV bruts cachés (gitignored)
└── output/               # data.json produit (gitignored)
```

## Sources actives

| Source | Statut | Effort intégration | Détails |
|---|---|---|---|
| **InserJeunes** (formation fine) | ✅ actif | faible | Taux d'emploi 6/12/18/24m et poursuite d'études par BTS SIO option A/B |

## Sources à intégrer (itérations suivantes)

Cf. `inventaire_sources.md` pour la grille complète. Ordre suggéré :

1. **IPS lycées 2023+** (DEPP) — contexte sociologique
2. **Parcoursup voie scolaire 2020-2025** — attractivité, profil admis
3. **Parcoursup apprentissage** — volet alternance
4. **Annuaire Éducation Nationale** — URL site web officielle, coordonnées propres
5. **API France Travail (Offres)** — tension marché ROME M18xx
6. **Stock Sirene INSEE** (agrégé via DuckDB) — densité tissu tech par bassin

## Politique éthique

- **Aucune donnée nominative sur personnes physiques** (cf. inventaire)
- **Respect strict CGU et robots.txt** des sources tierces
- **User-agent identifiable** (`dashboard-bts-sio/0.1 +contact: ...`) avec email
- **Rate limiting** : 1-2s minimum entre requêtes sur un même domaine
- **Cache local** : ne pas re-télécharger inutilement (TTL adapté à la fréquence
  de MAJ de chaque source)

## Limites connues V1 (InserJeunes)

- Le dataset masque les indicateurs pour les cohortes < 20 sortants ; sur les
  BTS SIO de niche, beaucoup de cellules vides
- **Pas de salaire net médian** ni de **taux CDI** dans ce CSV (diffusés sur
  le site grand public InserJeunes mais pas en open data à la maille
  établissement × formation)
- Le filtre BTS SIO se fait par libellé texte (`"services informatiques aux
  organisations"`) plutôt que code MEFSTAT11 — robuste mais à valider à chaque
  renouvellement du référentiel

## Mise à jour annuelle

InserJeunes est publié vers avril-mai (campagne N portant sur les sorties
N-1 et N-2 cumulées). Pour rafraîchir :

```bash
rm -rf pipeline/cache/inserjeunes  # forcer le re-téléchargement
python3 pipeline/run.py
```

Ou ajuster `ttl_days` dans `config.yaml`.
