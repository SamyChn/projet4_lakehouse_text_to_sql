"""Chargement du catalogue de donnees (RAG) et construction du contexte schema.

Pour un schema de quelques tables, le "RAG" consiste simplement a injecter TOUT
le schema + quelques exemples dans le prompt (cf. fiche : "RAG applique a un
schema de base"). Si le schema grossissait, on brancherait ici une recherche
vectorielle pour ne selectionner que les tables pertinentes.
"""
from pathlib import Path
import yaml

_CATALOG_PATH = Path(__file__).parent / "catalog.yaml"


def load_catalog() -> dict:
    with open(_CATALOG_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f)


def schema_as_text(catalog: dict) -> str:
    """Rend le schema sous forme lisible par le LLM (tables + colonnes + desc)."""
    lignes = []
    for t in catalog.get("tables", []):
        lignes.append(f"Table {t['name']} — {t.get('description', '')}")
        for c in t.get("columns", []):
            lignes.append(
                f"  - {c['name']} ({c.get('type', '')}) : {c.get('description', '')}"
            )
        lignes.append("")
    return "\n".join(lignes).strip()


def examples_as_text(catalog: dict) -> str:
    """Rend les exemples few-shot (question -> SQL)."""
    blocs = []
    for ex in catalog.get("examples", []):
        sql = ex["sql"].strip()
        blocs.append(f"Question : {ex['question']}\nSQL :\n{sql}")
    return "\n\n".join(blocs)


def table_names(catalog: dict) -> list[str]:
    return [t["name"] for t in catalog.get("tables", [])]
