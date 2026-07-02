    from airflow.decorators import dag, task
    from datetime import datetime
    import random
    import json
    from kafka import KafkaProducer




    TEAMS = ["France", "Brazil", "Germany", "Argentina", "Spain", "Italy"]


    @dag(
        dag_id="kafka_match_producer",
        schedule="*/5 * * * *",
        start_date=datetime(2026, 1, 1),
        catchup=False
    )
    def kafka_producer_dag():

        @task
        def generate_and_send():
            producer = KafkaProducer(
                bootstrap_servers="kafka:9092",
                value_serializer=lambda v: json.dumps(v).encode("utf-8")
            )

            match_event = {
                "match_id": random.randint(1000, 9999),
                "home_team": random.choice(TEAMS),
                "away_team": random.choice(TEAMS),
                "home_score": random.randint(0, 5),
                "away_score": random.randint(0, 5),
                "minute": random.randint(1, 90),
                "event_type": random.choice(["goal", "foul", "yellow_card"])
            }

            producer.send("worldcup-matches", match_event)
            producer.flush()

            return match_event

        generate_and_send()


    kafka_producer_dag()