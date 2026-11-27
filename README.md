# S3 / AIStore CSV Ingestion Pipeline with Apache Airflow

An automated data ingestion and transformation pipeline that watches an S3-compatible object store (**MinIO AIStore**) for incoming `.csv` files, processes them with `pandas` inside **Apache Airflow**, writes cleaned outputs to an output prefix, and archives processed source files.

## Architecture & Flow

1. **Upload:** A `.csv` file is placed in `<bucket>/<incoming_prefix>/` (e.g., `bucket1/incoming/data.csv`).
2. **Orchestration:** An Apache Airflow DAG (`csv_ingest_pipeline`) runs on its configured schedule (or is triggered manually).
3. **Ingestion & Transform:** `ObjectStorageClient` lists and reads incoming `.csv` files via `boto3`, and `transform_csv_dataframe` cleans empty rows, normalizes column names, trims whitespace from text columns, and appends a `processed_at_utc` timestamp.
4. **Publish & Archive:** The transformed CSV is written to `<bucket>/<output_prefix>/`, and the original file is copied to `<bucket>/<processed_prefix>/` and deleted from `<incoming_prefix>/`.

## Project Structure

.
├── dags/
│   └── csv_ingest_pipeline.py    # Airflow DAG definition and task entrypoint
├── src/
│   ├── __init__.py
│   ├── config.py                 # Environment-backed StorageConfig dataclass
│   ├── storage.py                # S3 / MinIO AIStore client wrapper (boto3 + pandas)
│   └── transform.py              # DataFrame cleaning and enrichment logic
├── tests/
│   ├── __init__.py
│   └── test_transform.py         # Unit tests for transformation logic
├── docker-compose.yaml           # Airflow services (Postgres, Redis, scheduler, worker, apiserver)
├── .env                          # Local environment variables (do not commit secrets)
├── .gitignore
└── README.md




## Prerequisites

* **Docker** and **Docker Compose v2**
* A running **MinIO AIStore** (or S3-compatible) instance with a target bucket created (e.g., `bucket1`) and valid Access Key / Secret Key credentials

## Configuration

Create a `.env` file in the project root (do **not** commit real credentials to Git):

AIRFLOW_UID=1000
FERNET_KEY=<your_generated_fernet_key>

# S3 / MinIO AIStore connection
S3_ENDPOINT_URL=[http://host.docker.internal:9090](http://host.docker.internal:9090)
S3_ACCESS_KEY=<your_access_key>
S3_SECRET_KEY=<your_secret_key>
S3_BUCKET_NAME=bucket1
S3_INCOMING_PREFIX=incoming/
S3_PROCESSED_PREFIX=processed/
S3_OUTPUT_PREFIX=output/


Notes for Linux / Docker networking:

* Ensure `extra_hosts: ["host.docker.internal:host-gateway"]` is configured on Airflow services in `docker-compose.yaml` if AIStore runs on the host machine.
* Verify whether your AIStore S3 API port is `9090` (mapped to container port `9000`) while the web console port is `9091`.

## Setup & Usage

1. **Initialize Airflow database and user:**
docker compose up airflow-init




2. **Start all Airflow services:**
docker compose up -d



3. **Open the Airflow UI:**
Visit `http://localhost:8080` and sign in with the configured admin credentials.
4. **Test the pipeline:**
* Upload a `.csv` file to `<S3_BUCKET_NAME>/<S3_INCOMING_PREFIX>` (for example `bucket1/incoming/sample.csv`).
* Unpause and trigger `csv_ingest_pipeline` in Airflow.
* Check `<S3_BUCKET_NAME>/<S3_OUTPUT_PREFIX>` for the transformed CSV and `<S3_BUCKET_NAME>/<S3_PROCESSED_PREFIX>` for the archived source file.



## Running Tests

If you run unit tests locally with `pytest`:

pytest



