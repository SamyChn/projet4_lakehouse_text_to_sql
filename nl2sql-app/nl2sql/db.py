"""Execution des requetes sur PostgreSQL (couche Gold).

2eme couche de garde-fou : la session est forcee en LECTURE SEULE cote serveur
(default_transaction_read_only) + statement_timeout. Meme si un SQL malveillant
passait le filtre statique, PostgreSQL refuserait toute ecriture.
"""
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from . import config

_engine: Engine | None = None


def get_engine() -> Engine:
    global _engine
    if _engine is None:
        # Options psycopg2 appliquees a CHAQUE connexion de l'engine :
        # - lecture seule (bloque toute ecriture au niveau serveur)
        # - timeout requete (evite qu'une requete generee parte en boucle)
        options = (
            f"-c default_transaction_read_only=on "
            f"-c statement_timeout={config.STATEMENT_TIMEOUT_MS}"
        )
        _engine = create_engine(
            config.PG_DSN,
            connect_args={"options": options},
            pool_pre_ping=True,
        )
    return _engine


def run_query(sql: str) -> pd.DataFrame:
    """Execute un SELECT valide et renvoie un DataFrame."""
    with get_engine().connect() as conn:
        return pd.read_sql_query(text(sql), conn)


def ping() -> bool:
    """Teste la connexion (pour l'indicateur d'etat de l'app)."""
    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
