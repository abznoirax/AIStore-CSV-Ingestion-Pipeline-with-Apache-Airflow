from datetime import datetime, timedelta
import logging

from airflow import DAG
from airflow.operators.python import PythonOperator

from src.config import StorageConfig
from src.storage import ObjectStorageClient
from src.transform import transform_csv_dataframe

logger = logging.getLogger(__name__)

default_args = {
    "owner": "abolfazl",
    "retries": 3,
    "retry_delay": timedelta(minutes=2)
}

def process_incoming_csv_files() -> None:
    config = StorageConfig.from_env()
    storage = ObjectStorageClient(config)

    csv_keys = storage.list_new_csv_files()
    if not csv_keys:
        logger.info("No new CSV files found in %s", config.incoming_prefix)
        return

    for key in csv_keys:
        logger.info("Processing file: %s", key)
        df = storage.read_csv(key)
        transformed_df = transform_csv_dataframe(df)

        filename = key.split("/")[-1]
        out_key = storage.write_csv(transformed_df, filename)
        archived_key = storage.move_to_processed(key)

        logger.info("Saved output to %s and archived source to %s", out_key, archived_key)


with DAG(
    dag_id="csv_ingest_pipeline",
    default_args=default_args,
    description="Watch incoming CSVs in AIStore/S3, transform them, and archive source files",
    start_date=datetime(2026, 1, 1),
    schedule="*/1 * * * *",
    catchup=False,
    tags=["s3", "csv", "etl"]
) as dag:
    ingest_and_transform_task = PythonOperator(
        task_id="ingest_and_transform_csv",
        python_callable=process_incoming_csv_files
    )