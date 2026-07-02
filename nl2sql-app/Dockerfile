FROM python:3.11-slim

WORKDIR /app

# Dependances (psycopg2-binary => pas besoin d'outils de build)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

# Conforme au service nl2sql-app du docker-compose de la fiche (port 8501)
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
