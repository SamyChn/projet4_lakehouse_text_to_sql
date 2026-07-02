"""Application text-to-SQL — Streamlit.

Chaine complete (fiche, section 7) :
  Question FR -> LLM (schema injecte) -> SQL -> GARDE-FOUS -> execution PG -> tableau + graphique

Lancement local :  streamlit run app.py
Dans Docker       :  service nl2sql-app (port 8501) du docker-compose de la fiche.
"""
import streamlit as st

from nl2sql import config, db
from nl2sql.catalog import load_catalog
from nl2sql.llm import build_llm, build_system_prompt, generate_sql
from nl2sql.guardrails import validate
from nl2sql.charting import suggest_chart

st.set_page_config(page_title="Coupe du Monde — Text-to-SQL", page_icon="⚽", layout="wide")


# --- Ressources mises en cache ---------------------------------------------
@st.cache_resource
def _catalog():
    return load_catalog()


@st.cache_resource
def _llm():
    return build_llm()


@st.cache_resource
def _system_prompt():
    return build_system_prompt(_catalog())


# --- Barre laterale : etat de la stack -------------------------------------
with st.sidebar:
    st.header("⚙️ Configuration")
    settings = config.llm_settings()
    st.write(f"**LLM** : `{settings['provider']}` — `{settings['model']}`")
    st.write(f"**Endpoint** : `{settings['base_url']}`")
    st.write(f"**Plafond lignes** : {config.MAX_ROWS}")
    st.divider()
    if db.ping():
        st.success("PostgreSQL connecte (lecture seule).")
    else:
        st.error("PostgreSQL injoignable — verifie PG_DSN / le service postgres.")
    with st.expander("Tables disponibles"):
        for t in _catalog()["tables"]:
            st.markdown(f"- `{t['name']}` — {t['description']}")


# --- Zone principale --------------------------------------------------------
st.title("⚽ Exploration des Coupes du Monde en langage naturel")
st.caption("Pose ta question en francais — aucune ligne de SQL a ecrire.")

question = st.text_input(
    "Ta question",
    placeholder="Ex : Quels sont les 5 meilleurs buteurs toutes editions confondues ?",
)
lancer = st.button("Envoyer", type="primary")

# Quelques questions d'exemple cliquables (pratique pour la demo).
st.markdown("**Exemples :**")
exemples = [
    "Combien de buts ont ete marques a chaque edition ?",
    "Quels sont les 5 meilleurs buteurs toutes editions confondues ?",
    "Combien de buts en seconde periode depuis 2000 ?",
]
cols = st.columns(len(exemples))
for col, ex in zip(cols, exemples):
    if col.button(ex, key=ex):
        question, lancer = ex, True


if lancer and question.strip():
    # 1. Generation du SQL par le LLM.
    with st.spinner("Le modele genere la requete SQL..."):
        try:
            sql_brut = generate_sql(_llm(), _system_prompt(), question)
        except Exception as e:
            st.error(f"Erreur d'appel au LLM : {e}")
            st.stop()

    # 2. Garde-fous (lecture seule, liste blanche, LIMIT force).
    verdict = validate(sql_brut, max_rows=config.MAX_ROWS)

    st.subheader("Requete SQL generee")
    st.code(verdict.sql or sql_brut, language="sql")

    if not verdict.ok:
        st.error(f"⛔ Requete refusee par les garde-fous : {verdict.reason}")
        st.stop()

    # 3. Execution + restitution.
    with st.spinner("Execution sur PostgreSQL..."):
        try:
            df = db.run_query(verdict.sql)
        except Exception as e:
            st.error(f"Erreur d'execution SQL : {e}")
            st.stop()

    st.subheader(f"Resultat — {len(df)} ligne(s)")
    if df.empty:
        st.info("Aucun resultat.")
    else:
        st.dataframe(df, use_container_width=True)
        chart = suggest_chart(df)
        if chart:
            data = df.set_index(chart["x"])[[chart["y"]]]
            if chart["type"] == "bar":
                st.bar_chart(data)
            else:
                st.line_chart(data)
