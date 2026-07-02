"""Configuration centrale (fournisseur LLM + connexion PostgreSQL).

Tout passe par des variables d'environnement pour rester compatible avec le
docker-compose.yml de la fiche (LLM_BASE_URL, PG_DSN) tout en restant lançable
en local.
"""
import os

from dotenv import load_dotenv

# Charge automatiquement un fichier .env (a la racine de nl2sql-app) s'il existe,
# pour ne pas avoir a exporter les variables a la main.
load_dotenv()

# --- Fournisseur LLM -------------------------------------------------------
# ollama (par defaut, conforme a la fiche) | gemini | mistral (fallbacks gratuits)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").lower()

# Presets : chaque fournisseur expose une API compatible OpenAI, donc un seul
# client (langchain-openai / ChatOpenAI) suffit -> on ne change que base_url,
# la cle et le modele.
_PROVIDERS = {
    "ollama": {
        "base_url": os.getenv("LLM_BASE_URL", "http://localhost:11434/v1"),
        "api_key": os.getenv("LLM_API_KEY", "ollama"),  # Ollama ignore la cle
        "model": os.getenv("LLM_MODEL", "qwen3:4b"),
    },
    "gemini": {
        "base_url": os.getenv(
            "LLM_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"
        ),
        "api_key": os.getenv("LLM_API_KEY", os.getenv("GEMINI_API_KEY", "")),
        "model": os.getenv("LLM_MODEL", "gemini-2.0-flash"),
    },
    "mistral": {
        "base_url": os.getenv("LLM_BASE_URL", "https://api.mistral.ai/v1"),
        "api_key": os.getenv("LLM_API_KEY", os.getenv("MISTRAL_API_KEY", "")),
        "model": os.getenv("LLM_MODEL", "mistral-small-latest"),
    },
}


def llm_settings() -> dict:
    """Renvoie {base_url, api_key, model} pour le fournisseur selectionne."""
    if LLM_PROVIDER not in _PROVIDERS:
        raise ValueError(
            f"LLM_PROVIDER inconnu: {LLM_PROVIDER} (attendu: ollama|gemini|mistral)"
        )
    return {**_PROVIDERS[LLM_PROVIDER], "provider": LLM_PROVIDER}


# --- Connexion PostgreSQL (couche Gold) ------------------------------------
# La fiche fournit : postgresql://app:app12345@postgres/gold
PG_DSN = os.getenv("PG_DSN", "postgresql://app:app12345@localhost:5432/gold")

# Delai max d'une requete (ms) et plafond de lignes injecte par les garde-fous.
STATEMENT_TIMEOUT_MS = int(os.getenv("STATEMENT_TIMEOUT_MS", "10000"))
MAX_ROWS = int(os.getenv("MAX_ROWS", "100"))
