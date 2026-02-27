import json
from datetime import datetime, timedelta

import requests
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator


PROJECT_ROOT = "/opt/project"


def alert_failure(context) -> None:
    message = {
        "dag_id": context["dag"].dag_id,
        "task_id": context["task_instance"].task_id,
        "run_id": context["run_id"],
    }
    print(f"ALERT: {json.dumps(message)}")


def register_connector() -> None:
    payload = {
        "name": "source-postgres-orders",
        "config": {
            "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
            "plugin.name": "pgoutput",
            "database.hostname": "source_postgres",
            "database.port": "5432",
            "database.user": "app_user",
            "database.password": "app_pass",
            "database.dbname": "source_app",
            "database.server.name": "dbserver1",
            "table.include.list": "public.orders",
            "topic.prefix": "dbserver1",
        },
    }
    response = requests.post("http://connect:8083/connectors", json=payload, timeout=30)
    if response.status_code not in (200, 201, 409):
        raise RuntimeError(f"connector registration failed: {response.status_code} {response.text}")


default_args = {
    "owner": "data-engineering",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
    "sla": timedelta(minutes=20),
    "on_failure_callback": alert_failure,
}

with DAG(
    dag_id="end_to_end_quality_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule_interval=None,
    catchup=False,
    default_args=default_args,
    tags=["elt", "quality", "cdc", "dbt"],
) as dag:
    register_debezium = PythonOperator(
        task_id="register_debezium_connector",
        python_callable=register_connector,
    )

    generate_parquet = BashOperator(
        task_id="generate_parquet",
        bash_command=f"python {PROJECT_ROOT}/ingestion/generate_parquet.py",
    )

    ingest_files = BashOperator(
        task_id="ingest_files",
        bash_command=f"python {PROJECT_ROOT}/ingestion/ingest_files.py",
    )

    ingest_api = BashOperator(
        task_id="ingest_api",
        bash_command=f"python {PROJECT_ROOT}/ingestion/ingest_api.py",
    )

    consume_cdc = BashOperator(
        task_id="consume_cdc",
        bash_command=f"python {PROJECT_ROOT}/ingestion/consume_cdc.py",
    )

    validate_raw = BashOperator(
        task_id="validate_raw",
        bash_command=f"python {PROJECT_ROOT}/quality/validators.py --check raw",
    )

    dbt_run = BashOperator(
        task_id="dbt_run",
        cwd=f"{PROJECT_ROOT}/dbt",
        bash_command="dbt run --profiles-dir /opt/project/dbt/profiles",
    )

    dbt_test = BashOperator(
        task_id="dbt_test",
        cwd=f"{PROJECT_ROOT}/dbt",
        bash_command="dbt test --profiles-dir /opt/project/dbt/profiles",
    )

    validate_marts = BashOperator(
        task_id="validate_marts",
        bash_command=f"python {PROJECT_ROOT}/quality/validators.py --check marts",
    )

    generate_lineage = BashOperator(
        task_id="generate_lineage",
        bash_command=f"python {PROJECT_ROOT}/lineage/generate_lineage.py",
    )

    register_debezium >> generate_parquet >> [ingest_files, ingest_api, consume_cdc]
    [ingest_files, ingest_api, consume_cdc] >> validate_raw >> dbt_run >> dbt_test >> validate_marts >> generate_lineage
