from minio import Minio
from io import BytesIO

client = Minio(
    "minio:9000",
    access_key="minio",
    secret_key="minio12345",
    secure=False
)


def upload_to_minio(client, payload, bucket, name):

    df = payload["df"]
    timestamp = payload["timestamp"]
    source = payload["source"]

    buffer = BytesIO()
    df.to_parquet(buffer, index=False)
    buffer.seek(0)

    object_name = f"{source}/{timestamp}/{name}.parquet"

    client.put_object(
        bucket,
        object_name,
        buffer,
        length=buffer.getbuffer().nbytes,
        content_type="application/octet-stream"
    )