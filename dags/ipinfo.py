import datetime as dt
from typing import Any, Dict
from airflow.providers.standard.operators.python import PythonOperator
from airflow.sdk import DAG
import requests

dag = DAG(
    dag_id="ipinfo",
    schedule=dt.timedelta(minutes=10),
    catchup=False,
    start_date=dt.datetime(year=2022, month=1, day=1),
)


def _ipconfig(output_file_name: str):
    resp = requests.get("https://ipconfig.io/json")
    resp.raise_for_status()
    info: Dict[str, Any] = resp.json()
    with open(output_file_name, "a", encoding="utf-8") as output_file:
        output_file.write(f"{info['ip']} @ {info['country']}")
        output_file.flush()


ipconfig = PythonOperator(
    task_id="request_ip_country",
    python_callable=_ipconfig,
    op_kwargs={"output_file_name": "/outputs/{{ dag_run.run_after | ts_nodash }}.txt"},
    dag=dag,
)
