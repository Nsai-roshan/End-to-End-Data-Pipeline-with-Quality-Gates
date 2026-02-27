# End-to-End Data Pipeline with Quality Gates

Production-style ELT project that ingests data from heterogeneous sources, validates it at each stage, transforms it with dbt, orchestrates execution with Airflow, exposes curated marts through a REST API, and supports BI exploration in Metabase.

## What this project demonstrates

- Ingestion from 3 source types:
  - REST API source via a local mock service
  - Flat-file source via CSV and generated Parquet
  - Database change data capture via Debezium on a transactional PostgreSQL source
- Layered dbt transformations:
  - `staging`
  - `intermediate`
  - `marts`
- Quality gates before and after transformation:
  - schema validation
  - freshness checks
  - referential integrity checks
  - statistical anomaly detection
- Airflow orchestration with retries, SLAs, failure callbacks, and task-level dependencies
- Lineage generation from source tables through dbt marts
- Final serving layer:
  - FastAPI REST service
  - Metabase dashboard-ready warehouse

## Architecture

```text
                    +----------------------+
                    |   mock-source-api    |
                    |   /orders endpoint   |
                    +----------+-----------+
                               |
                               v
                        Python ingestion

customers.csv  ----->  raw.customers_file
generated.parquet --> raw.products_file

source Postgres ---> Debezium ---> Kafka ---> CDC consumer ---> raw.orders_cdc

raw layer ---> validators ---> dbt staging ---> dbt intermediate ---> dbt marts
                                                       |
                                                       v
                                              marts.customer_sales
                                              marts.product_sales
                                                       |
                                 +---------------------+------------------+
                                 |                                        |
                                 v                                        v
                            FastAPI service                           Metabase
```

## Repository layout

```text
.
|-- airflow/
|   |-- dags/pipeline_dag.py
|   `-- Dockerfile
|-- api/
|   |-- app.py
|   |-- Dockerfile
|   `-- requirements.txt
|-- dbt/
|   |-- dbt_project.yml
|   |-- packages.yml
|   |-- profiles/profiles.yml
|   |-- models/
|   |   |-- staging/
|   |   |-- intermediate/
|   |   `-- marts/
|-- docker/
|   `-- postgres/init/
|-- ingestion/
|   |-- ingest_api.py
|   |-- ingest_files.py
|   |-- consume_cdc.py
|   |-- generate_parquet.py
|-- quality/
|   `-- validators.py
|-- lineage/generate_lineage.py
|-- source_api/
|-- data/customers.csv
|-- sql/init_warehouse.sql
|-- docker-compose.yml
`-- README.md
```

## Core design choices

### Separate source and warehouse systems

The project uses two PostgreSQL services:

- `source_postgres` acts like the transactional application database
- `warehouse_postgres` stores raw, transformed, and served analytics data

That separation matters because it mirrors how production teams avoid coupling operational workloads with analytics workloads.

### CDC is treated as a first-class ingestion path

Rather than pretending all data arrives as a clean batch, the project captures row-level changes from `public.orders` with Debezium and lands them in `raw.orders_cdc`. That gives you a concrete story around streaming ingestion, change capture, and late-arriving updates.

### Quality checks are pipeline gates, not a dashboard afterthought

The validators fail the pipeline when:

- expected schema elements are missing
- fresh data has not arrived recently enough
- fact rows no longer map to valid dimensions
- the latest daily revenue is statistically abnormal

This is the difference between a portfolio project that just moves data and one that shows operational discipline.

### dbt owns transformation semantics

The warehouse layer is intentionally split into:

- `staging` for source cleanup and typing
- `intermediate` for business logic composition
- `marts` for consumption-ready dimensional outputs

That makes the project easier to explain, test, and extend.

## Pipeline flow

The Airflow DAG runs this sequence:

1. Register the Debezium connector
2. Generate the Parquet file used by the file-ingestion path
3. Load CSV and Parquet data into the raw layer
4. Pull REST API records into the raw layer
5. Consume CDC events from Kafka into the warehouse
6. Run raw-layer quality checks
7. Execute `dbt run`
8. Execute `dbt test`
9. Run mart-level integrity and anomaly checks
10. Emit a lineage artifact from the dbt manifest

Each critical step has retries and the DAG includes an SLA plus a failure callback stub that can be wired into Slack, Teams, or PagerDuty.

## How to run

```bash
docker compose up --build
```

Then open:

- Airflow: `http://localhost:8080`
- API docs: `http://localhost:8000/docs`
- Metabase: `http://localhost:3000`
- Mock source API: `http://localhost:8081/orders`

Trigger DAG `end_to_end_quality_pipeline` from Airflow.

## Why this reads like production work

- Separate source and warehouse PostgreSQL instances
- Debezium + Kafka CDC into the analytics warehouse
- dbt models organized into staging, intermediate, and marts
- Quality gates that stop the DAG on bad data
- Lineage artifact generated from dbt metadata
- Final data exposed both to applications and BI consumers

## How to talk about it in interviews

If you need to explain the project clearly to a recruiter, hiring manager, or panel, the strongest framing is:

"I built a Dockerized analytics platform that ingests batch, API, and CDC data into PostgreSQL, enforces data quality before and after transformations, models the warehouse in dbt, orchestrates execution in Airflow, and serves curated marts through both an API and a BI layer."

That sentence is concrete, production-oriented, and maps directly to common data engineering work.

## Gaps and realistic next steps

This repository is intentionally built to be credible and teachable, but there are obvious directions to take it further:

- add persistent alert delivery instead of a logging callback
- materialize dbt docs and host them
- add CI to run linting and container validation
- add Great Expectations if you want richer validation metadata and data docs
- replace local Postgres with a cloud warehouse if you want a cloud-native variant
