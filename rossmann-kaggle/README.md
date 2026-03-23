# Rossmann Kaggle — Data Initialization

One-time setup that uploads Rossmann Store Sales CSV files to Google Cloud Storage and creates two external BigQuery tables that the `my-agent` agent queries.

**GCP project:** `adk-test-490812`
**GCS bucket:** `gs://adk-data001`
**BigQuery dataset:** `rossmann_kaggle`

---

## Files in this directory

| File | Description |
|---|---|
| `train.csv` | Historical daily sales data (source: Kaggle `train.csv`) — **not in repo, download manually** |
| `store.csv` | Store metadata — types, assortment, competition, promotions (source: Kaggle `store.csv`) — **not in repo, download manually** |
| `create-bq-tables.sql` | DDL script that creates two external BQ tables pointing to the GCS files |

> **CSV files are excluded from the repository** (large binary data). After cloning, download them from the [Rossmann Store Sales Kaggle competition](https://www.kaggle.com/competitions/rossmann-store-sales/data) and place `train.csv` and `store.csv` in this directory before proceeding to Step 3.

---

## Prerequisites

- [Google Cloud SDK (`gcloud`)](https://cloud.google.com/sdk/docs/install) installed and authenticated
- Owner / Editor role on the GCP project, **or** the following IAM roles:
  - `roles/storage.admin` — to create the bucket and upload files
  - `roles/bigquery.dataEditor` + `roles/bigquery.user` — to create datasets and tables

Authenticate and set the project:

```bash
gcloud auth login
gcloud config set project adk-test-490812
```

---

## Step 1 — Create the GCS bucket

Skip this step if `gs://adk-data001` already exists.

```bash
gcloud storage buckets create gs://adk-data001 \
  --project=adk-test-490812 \
  --location=us-central1 \
  --uniform-bucket-level-access
```

> Change `--location` to match your preferred region. Use the same region for the BigQuery dataset (Step 2) to avoid cross-region egress charges.

---

## Step 2 — Create the BigQuery dataset

Skip this step if dataset `rossmann_kaggle` already exists.

```bash
bq mk \
  --project_id=adk-test-490812 \
  --dataset \
  --location=us-central1 \
  --description="Rossmann Store Sales data — source: Kaggle competition" \
  rossmann_kaggle
```

> `bq` is part of the Google Cloud SDK. Use the same region as the bucket.

---

## Step 3 — Upload CSV files to GCS

Upload both source files to the `rossmann-kaggle/` prefix in the bucket:

```bash
gcloud storage cp train.csv store.csv gs://adk-data001/rossmann-kaggle/
```

Verify the upload:

```bash
gcloud storage ls gs://adk-data001/rossmann-kaggle/
```

Expected output:

```
gs://adk-data001/rossmann-kaggle/store.csv
gs://adk-data001/rossmann-kaggle/train.csv
```

---

## Step 4 — Create external BigQuery tables

Run the DDL script with the `bq` CLI:

```bash
bq query \
  --project_id=adk-test-490812 \
  --use_legacy_sql=false \
  --location=us-central1 \
  < create-bq-tables.sql
```

This creates (or replaces) two external tables:

| Table | Source file | Rows (approx.) |
|---|---|---|
| `rossmann_kaggle.rossmann_train` | `gs://adk-data001/rossmann-kaggle/train.csv` | ~1 017 209 |
| `rossmann_kaggle.rossmann_stores` | `gs://adk-data001/rossmann-kaggle/store.csv` | ~1 115 |

---

## Step 5 — Verify

Run a quick sanity check directly in the terminal:

```bash
bq query \
  --project_id=adk-test-490812 \
  --use_legacy_sql=false \
  'SELECT COUNT(*) AS row_count FROM `adk-test-490812.rossmann_kaggle.rossmann_train`'
```

Or open the [BigQuery Console](https://console.cloud.google.com/bigquery?project=adk-test-490812) and browse the `rossmann_kaggle` dataset.

---

## Table schemas

### `rossmann_train`

| Column | Type | Description |
|---|---|---|
| Store | INT64 | Unique store identifier |
| DayOfWeek | INT64 | Day of the week: 1 = Monday, 7 = Sunday |
| Date | DATE | Sales date |
| Sales | INT64 | Store turnover on a given day (target variable). 0 when closed |
| Customers | INT64 | Number of customers on a given day |
| Open | INT64 | Whether the store was open: 0 = closed, 1 = open |
| Promo | INT64 | Whether the store ran a promotion: 0 = no, 1 = yes |
| StateHoliday | STRING | Public holiday type: `a` public holiday, `b` Easter, `c` Christmas, `0` none |
| SchoolHoliday | STRING | Whether public schools were closed: 0 = no, 1 = yes |

### `rossmann_stores`

| Column | Type | Description |
|---|---|---|
| Store | INT64 | Unique store identifier (join key) |
| StoreType | STRING | Store model: a, b, c, or d |
| Assortment | STRING | Assortment level: a = basic, b = extra, c = extended |
| CompetitionDistance | FLOAT64 | Distance in metres to the nearest competitor |
| CompetitionOpenSinceMonth | INT64 | Month competitor opened (1–12). NULL if unknown |
| CompetitionOpenSinceYear | INT64 | Year competitor opened. NULL if unknown |
| Promo2 | INT64 | Recurring promotion participation: 0 = no, 1 = yes |
| Promo2SinceWeek | INT64 | Calendar week Promo2 participation started. NULL if Promo2 = 0 |
| Promo2SinceYear | INT64 | Year Promo2 participation started. NULL if Promo2 = 0 |
| PromoInterval | STRING | Months new Promo2 rounds start, e.g. `Jan,Apr,Jul,Oct`. NULL if Promo2 = 0 |

---

## Notes

- The tables are **external** — BigQuery reads the CSV files directly from GCS on every query. No data is copied into BQ storage.
- Re-running `create-bq-tables.sql` uses `CREATE OR REPLACE`, so it is safe to run multiple times.
- The dataset name uses an underscore (`rossmann_kaggle`) because BigQuery does not allow hyphens in dataset names.
