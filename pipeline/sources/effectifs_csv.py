"""
Effectifs élèves voie pro / BTS — extraction des lignes BTS du CSV national.

Source : data.gouv.fr — "Effectifs des élèves en voie professionnelle ou BTS
par niveau, sexe et lycée professionnel (observation début octobre)".
Licence : Licence Ouverte 2.0.

Le CSV brut (~63 Mo) est téléchargé à la demande depuis data.gouv.fr
avec mise en cache locale (TTL configurable). Ce module en extrait
uniquement les lignes BTS (≈ 21 % du fichier, soit 67k lignes) pour
produire un JSON compact consommable par le dashboard.

Sortie : liste de lignes, schéma allégé :
    { an, uai, nom, cp, insee, com, sect, mef11, lib11, mef6, lib6,
      eff, effF, spec }   # spec = libellé mef11 canonique (regroupe
                          # SISR/SLAM/options/1ère année dans une
                          # seule entrée par formation BTS).
"""
from __future__ import annotations
import csv
import re
import time
from pathlib import Path

import requests


# URL de ressource stable sur data.gouv.fr (UUID, sert toujours la
# version la plus récente). Identifiée à partir de la fiche dataset :
#   https://www.data.gouv.fr/datasets/effectifs-des-eleves-en-voie-
#   professionnelle-ou-bts-par-niveau-sexe-et-lycee-professionnel-
#   date-dobservation-au-debut-du-mois-doctobre-chaque-annee
URL = "https://www.data.gouv.fr/api/1/datasets/r/808ab30b-320f-4fc2-88d4-6964ae350998"
DATASET_PAGE = (
    "https://www.data.gouv.fr/datasets/"
    "effectifs-des-eleves-en-voie-professionnelle-ou-bts-"
    "par-niveau-sexe-et-lycee-professionnel-"
    "date-dobservation-au-debut-du-mois-doctobre-chaque-annee/"
)
USER_AGENT = "dashboard-bts-sio/0.1 (+contact: eriam@mediavirtuel.com)"

CACHE_FILENAME = "fr-en-lycee_pro-effectifs-niveau-sexe-mef.csv"
# Conservé pour compat ascendante : run.py historique pouvait référencer
# CSV_NAME pour pointer un fichier à la racine du dépôt.
CSV_NAME = CACHE_FILENAME

# Préfixes d'année dans mef_bcp_11_lib_l à retirer pour obtenir la
# spécialité canonique. L'ordre n'importe pas (premier match gagne).
_YEAR_PREFIXES = (
    "1BTS2 ", "TBTS2 ", "2BTS2 ",
    "1BTS1 ", "2BTS1 ",
    "1BTS3 ", "2BTS3 ", "3BTS3 ", "TBTS3 ",
)

# Suffixes parasites à retirer pour fusionner options (SISR/SLAM…)
# et désignations explicites de l'année dans le libellé. Le séparateur peut
# être ' ', '.', '_' ou ':' selon les libellés (ex : ".OPT.A.SISR",
# " OPT.SLAM", " OP.A MODE", ".OP_A: TRAIT.THERMIQ", ".OPTA GEN.CLIM").
_SUFFIX_PATTERNS = [
    # "OPTA" / "OPTB" collés (ex : "FLUID.EN.DOM.OPTA GEN.CLIM.FLUID.")
    re.compile(r"[\s.]+OPT[A-Z][\s._:].*$"),
    # "OPT" / "OP" avec séparateur explicite après
    re.compile(r"[\s.]+OPT?[\s._:].*$"),
    # "1ERE ANNEE [COMM.]" — SIO 1A, etc.
    re.compile(r"[\s.]+1ERE?\s+ANN?EE.*$"),
    # "1E AN. COM.", "1E AN.COM", "1E ANN. COMM.", "1E AN. COMMUN"
    re.compile(r"[\s.]+1E\s+ANN?\.?\s*\.?\s*COM\w*\.?$"),
    re.compile(r":\s*1ERE?\s+ANN?EE.*$"),
]
# Ponctuation parasite en fin (point, deux-points, espaces…)
_TRAIL_PUNCT = re.compile(r"[\s.:;,\-]+$")


