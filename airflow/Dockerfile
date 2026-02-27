FROM apache/airflow:2.10.3-python3.11

WORKDIR /opt/project
COPY ingestion/requirements.txt /tmp/ingestion-requirements.txt
COPY quality/requirements.txt /tmp/quality-requirements.txt
RUN pip install --no-cache-dir -r /tmp/ingestion-requirements.txt -r /tmp/quality-requirements.txt dbt-postgres==1.8.2 requests==2.32.3
