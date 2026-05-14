"""
InserJeunes — Insertion professionnelle des diplômés voie pro scolaire
formation fine (CAP, BAC PRO, BTS) au niveau ÉTABLISSEMENT × FORMATION DÉTAILLÉE.

Source : data.education.gouv.fr — dataset DEPP, mis à jour annuellement.
Dataset id : fr-en-inserjeunes-lycee_pro-formation-fine
Licence : Licence Ouverte 2.0.

Pourquoi cette variante et pas le dataset agrégé data.gouv.fr :
- la variante "par établissement" (data.gouv.fr) agrège tous les BTS du lycée
  en un seul enregistrement "niveau = BTS", inutilisable pour le BTS SIO seul.
- la variante "formation fine" expose chaque BTS distinct, avec le code MEF.

Filtre BTS SIO : Type diplome=BTS + libellé formation contient strictement
"services informatiques aux organisations" (pas "SIO" seul, qui matche
"professIOns immobilieres" par substring).

Sortie : dict {UAI: [{annee, option, taux_emploi_6/12/18/24m, taux_poursuite}]}
Une entrée par option (SISR, SLAM) et par millésime.
"""
from __future__ import annotations
from pathlib import Path
import time
import pandas as pd
import requests

# Export CSV depuis l'API Opendatasoft v2.1, séparateur ; et labels en clair
URL = (
    "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/"
    "fr-en-inserjeunes-lycee_pro-formation-fine/exports/csv"
    "?delimiter=%3B&use_labels=true"
)
DATASET_PAGE = (
    "https://data.education.gouv.fr/explore/dataset/"
    "fr-en-inserjeunes-lycee_pro-formation-fine/"
)
USER_AGENT = "dashboard-bts-sio/0.1 (+contact: eriam@mediavirtuel.com)"


def download(cache_dir: Path, ttl_days: int = 30) -> Path:
    """Télécharge le CSV avec cache local (TTL en jours)."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file = cache_dir / "inserjeunes-formation-fine.csv"
    if cache_file.exists():
        age_days = (time.time() - cache_file.stat().st_mtime) / 86400
        if age_days < ttl_days:
            return cache_file
    resp = requests.get(URL, timeout=120, headers={"User-Agent": USER_AGENT})
    resp.raise_for_status()
    cache_file.write_bytes(resp.content)
    return cache_file


def parse_bts_sio(csv_path: Path) -> pd.DataFrame:
    """Lit le CSV (encoding utf-8-sig pour le BOM) et filtre les lignes BTS SIO."""
    df = pd.read_csv(csv_path, sep=";", encoding="utf-8-sig", low_memory=False)
    type_dip = df["Type diplome"].astype(str).str.upper()
    lib_form = df["Libellé formation"].astype(str).str.lower()
    is_bts = type_dip.str.contains("BTS", na=False)
    # Filtre strict pour éviter le faux positif "profesSIOns immobilieres"
    is_sio = lib_form.str.contains(
        "services informatiques aux organisations", regex=False, na=False,
    )
    return df[is_bts & is_sio].copy()


def _detect_option(libelle: str) -> str | None:
    """Identifie SISR / SLAM / 1A à partir du libellé de formation."""
    lib = libelle.lower()
    if "option a" in lib or "sisr" in lib or "infrastructure" in lib:
        return "SISR"
    if "option b" in lib or "slam" in lib or "logicielles" in lib:
        return "SLAM"
    return None  # libellé générique (rare en formation fine)


def _annee_to_int(annee: str) -> int | None:
    """'cumul 2021-2022' -> 2022 (année de sortie)."""
    if not isinstance(annee, str):
        return None
    parts = annee.replace("cumul", "").strip().split("-")
    if len(parts) == 2 and parts[1].isdigit():
        return int(parts[1])
    if parts[0].isdigit():
        return int(parts[0])
    return None


def _f(v):
    """Cast tolérant en float."""
    try:
        if v is None or (isinstance(v, float) and pd.isna(v)):
            return None
        return float(v)
    except (ValueError, TypeError):
        return None


def to_dict_by_uai(df: pd.DataFrame) -> dict[str, list[dict]]:
    """Regroupe par UAI ; une entrée par millésime × option."""
    out: dict[str, list[dict]] = {}
    for _, row in df.iterrows():
        uai = str(row["UAI"]).strip().upper()
        if not uai or uai == "NAN":
            continue
        entry = {
            "annee_libelle": row.get("Année"),
            "annee_sortie": _annee_to_int(row.get("Année", "")),
            "libelle_formation": row.get("Libellé formation"),
            "code_mefstat11": row.get("Code formation mefstat11"),
            "option": _detect_option(str(row.get("Libellé formation", ""))),
            "taux_emploi_6_mois": _f(row.get("Taux emploi 6 mois")),
            "taux_emploi_12_mois": _f(row.get("Taux emploi 12 mois")),
            "taux_emploi_18_mois": _f(row.get("Taux emploi 18 mois")),
            "taux_emploi_24_mois": _f(row.get("Taux emploi 24 mois")),
            "taux_poursuite_etudes": _f(row.get("Taux poursuite études")),
        }
        out.setdefault(uai, []).append(entry)
    for uai in out:
        out[uai].sort(key=lambda e: (e["annee_sortie"] or 0, e["option"] or ""))
    return out


def run(cache_dir: Path) -> dict[str, list[dict]]:
    csv_path = download(cache_dir)
    df = parse_bts_sio(csv_path)
    return to_dict_by_uai(df)