def canonical_specialty(lib11: str) -> str:
    """Normalise un libellé mef_bcp_11_lib_l en spécialité canonique."""
    s = (lib11 or "").upper().strip()
    for p in _YEAR_PREFIXES:
        if s.startswith(p):
            s = s[len(p):]
            break
    s = s.strip()
    for pat in _SUFFIX_PATTERNS:
        s = pat.sub("", s).strip()
    return _TRAIL_PUNCT.sub("", s)


def download(cache_dir: Path, ttl_days: int = 30) -> Path:
    """Télécharge le CSV avec cache local (TTL en jours).

    Retourne le chemin du fichier en cache. Si le cache existe et a moins
    de ``ttl_days`` jours, aucun téléchargement n'est fait. Sinon on récupère
    la dernière version via l'URL de ressource stable data.gouv.fr (UUID).
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file = cache_dir / CACHE_FILENAME
    if cache_file.exists():
        age_days = (time.time() - cache_file.stat().st_mtime) / 86400
        if age_days < ttl_days:
            print(f"  cache hit ({age_days:.1f} j, TTL {ttl_days} j) → {cache_file}")
            return cache_file
        print(f"  cache stale ({age_days:.1f} j > TTL {ttl_days} j), re-téléchargement…")
    else:
        print(f"  cache absent, téléchargement…")
    # stream=True : le CSV pèse ~63 Mo, on évite de tout charger en RAM.
    resp = requests.get(
        URL, stream=True, timeout=300, headers={"User-Agent": USER_AGENT}
    )
    resp.raise_for_status()
    tmp = cache_file.with_suffix(cache_file.suffix + ".part")
    total = 0
    with open(tmp, "wb") as f:
        for chunk in resp.iter_content(chunk_size=1024 * 1024):
            if chunk:
                f.write(chunk)
                total += len(chunk)
    tmp.replace(cache_file)
    print(f"  téléchargé {total / 1024 / 1024:.1f} Mo → {cache_file}")
    return cache_file


def run(cache_dir: Path, ttl_days: int = 30) -> list[dict]:
    """Télécharge (avec cache) puis parcourt le CSV pour produire le JSON slim."""
    csv_path = download(cache_dir, ttl_days=ttl_days)
    rows: list[dict] = []
    seen_specs: set[str] = set()
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter=";")
        for raw in reader:
            lib6 = (raw.get("mef_bcp_6_lib_l") or "").upper()
            # Filtre BTS : tous les niveaux mef6 commençant par "BREVET DE TECH.SUP"
            if "BREVET" not in lib6 or "TECH.SUP" not in lib6:
                continue
            lib11 = raw.get("mef_bcp_11_lib_l") or ""
            spec = canonical_specialty(lib11)
            seen_specs.add(spec)
            try:
                eff = int(raw.get("nombre_d_eleves_total") or 0)
            except ValueError:
                continue
            try:
                effF = int(raw.get("nombre_d_eleves_filles") or 0)
            except ValueError:
                effF = 0
            rows.append({
                "an": int(raw.get("Rentrée scolaire") or 0),
                "uai": (raw.get("UAI") or "").strip(),
                "nom": (raw.get("patronyme") or "").strip(),
                "cp": (raw.get("code_postal") or "").strip(),
                "insee": (raw.get("commune_d_implantation") or "").strip(),
                "com": (raw.get("commune_d_implantation_lib_l") or "").strip(),
                "sect": (raw.get("secteur_d_enseignement_lib_l") or "").strip(),
                "mef11": (raw.get("mef_bcp_11") or "").strip(),
                "lib11": lib11,
                "mef6": (raw.get("mef_bcp_6") or "").strip(),
                "lib6": raw.get("mef_bcp_6_lib_l") or "",
                "eff": eff,
                "effF": effF,
                "spec": spec,
            })
    print(f"  → {len(rows)} lignes BTS, {len(seen_specs)} spécialités canoniques")
    return rows
