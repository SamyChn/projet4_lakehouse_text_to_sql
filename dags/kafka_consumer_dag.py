from airflow.decorators import dag, task
from datetime import datetime
import json
from kafka import KafkaConsumer
import pandas as pd

from storage.minio_client import client, upload_to_minio


@dag(
    dag_id="kafka_match_consumer",
    schedule="*/5 * * * *",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    max_active_runs=1
)
def kafka_consumer_dag():

    @task
    def consume_kafka():
        consumer = KafkaConsumer(
            "worldcup-matches",
            bootstrap_servers="kafka:9092",
            group_id="worldcup-consumer-group",
            value_deserializer=lambda x: json.loads(x.decode("utf-8")),
            auto_offset_reset="earliest",
            enable_auto_commit=True,
            consumer_timeout_ms=5000
        )

        messages = []

        for msg in consumer:
            messages.append(msg.value)

        return messages


    @task
    def transform(messages):

        if not messages:
            return None

        df = pd.DataFrame(messages)

        return {
            "df": df,
            "source": "kafka",
            "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S")
        }


    @task
    def load(payload):

        if payload is None:
            return "no data"

        upload_to_minio(
            client=client,
            payload=payload,
            bucket="bronze",
            name="kafka"
        )

        return "stored in minio"


    messages = consume_kafka()
    payload = transform(messages)
    load(payload)


kafka_consumer_dag()