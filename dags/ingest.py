from airflow.decorators import dag, task
from datetime import datetime

from ingestion.file_scanner import load_local_folder
from ingestion.github_loader import load_github_sources
from storage.minio_client import client, upload_to_minio


@dag(
    dag_id="worldcup_dynamic_ingestion",
    schedule="*/5 * * * *",
    start_date=datetime(2026, 7, 1),
    catchup=False,
    max_active_runs=1
)
def worldcup_dynamic():

    @task
    def extract_local():
        return load_local_folder()


    @task
    def extract_github():
        return load_github_sources()


    @task
    def load_to_bronze(local_data, github_data):

        all_data = {**local_data, **github_data}

        for name, payload in all_data.items():
            upload_to_minio(client, payload, "bronze", name)


    local = extract_local()
    github = extract_github()

    load_to_bronze(local, github)


worldcup_dynamic()