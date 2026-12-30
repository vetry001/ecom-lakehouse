# E-Commerce Lakehouse

A real-time data engineering pipeline that simulates an e-commerce platform, streams events through Kafka, lands them in a lakehouse (Bronze → Silver → Gold), and exposes analytics via a Dash dashboard.

## Architecture

<img width="3588" height="1608" alt="architecture" src="https://github.com/user-attachments/assets/1888384a-f9db-4cb5-a7b8-4d40c1abe741" />


```
Generators → Kafka → Consumer → data/batches/ (Bronze)
                                      ↓
                               dbt (Silver → Gold)
                                      ↓
                               Dashboard (Dash)
```

| Layer  | Description                                      |
|--------|--------------------------------------------------|
| Bronze | Raw JSON files landed from Kafka consumer        |
| Silver | Cleaned, structured tables in Databricks         |
| Gold   | Aggregated analytics models (dbt)                |

**Kafka topics:** `orders`, `payments`, `clickstream`

**Gold models:** `daily_revenue`, `top_products`, `customer_ltv`

---

## Prerequisites

- Python 3.12+
- Docker & Docker Compose (for Kafka)
- A Databricks workspace with a SQL warehouse
- A Databricks personal access token (PAT)

---

## Setup

### 1. Clone and create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in your Databricks credentials:

```
DATABRICKS_HOST=<your-workspace>.cloud.databricks.com
DATABRICKS_HTTP_PATH=/sql/1.0/warehouses/<warehouse-id>
DATABRICKS_TOKEN=<your-pat-token>
```

### 3. Generate master data

```bash
python -m generators.generate_master_data
```

Writes `data/customers.json` and `data/products.json`.

### 4. Start Kafka

```bash
docker compose up -d
```

---

## Running the Pipeline

Open two terminals from the project root.

### Terminal 1 — Kafka consumer (writes Bronze files)

```bash
source venv/bin/activate
python -m consumers.kafka_consumer
```

Polls Kafka and saves each event as a JSON file under `data/batches/{orders,payments,clickstream}/`.

### Terminal 2 — Event producer

```bash
source venv/bin/activate
python main.py
```

Generates and publishes one order + payment + clickstream event every 2 seconds. Stop with `Ctrl+C`.

---

## dbt (Silver → Gold)

Run from the `ecommerce_analytics/` directory:

```bash
cd ecommerce_analytics
source ../venv/bin/activate

# verify the Databricks connection
dbt debug

# install dbt packages
dbt deps

# build all Gold models
dbt run --select gold

# run data quality tests
dbt test --select gold
```

Models read from `workspace.silver` and materialise Gold tables in `workspace.gold`.

---

## Dashboard

```bash
source venv/bin/activate
python dashboard/app.py
```

Opens at **http://localhost:8050**. Shows live data from the three Gold tables — daily revenue, top products, and customer LTV.

Requires the `.env` file at the project root with the Databricks credentials.

---

## Stopping

```bash
# Stop producer / consumer
Ctrl+C

# Tear down Kafka
docker compose down
```

---

## Project Structure

```
ecom-lakehouse/
├── .env                           # Databricks credentials (not committed)
├── .env.example                   # Template for .env
├── main.py                        # Entry point — producer loop
├── docker-compose.yaml            # Kafka (KRaft mode)
├── requirements.txt
├── generators/
│   └── generate_master_data.py    # Seed customers & products
├── producers/
│   ├── orders_producer.py
│   ├── payments_producer.py
│   └── clicks_producer.py
├── consumers/
│   └── kafka_consumer.py          # Polls Kafka → saves JSON files
├── common/
│   ├── data_loader.py
│   └── utils.py
├── data/
│   ├── customers.json
│   ├── products.json
│   └── batches/                   # Bronze landing zone
│       ├── orders/
│       ├── payments/
│       └── clickstream/
├── ecommerce_analytics/           # dbt project
│   └── models/
│       └── gold/
│           ├── daily_revenue.sql
│           ├── top_products.sql
│           └── customer_ltv.sql
├── dashboard/
│   ├── app.py                     # Dash dashboard
│   └── Dockerfile
└── airflow/
    └── dags/
        └── gold_dbt_dag.py        # DAG to schedule dbt Gold run
```
