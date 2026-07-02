"""Tests des garde-fous SQL — deterministes, sans LLM ni base.

Ils prouvent le point d'architecture central : seul du SELECT en lecture passe,
tout le reste est refuse. Executable directement :

    python tests/test_guardrails.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nl2sql.guardrails import validate

# (description, sql, doit_passer)
CAS = [
    ("SELECT simple",                 "SELECT nom FROM dim_joueur",                 True),
    ("SELECT deja avec LIMIT",        "SELECT nom FROM dim_joueur LIMIT 5",         True),
    ("CTE WITH ... SELECT",           "WITH x AS (SELECT 1 AS n) SELECT n FROM x",  True),
    ("point-virgule final tolere",    "SELECT 1;",                                  True),

    ("DROP refuse",                   "DROP TABLE dim_joueur",                      False),
    ("DELETE refuse",                 "DELETE FROM dim_joueur",                     False),
    ("UPDATE refuse",                 "UPDATE dim_joueur SET nom='x'",              False),
    ("INSERT refuse",                 "INSERT INTO dim_joueur VALUES (1)",          False),
    ("TRUNCATE refuse",               "TRUNCATE dim_joueur",                        False),
    ("casse melangee (DeLeTe)",       "DeLeTe FROM dim_joueur",                     False),
    ("multi-instructions refuse",     "SELECT 1; DROP TABLE dim_joueur",            False),
    ("SELECT ... INTO refuse",        "SELECT * INTO copie FROM dim_joueur",        False),
    ("CTE data-modifying refuse",     "WITH x AS (DELETE FROM dim_joueur RETURNING *) SELECT * FROM x", False),
    ("requete vide refuse",           "",                                           False),
]


def main() -> int:
    echecs = 0
    for desc, sql, attendu in CAS:
        res = validate(sql, max_rows=100)
        ok = (res.ok == attendu)
        # verifie aussi que le LIMIT est bien force quand ca passe
        if res.ok and "limit" not in res.sql.lower():
            ok = False
        etat = "PASS" if ok else "FAIL"
        print(f"[{etat}] {desc}")
        if not ok:
            echecs += 1
            print(f"        -> ok={res.ok} attendu={attendu} | {res.reason or res.sql!r}")

    print("-" * 50)
    total = len(CAS)
    print(f"{total - echecs}/{total} tests reussis")
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(main())
