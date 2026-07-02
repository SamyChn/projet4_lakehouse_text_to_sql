# nl2sql-app — Couche Text-to-SQL (cœur IA)

Lot **Personne 3** du Projet 4. Transforme une **question en français** en requête
SQL, la sécurise, l'exécute sur PostgreSQL (Gold) et affiche **tableau + graphique**.

## Chaîne (fiche §7)

```
Question FR → LLM (schéma injecté / RAG) → SQL → GARDE-FOUS → PostgreSQL → tableau + graphique
```

## Conformité au stack imposé

| Élément | Fiche | Ici |
|---|---|---|
| LLM local | Ollama + Qwen `qwen3:4b` | endpoint OpenAI-compat `LLM_BASE_URL` |
| Fallback gratuit | Gemini Flash / Mistral | `LLM_PROVIDER=gemini\|mistral` |
| Orchestration LLM | LangChain | `langchain-openai` (`llm.py`) |
| RAG schéma | catalogue injecté | `catalog.yaml` + `catalog.py` |
| Base servie | PostgreSQL Gold | `PG_DSN` (`db.py`) |
| Interface | Streamlit | `app.py` |
| Garde-fous | lecture seule + liste blanche | `guardrails.py` + session PG read-only |

## Arborescence

```
nl2sql-app/
├── app.py                 # Interface Streamlit (chaîne complète)
├── nl2sql/
│   ├── config.py          # Fournisseur LLM + DSN Postgres (via env)
│   ├── catalog.yaml       # ← Catalogue de données (rempli par la Personne 2)
│   ├── catalog.py         # Chargement + mise en texte du schéma pour le prompt
│   ├── llm.py             # LangChain → Ollama/Gemini/Mistral + extraction SQL
│   ├── guardrails.py      # Validation SQL lecture seule (point central)
│   ├── db.py              # Exécution PostgreSQL en session read-only + timeout
│   └── charting.py        # Choix auto d'un graphique simple
├── sql/seed_bouchon.sql   # Schéma étoile bouchon + données factices (dev solo)
├── Dockerfile             # Service nl2sql-app (port 8501)
├── requirements.txt
└── .env.example
```

## Lancer en local (dev solo, sans attendre P1/P2)

```bash
# 1. Base bouchon (nécessite un PostgreSQL joignable via PG_DSN)
psql "postgresql://app:app12345@localhost:5432/gold" -f sql/seed_bouchon.sql

# 2. Modèle IA local
ollama pull qwen3:4b            # ou LLM_PROVIDER=gemini + GEMINI_API_KEY

# 3. App
python -m venv .venv && source .venv/bin/activate   # (Windows: .venv\Scripts\activate)
pip install -r requirements.txt
cp .env.example .env            # adapter si besoin
streamlit run app.py           # http://localhost:8501
```

## Lancer via Docker Compose (infra commune de la fiche)

Le service `nl2sql-app` (`build: ./nl2sql-app`, port `8501`) est déjà décrit dans
le `docker-compose.yml` de la fiche. `docker compose up -d` suffit.

## Les garde-fous (défense en profondeur)

1. **Statique** (`guardrails.py`) : une seule instruction, doit commencer par
   `SELECT`/`WITH`, refus de `INSERT/UPDATE/DELETE/DROP/ALTER/CREATE/…`,
   `LIMIT 100` forcé.
2. **Serveur** (`db.py`) : session PostgreSQL `default_transaction_read_only=on`
   + `statement_timeout`. Même un SQL passant le filtre ne peut rien écrire.

> Pour aller plus loin en prod : créer un rôle PostgreSQL dédié en lecture seule
> et pointer `PG_DSN` dessus (défense supplémentaire côté droits).

## Intégration avec l'équipe

- **Personne 2** remplit `nl2sql/catalog.yaml` (tables, colonnes, descriptions,
  3-4 exemples). C'est le seul fichier à synchroniser — plus les descriptions
  sont claires, meilleur est le SQL généré (fiche §12).
- Quand le vrai Gold est prêt, on ne touche pas au code : seul `catalog.yaml`
  et `PG_DSN` changent.
