"""Garde-fous SQL — POINT D'ARCHITECTURE CENTRAL (fiche, section 12).

Objectif : le SQL genere par le LLM doit etre execute en LECTURE SEULE.
Defense en profondeur = 2 couches :
  1. Ici : validation statique (liste blanche + refus des mots-cles dangereux).
  2. Cote base (db.py) : session PostgreSQL forcee en read-only + timeout.

On renvoie un objet resultat plutot qu'une exception pour afficher un message
clair a l'utilisateur.
"""
import re
from dataclasses import dataclass

import sqlparse

# Mots-cles interdits, cherches n'importe ou dans la requete (y compris dans une
# CTE data-modifying du type `WITH x AS (INSERT ...)`).
_FORBIDDEN = [
    "insert", "update", "delete", "drop", "alter", "create", "truncate",
    "grant", "revoke", "merge", "copy", "call", "execute", "vacuum",
    "comment", "reindex", "attach", "into",  # 'into' bloque SELECT ... INTO
]
_FORBIDDEN_RE = re.compile(r"\b(" + "|".join(_FORBIDDEN) + r")\b", re.IGNORECASE)

# Une requete valide commence par SELECT ou WITH (CTE en lecture seule).
_ALLOWED_START = ("select", "with")


@dataclass
class GuardResult:
    ok: bool
    sql: str            # SQL nettoye (avec LIMIT force) si ok
    reason: str = ""    # motif de refus si ko


def _strip_comments_and_semicolons(sql: str) -> str:
    sql = sqlparse.format(sql, strip_comments=True).strip()
    return sql.rstrip(";").strip()


def _has_top_level_limit(sql: str) -> bool:
    # Suffisant pour notre cas : on cherche un LIMIT hors sous-requete finale.
    return re.search(r"\blimit\b\s+\d+\s*$", sql, re.IGNORECASE) is not None


def validate(sql: str, max_rows: int = 100) -> GuardResult:
    if not sql or not sql.strip():
        return GuardResult(False, "", "Requete vide.")

    sql = _strip_comments_and_semicolons(sql)

    # 1. Une seule instruction.
    statements = [s for s in sqlparse.parse(sql) if str(s).strip()]
    if len(statements) != 1:
        return GuardResult(False, "", "Plusieurs instructions detectees (une seule autorisee).")

    # 2. Doit commencer par SELECT ou WITH.
    if not sql.lower().lstrip().startswith(_ALLOWED_START):
        return GuardResult(False, "", "Seules les requetes SELECT (lecture) sont autorisees.")

    # 3. Aucun mot-cle dangereux.
    m = _FORBIDDEN_RE.search(sql)
    if m:
        return GuardResult(False, "", f"Mot-cle interdit detecte : {m.group(1).upper()}.")

    # 4. Plafonner le nombre de lignes.
    if not _has_top_level_limit(sql):
        sql = f"{sql}\nLIMIT {max_rows}"

    return GuardResult(True, sql)
