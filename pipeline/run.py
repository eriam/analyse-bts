"""
Orchestration du pipeline.

Usage :
    python3 pipeline/run.py

Produit : pipeline/output/data.json

Chaque source est appelée de façon indépendante. Une source en échec ne casse
pas le pipeline : son erreur est consignée dans la métadonnée et les autres
sources continuent.
"""
from __future__ import annotations
import json
import traceback
from datetime import datetime, timezone
from pathlib import Path

from sources import inserjeunes, effectifs_csv

ROOT = Path(__file__).parent
REPO = ROOT.parent
CACHE = ROOT / "cache"
OUTPUT = ROOT / "output"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def safe_run(name: str, fn, *args, **kwargs):
    """Exécute fn et capture une éventuelle erreur sans casser le pipeline."""
    print(f"\n[{name}] démarrage…")
    try:
        result = fn(*args, **kwargs)
        print(f"[{name}] OK")
        return result, None
    except Exception as e:
        print(f"[{name}] ÉCHEC : {e}")
        traceback.print_exc()
        return None, str(e)


def main() -> None:
    OUTPUT.mkdir(exist_ok=True)
    data = {
        "metadata": {
            "version": "2026.1",
            "generated_at": now_iso(),
            "sources": [],
        },
        "etablissements": {},
    }

    # --- Source 1 : InserJeunes -----------------------------------------------
    ij_data, ij_err = safe_run(
        "InserJeunes", inserjeunes.run, CACHE / "inserjeunes"
    )
    if ij_data is not None:
        for uai, entries in ij_data.items():
            data["etablissements"].setdefault(uai, {})["insertion"] = entries
        print(f"  → {len(ij_data)} établissements BTS SIO avec données insertion")
    data["metadata"]["sources"].append({
        "id": "inserjeunes",
        "name": "InserJeunes voie professionnelle scolaire (CAP à BTS)",
        "url": inserjeunes.DATASET_PAGE,
        "producer": "DEPP",
        "license": "Licence Ouverte 2.0",
        "collected_at": now_iso(),
        "status": "ok" if ij_data is not None else "error",
        "error": ij_err,
        "count_etablissements": len(ij_data) if ij_data else 0,
    })

    # --- Source 2 : effectifs CSV (lignes BTS) --------------------------------
    csv_path = REPO / effectifs_csv.CSV_NAME
    eff_rows, eff_err = safe_run("Effectifs CSV", effectifs_csv.run, csv_path)
    data["metadata"]["sources"].append({
        "id": "effectifs_csv",
        "name": "Effectifs élèves voie pro / BTS — par niveau, sexe, MEF",
        "url": "https://www.data.gouv.fr/datasets/"
               "effectifs-des-eleves-en-voie-professionnelle-ou-bts-"
               "par-niveau-sexe-et-lycee-professionnel-"
               "date-dobservation-au-debut-du-mois-doctobre-chaque-annee",
        "producer": "DEPP",
        "license": "Licence Ouverte 2.0",
        "collected_at": now_iso(),
        "status": "ok" if eff_rows is not None else "error",
        "error": eff_err,
        "count_rows": len(eff_rows) if eff_rows else 0,
    })

    # --- Export final ---------------------------------------------------------
    output_file = OUTPUT / "data.json"
    output_file.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    size_ko = output_file.stat().st_size / 1024
    print(f"\nExport : {output_file}  ({size_ko:.0f} Ko, "
          f"{len(data['etablissements'])} établissements)")

    if eff_rows is not None:
        eff_file = OUTPUT / "bts_effectifs.json"
        eff_payload = {
            "metadata": {
                "generated_at": now_iso(),
                "source": "effectifs_csv",
                "count_rows": len(eff_rows),
            },
            "rows": eff_rows,
        }
        # Format compact (pas d'indent) : ce fichier est consommé par le
        # navigateur, la taille prime sur la lisibilité humaine.
        eff_file.write_text(
            json.dumps(eff_payload, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )
        size_mo = eff_file.stat().st_size / 1024 / 1024
        print(f"Export : {eff_file}  ({size_mo:.2f} Mo, "
              f"{len(eff_rows)} lignes BTS)")


if __name__ == "__main__":
    main()
