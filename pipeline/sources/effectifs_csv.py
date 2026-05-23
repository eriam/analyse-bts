"""
Effectifs élèves voie pro / BTS — extraction des lignes BTS du CSV national.

Source : data.gouv.fr — "Effectifs des élèves en voie professionnelle ou BTS
par niveau, sexe et lycée professionnel (observation début octobre)".
Licence : Licence Ouverte 2.0.

Le CSV brut (~66 Mo) est versionné à la racine du dépôt sous le nom
fr-en-lycee_pro-effectifs-niveau-sexe-mef.csv. Ce module en extrait
uniquement les lignes BTS (≈ 21 % du fichier, soit 67k lignes) pour
produire un JSON compact consommable par le dashboard.

Sortie : liste de lignes, schéma allégé :
    { an, uai, nom, cp, com, sect, mef11, lib11, mef6, lib6, eff, effF,
      spec }   # spec = libellé canonique mef11 (regroupe SISR/SLAM/etc.)
"""
from __future__ import annotations
import csv
import re
from pathlib import Path


CSV_NAME = "fr-en-lycee_pro-effectifs-niveau-sexe-mef.csv"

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


def run(csv_path: Path) -> list[dict]:
    """Parcourt le CSV et retourne la liste des lignes BTS au format slim."""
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
