from airflow.decorators import dag, task
from datetime import datetime
import pandas as pd

from confluent_kafka import DeserializingConsumer
from confluent_kafka.serialization import StringDeserializer
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.avro import AvroDeserializer

from storage.minio_client import client, upload_to_minio

SCHEMA_REGISTRY_URL = "http://schema-registry:8081"

schema_registry_client = SchemaRegistryClient(
    {"url": SCHEMA_REGISTRY_URL}
)

with open("/opt/airflow/schemas/match_event.avsc", "r") as f:
    schema_str = f.read()

avro_deserializer = AvroDeserializer(
    schema_registry_client=schema_registry_client,
    schema_str=schema_str,
)

@dag(
    dag_id="kafka_match_consumer",
    schedule="*/5 * * * *",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    max_active_runs=1,
    tags=["kafka", "bronze"],
)
def kafka_consumer_dag():

    @task
    def consume_kafka():

        consumer = DeserializingConsumer(
            {
                "bootstrap.servers": "kafka:9092",
                "group.id": "worldcup-consumer-group",
                "auto.offset.reset": "earliest",
                "key.deserializer": StringDeserializer("utf_8"),
                "value.deserializer": avro_deserializer,
            }
        )

        consumer.subscribe(["worldcup-matches"])

        messages = []

        try:

            while True:

                msg = consumer.poll(1.0)

                if msg is None:
                    break

                if msg.error():
                    print(msg.error())
                    continue

                messages.append(msg.value())

        finally:
            consumer.close()

        return messages

    @task
    def transform(messages):

        if len(messages) == 0:
            return None

        df = pd.DataFrame(messages)

        return {
            "df": df,
            "source": "kafka",
            "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S"),
        }

    @task
    def load(payload):

        if payload is None:
            print("No new messages.")
            return

        upload_to_minio(
            client=client,
            payload=payload,
            bucket="bronze",
            name="kafka",
        )

        print("Data uploaded to MinIO.")

    load(
        transform(
            consume_kafka()
        )
    )


kafka_consumer_dag()