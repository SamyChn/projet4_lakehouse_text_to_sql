"""Couche LLM (LangChain -> Ollama/Qwen, fallback Gemini/Mistral).

On utilise ChatOpenAI de langchain-openai : Ollama, Gemini et Mistral exposent
tous une API compatible OpenAI, donc un seul client suffit (cf. config.py).
Le LLM ne fait qu'UNE chose : question FR + schema -> requete SQL.
"""
import re

from langchain_openai import ChatOpenAI

from . import config
from .catalog import schema_as_text, examples_as_text, table_names

_SYSTEM_TEMPLATE = """Tu es un expert SQL PostgreSQL. Tu convertis une question \
en francais en UNE seule requete SQL PostgreSQL en LECTURE SEULE (SELECT).

Schema de la base (utilise STRICTEMENT ces tables/colonnes, n'invente rien) :
{schema}

Exemples :
{examples}

Regles imperatives :
- Reponds UNIQUEMENT par la requete SQL. Aucune explication, aucun texte, \
aucun bloc markdown, pas de point-virgule final.
- Utilise exclusivement les tables suivantes : {tables}.
- Dialecte PostgreSQL uniquement, requete SELECT uniquement.
- Interdiction absolue d'INSERT, UPDATE, DELETE, DROP, ALTER, CREATE.
- Si la question est ambigue, prends l'hypothese la plus raisonnable."""


def build_llm() -> ChatOpenAI:
    s = config.llm_settings()
    if not s["api_key"]:
        raise RuntimeError(
            f"Cle API manquante pour le fournisseur '{s['provider']}'. "
            "Renseigne LLM_API_KEY (ou GEMINI_API_KEY / MISTRAL_API_KEY)."
        )
    return ChatOpenAI(
        model=s["model"],
        base_url=s["base_url"],
        api_key=s["api_key"],
        temperature=0,          # deterministe : on veut du SQL stable
        timeout=60,
    )


def build_system_prompt(catalog: dict) -> str:
    return _SYSTEM_TEMPLATE.format(
        schema=schema_as_text(catalog),
        examples=examples_as_text(catalog),
        tables=", ".join(table_names(catalog)),
    )


def _extract_sql(raw: str) -> str:
    """Nettoie la sortie du LLM : retire le raisonnement Qwen et le markdown."""
    # 1. Retirer les blocs <think>...</think> (modeles Qwen3 "thinking").
    raw = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL | re.IGNORECASE)
    # 2. Retirer les cloture markdown ```sql ... ```.
    fence = re.search(r"```(?:sql)?\s*(.*?)```", raw, flags=re.DOTALL | re.IGNORECASE)
    if fence:
        raw = fence.group(1)
    # 3. Ne garder qu'a partir du premier SELECT/WITH.
    m = re.search(r"\b(select|with)\b", raw, flags=re.IGNORECASE)
    if m:
        raw = raw[m.start():]
    return raw.strip()


def generate_sql(llm: ChatOpenAI, system_prompt: str, question: str) -> str:
    """Question en francais -> SQL brut (non encore valide par les garde-fous)."""
    # Les modeles Qwen3 sont "thinking" : ils generent un long bloc <think>
    # avant de repondre, tres lent (surtout sans GPU). Pour du text-to-SQL ce
    # raisonnement est inutile : "/no_think" le desactive.
    if "qwen3" in (config.llm_settings()["model"] or ""):
        question = f"{question} /no_think"
    messages = [
        ("system", system_prompt),
        ("human", question),
    ]
    reponse = llm.invoke(messages)
    return _extract_sql(reponse.content)
