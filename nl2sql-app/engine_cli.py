"""Demo en ligne de commande du MOTEUR text-to-SQL (perimetre Personne 3).

Question en francais -> LLM (schema injecte) -> SQL -> garde-fous.
N'execute RIEN sur la base (l'execution + l'affichage = Personne 4).
Sert a tester/demontrer le moteur seul.

Usage :
    python engine_cli.py "Quels sont les 3 meilleurs buteurs ?"
    python engine_cli.py            # mode interactif
"""
import sys

from nl2sql.catalog import load_catalog
from nl2sql.llm import build_llm, build_system_prompt, generate_sql
from nl2sql.guardrails import validate


def traiter(llm, system_prompt, question: str) -> None:
    print(f"\nQuestion : {question}")
    sql = generate_sql(llm, system_prompt, question)
    verdict = validate(sql)
    if verdict.ok:
        print("SQL valide (transmis a P4 pour execution) :")
        print(verdict.sql)
    else:
        print(f"REFUSE par les garde-fous : {verdict.reason}")
        print(f"(SQL genere refuse : {sql!r})")


def main() -> None:
    llm = build_llm()
    system_prompt = build_system_prompt(load_catalog())

    if len(sys.argv) > 1:
        traiter(llm, system_prompt, " ".join(sys.argv[1:]))
        return

    print("Moteur text-to-SQL (Ctrl+C pour quitter).")
    while True:
        try:
            q = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            break
        if q:
            traiter(llm, system_prompt, q)


if __name__ == "__main__":
    main()
