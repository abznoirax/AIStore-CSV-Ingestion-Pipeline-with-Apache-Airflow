from io import BytesIO, StringIO
import boto3
import pandas as pd

from src.config import StorageConfig


class ObjectStorageClient:
    def __init__(self, config: StorageConfig) -> None:
        self.config = config
        self.client = boto3.client(
            "s3",
            endpoint_url=config.endpoint_url,
            aws_access_key_id=config.access_key,
            aws_secret_access_key=config.secret_key,
            region_name=config.region_name,
        )

    def list_new_csv_files(self) -> list[str]:
        response = self.client.list_objects_v2(
            Bucket=self.config.bucket_name,
            Prefix=self.config.incoming_prefix,
        )
        contents = response.get("Contents", [])
        csv_keys: list[str] = []

        for obj in contents:
            key = obj["Key"]
            if key.endswith("/") or not key.lower().endswith(".csv"):
                continue
            csv_keys.append(key)

        return sorted(csv_keys)

    def read_csv(self, key: str) -> pd.DataFrame:
        obj = self.client.get_object(Bucket=self.config.bucket_name, Key=key)
        raw_bytes = obj["Body"].read()
        return pd.read_csv(BytesIO(raw_bytes))

    def write_csv(self, df: pd.DataFrame, filename: str) -> str:
        clean_name = filename.lstrip("/")
        out_key = f"{self.config.output_prefix.rstrip('/')}/{clean_name}"
        buffer = StringIO()
        df.to_csv(buffer, index=False)

        self.client.put_object(
            Bucket=self.config.bucket_name,
            Key=out_key,
            Body=buffer.getvalue().encode("utf-8"),
            ContentType="text/csv",
        )

        return out_key

    def move_to_processed(self, source_key: str) -> str:
        filename = source_key.split("/")[-1]
        dest_key = f"{self.config.processed_prefix.rstrip('/')}/{filename}"

        self.client.copy_object(
            Bucket=self.config.bucket_name,
            CopySource={"Bucket": self.config.bucket_name, "Key": source_key},
            Key=dest_key,
        )
        self.client.delete_object(Bucket=self.config.bucket_name, Key=source_key)
        return dest_key