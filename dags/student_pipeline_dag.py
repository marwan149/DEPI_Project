from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

from pipeline.etl import run_student_pipeline


def run_pipeline(**context):
    result = run_student_pipeline(build_warehouse=True, backup_existing_db=True)
    return result


with DAG(
    dag_id="student_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule=timedelta(days=1),
    catchup=False,
    tags=["student", "etl"],
    default_args={
        "owner": "data-team",
        "retries": 2,
        "retry_delay": timedelta(minutes=5),
        "email_on_failure": False,
    },
) as dag:
    task_run_pipeline = PythonOperator(
        task_id="run_student_pipeline",
        python_callable=run_pipeline,
    )

    task_run_pipeline
