from dataclasses import dataclass
import os

@dataclass(frozen=True)
class StorageConfig:
    endpoint_url: str
    access_key: str
    secret_key: str
    bucket_name: str
    incoming_prefix: str = "incoming/"
    processed_prefix: str = "processed/"
    output_prefix: str = "output/"
    region_name: str = "us-east-1"

    @classmethod
    def from_env(cls) -> "StorageConfig":
        return cls(
            endpoint_url=os.environ["S3_ENDPOINT_URL"],
            access_key=os.environ["S3_ACCESS_KEY"],
            secret_key=os.environ["S3_SECRET_KEY"],
            bucket_name=os.environ["S3_BUCKET_NAME"],
            incoming_prefix=os.getenv("S3_INCOMING_PREFIX", "incoming/"),
            processed_prefix=os.getenv("S3_PROCESSED_PREFIX", "processed/"),
            output_prefix=os.getenv("S3_OUTPUT_PREFIX", "output/"),
            region_name=os.getenv("S3_REGION_NAME", "us-east-1"),
        )