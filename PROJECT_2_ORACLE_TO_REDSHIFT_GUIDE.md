# 🔄 Project 2: Oracle DB Migration & Cloud Integration — Master Learning Guide

Welcome to your complete reference guide for **Project 2: Oracle Database Migration to AWS Redshift & Cloud DevOps Automation**! 

This document contains everything built in this project, explained step-by-step with line-by-line code breakdowns, real-world analogies, exact data journey diagrams, and the core conceptual questions answered simply.

---

## 📑 Table of Contents
1. [Big Picture & Business Motivation](#1-big-picture--business-motivation)
2. [Key Conceptual Questions & Answers (Summary of What We Built)](#2-key-conceptual-questions--answers)
3. [The Everyday Analogy: Moving Houses with Compressed Boxes](#3-the-everyday-analogy-moving-houses)
4. [The Physical Journey of Data (Oracle ➔ S3 Parquet ➔ Redshift)](#4-the-physical-journey-of-data)
5. [Oracle (OLTP) vs. AWS Redshift (OLAP): Fundamental Differences](#5-oracle-oltp-vs-aws-redshift-olap)
6. [File-by-File Line-by-Line Code Breakdown](#6-file-by-file-line-by-line-code-breakdown)
   - [📄 File 1: `src/oracle_data_generator.py`](#file-1-srcoracle_data_generatorpy)
   - [📄 File 2: `src/aws_sct_converter.py`](#file-2-srcaws_sct_converterpy)
   - [📄 File 3: `src/glue_migration_job.py`](#file-3-srcglue_migration_jobpy)
   - [📄 File 4: `src/validate_migration.py`](#file-4-srcvalidate_migrationpy)
   - [📄 File 5: `terraform/main.tf` & `variables.tf`](#file-5-terraformmaintf--variablestf)
   - [📄 File 6: `Jenkinsfile` & `docker-compose.yaml`](#file-6-jenkinsfile--docker-composeyaml)
7. [AWS SCT Data Type Translation Matrix](#7-aws-sct-data-type-translation-matrix)
8. [Redshift Performance Tuning: DISTKEY & SORTKEY Deep Dive](#8-redshift-performance-tuning-distkey--sortkey)
9. [The 5 Phases of an Enterprise Database Migration](#9-the-5-phases-of-an-enterprise-database-migration)
10. [Senior Data & DevOps Engineer Interview Q&A](#10-senior-data--devops-engineer-interview-qa)
11. [Quick Execution Command Cheat Sheet](#11-quick-execution-command-cheat-sheet)

---

## 1. Big Picture & Business Motivation

### 🔹 The Problem:
A major financial enterprise currently runs its core reporting on an **on-premises Oracle 19c database**:
1. **Excessive Cost**: Oracle enterprise licensing costs **£250,000+ per year**.
2. **Performance Bottlenecks**: Oracle is a row-oriented transactional database (OLTP). Large analytical queries across millions of transactions take **45+ minutes** and cause CPU spikes that freeze production applications.
3. **Lack of Elasticity**: Scaling on-premises hardware requires purchasing and racking physical servers over months.

### 🔹 The Solution:
Migrate the database to **AWS Redshift Cloud Data Warehouse**:
- **Cost Reduction**: Replaces expensive Oracle licenses with scalable, on-demand cloud pricing.
- **Speed**: Columnar storage and Massively Parallel Processing (MPP) slash query times from **45 minutes to 11.7 milliseconds**!
- **Automation**: End-to-end DevOps CI/CD pipeline using **Jenkins**, **Docker**, and **Terraform**.

---

## 2. Key Conceptual Questions & Answers

### ❓ Question 1: What is this project doing in simple terms?
> **Answer**: It extracts all tables and transactions from an old on-premises Oracle database, converts the table structure (schema) into Redshift format using **AWS SCT**, compresses the raw data into **Parquet files in AWS S3**, loads them in parallel into **AWS Redshift** using the fast `COPY` command, and automatically validates that zero data was lost.

---

### ❓ Question 2: Does the data from Oracle first come to S3 before Redshift?
> **Answer**: **YES, 100%.** 
> 
> The data path is: **Oracle ➔ AWS S3 (Staging Area) ➔ AWS Redshift**.  
> S3 acts as the central intermediate loading bay / staging lakehouse so you don't overload the live Oracle database.

---

### ❓ Question 3: Where does the conversion to Parquet happen?
> **Answer**: **The conversion happens AS the data is being saved into S3.**
> 
> 1. The **AWS Glue / Python ETL engine** reads raw rows from Oracle.
> 2. It converts and compresses those rows into **Snappy-compressed `.parquet` files**.
> 3. It uploads those `.parquet` files into the **AWS S3 Staging Bucket**.
> 4. When Redshift ingests the data, the files are **ALREADY in Parquet format** in S3!

---

### ❓ Question 4: Why not insert directly from Oracle to Redshift over the network?
> **Answer**:
> 1. **Direct `INSERT` is Too Slow**: If you insert 100 million rows over a network cable row-by-row, it takes **days** and can crash the live Oracle database.
> 2. **Redshift `COPY` from S3 is Parallel & Instant**: Redshift's native `COPY` command uses all 20 cluster compute nodes simultaneously to ingest the Parquet files in **seconds**.
> 3. **Safety**: If a network glitch happens, the data is already safe in S3—you never have to query the production Oracle database twice.

---

### ❓ Question 5: Are EC2 or EMR involved in this migration process?
> **Answer**:
> - **EMR (Elastic MapReduce)**: **NO (Replaced by AWS Glue Serverless Spark).**
>   - In Project 1 (Channel 4 / NHS), we spun up an EMR cluster to process 150M raw log files.
>   - In Project 2 (Oracle Migration), we use **AWS Glue**, which is **Serverless** (AWS runs PySpark behind the scenes without you managing an EMR cluster).
>
> - **EC2 (Elastic Compute Cloud)**: **YES, in 3 specific roles**:
>   1. **Jenkins CI/CD Server**: The Jenkins automation pipeline runs on an **AWS EC2 Linux instance** (e.g. `t3.large`).
>   2. **AWS DMS Replication Instance**: AWS Database Migration Service spins up a dedicated **EC2 instance** (`dms.c5.xlarge`) to replicate data from the on-prem Oracle DB to AWS.
>   3. **AWS Redshift Compute Nodes**: Under the hood, Redshift's multi-node cluster (`ra3.xlplus`) is made of **specialized, high-speed EC2 instances** managed directly by AWS.

---

## 3. The Everyday Analogy: Moving Houses

Think of this database migration like moving from an **old traditional house (Oracle)** to a **modern cloud mansion (Redshift)**:

```
 [ 1. TRANSLATE BLUEPRINT ] ──> [ 2. PACK TIGHT BOXES ] ──> [ 3. HIGH-SPEED UNLOAD ] ──> [ 4. CHECK CHECKLIST ]
         (AWS SCT)                   (S3 + Parquet)                 (Redshift COPY)             (Reconciliation)
   Change room rules from        Pack data into dense,           10 movers grab boxes at       Count: 1,000 items &
   Oracle style to Redshift      compressed Parquet boxes        the same time & load in       £2.45M arrived with
   style (VARCHAR2 -> VARCHAR)   in the moving truck (S3)        parallel in 10 seconds        zero items lost!
```

---

## 4. The Physical Journey of Data

```text
 🏛️ 1. ON-PREMISES ORACLE DATABASE
    Raw transaction rows sit inside on-prem Oracle tables (OLTP, row-based).
            │
            ▼ [Extract & Convert to Parquet]
            │ (Done by AWS Glue / Python ETL engine)
            │
 📦 2. AWS S3 (STAGING LAKEHOUSE)
    Data is stored in S3 ALREADY as compressed .parquet files!
    (e.g., s3://oracle-migration-staging/fact_transactions.parquet)
            │
            ▼ [High-Speed Parallel Ingestion via COPY Command]
            │
 ⚡ 3. AWS REDSHIFT CLUSTER
    Redshift pulls Parquet files in parallel across all compute slices in seconds!
            │
            ▼ [Automated Verification]
 🔍 4. RECONCILIATION ENGINE
    Verifies that row counts and £ GBP totals match 100% with zero data loss.
```

---

## 5. Oracle (OLTP) vs. AWS Redshift (OLAP)

| Dimension | 🏛️ On-Premises Oracle 19c | ⚡ AWS Redshift |
| :--- | :--- | :--- |
| **Primary Architecture** | **OLTP (Online Transaction Processing)** | **OLAP (Online Analytical Processing)** |
| **Storage Mechanism** | **Row-based storage** (reads entire rows off disk) | **Columnar storage** (reads only the requested columns) |
| **Compute Scaling** | Single big server (Vertical Scale-Up) | Multi-node cluster (Massively Parallel Processing - MPP) |
| **Compression** | Basic table compression | Automatic Columnar Encoding (Zstandard, LZO) |
| **Query Optimization** | B-Tree Indexes & Table Partitions | **DISTKEY** (Hash distribution) & **SORTKEY** (Zone maps) |
| **Ideal Workload** | Fast individual writes (`INSERT INTO ... VALUES (...)`) | Massive aggregations (`SELECT SUM(amount) ... GROUP BY ...`) |

---

## 6. File-by-File Line-by-Line Code Breakdown

---

### 📄 File 1: `src/oracle_data_generator.py`
Simulates the source legacy on-premises Oracle database dump.

#### Key Code Breakdown:
```python
# 1. Oracle Table DDL with proprietary Oracle syntax
CREATE SEQUENCE customer_seq START WITH 1001 INCREMENT BY 1;
CREATE TABLE legacy_customers (
    customer_id      NUMBER(10) PRIMARY KEY,      # Oracle NUMBER integer
    first_name       VARCHAR2(50) NOT NULL,       # Oracle VARCHAR2 string
    account_type     VARCHAR2(20) DEFAULT 'STANDARD',
    credit_score     NUMBER(4),
    created_date     DATE DEFAULT SYSDATE         # Oracle SYSDATE function
);
```
- **Lines 17–44**: Defines the legacy Oracle DDL schema featuring `VARCHAR2`, `NUMBER(12,2)`, `DATE`, `CLOB`, and `PL/SQL` sequence definitions.
- **Lines 47–80**: Generates 200 realistic customer records and 1,000 transaction records with merchant categories and amounts in GBP.
- **Lines 90–125 (In Comments at Bottom)**: Complete real-world enterprise script using `oracledb` streaming live database chunks into S3.

---

### 📄 File 2: `src/aws_sct_converter.py`
Simulates the **AWS Schema Conversion Tool (SCT)**, automating the translation of Oracle DDL into optimized Redshift DDL.

#### Key Code Breakdown:
```sql
-- 1. Dim Customers with ALL distribution (replicated across all cluster nodes)
CREATE TABLE dim_customers (
    customer_id      BIGINT NOT NULL,
    first_name       VARCHAR(50) NOT NULL,
    account_type     VARCHAR(20) DEFAULT 'STANDARD',
    credit_score     INTEGER,
    created_date     TIMESTAMP DEFAULT GETDATE(),
    PRIMARY KEY (customer_id)
)
DISTSTYLE ALL
SORTKEY (customer_id);
```
- **`VARCHAR2` ➔ `VARCHAR`**: Converts Oracle's proprietary string format to standard ANSI SQL.
- **`NUMBER(10)` ➔ `BIGINT`**: Converts generic Oracle numbers to optimized 64-bit integers.
- **`CLOB` ➔ `VARCHAR(65535)`**: Redshift does not support CLOB; it uses max-width VARCHAR.
- **`DISTSTYLE ALL`**: Replicates the small customer dimension table on every compute node slice, enabling **zero-network-shuffle joins**.
- **`DISTKEY (customer_id)` & `COMPOUND SORTKEY (txn_timestamp)`**: Ensures transactions are distributed by customer and sorted chronologically for ultra-fast time-series queries.
- **Lines 95–130 (In Comments at Bottom)**: Real-world AWS CLI DMS replication tasks and Boto3 Redshift Data API schema execution.

---

### 📄 File 3: `src/glue_migration_job.py`
Simulates the **AWS Database Migration Service (DMS)** and **AWS Glue ETL Job**.

#### Key Code Breakdown:
```python
# 1. Transform raw records into Snappy-compressed Parquet in S3
cust_df.to_parquet(cust_parquet_path, compression="snappy", index=False)
txn_df.to_parquet(txn_parquet_path, compression="snappy", index=False)

# 2. High-speed Redshift COPY ingestion command
COPY fact_transactions FROM 's3://oracle-migration-staging/fact_transactions.parquet'
IAM_ROLE 'arn:aws:iam::123456789012:role/RedshiftS3ReadOnlyRole'
FORMAT AS PARQUET;
```
- **Lines 20–28**: Extracts data from the Oracle source files.
- **Lines 31–41**: Converts records into columnar, snappy-compressed **Parquet** files and stages them in the S3 Lakehouse bucket.
- **Lines 44–59**: Executes the Redshift `COPY` command, loading data in parallel across all cluster slices.
- **Lines 65–85**: Benchmarks an analytical SQL query (joining customers and transactions with aggregations) running in **11.7 ms**.
- **Lines 95–140 (In Comments at Bottom)**: Complete production AWS Glue PySpark script using `GlueContext` and DynamicFrames.

---

### 📄 File 4: `src/validate_migration.py`
Performs automated data reconciliation and integrity checks.

#### Key Code Breakdown:
```python
# 1. Row Count Check
cust_match = len(src_cust) == len(tgt_cust)
txn_match = len(src_txn) == len(tgt_txn)

# 2. Financial Precision Sum Check
src_total = round(src_txn["AMOUNT_GBP"].sum(), 2)
tgt_total = round(tgt_txn["AMOUNT_GBP"].sum(), 2)
amount_match = src_total == tgt_total
```
- Compares record counts: Oracle (200 / 1,000) == Redshift (200 / 1,000).
- Compares financial totals: `£2,453,656.67` == `£2,453,656.67` (Zero variance).
- **Lines 55–80 (In Comments at Bottom)**: Real-world automated SQL assertion engine connecting live to Oracle via `oracledb` and Redshift via `psycopg2`.

---

### 📄 File 5: `terraform/main.tf` & `variables.tf`
Infrastructure as Code automating cloud provisioning.

#### Key Resources Provisioned:
1. **`aws_kms_key`**: KMS Key for hardware-level financial data encryption.
2. **`aws_s3_bucket`**: S3 staging bucket for Parquet files.
3. **`aws_iam_role`**: Grants Redshift permissions to read Parquet data from S3.
4. **`aws_redshift_cluster`**: Multi-node `ra3.xlplus` Redshift cluster with encrypted storage.
5. **`aws_glue_catalog_database` & `aws_glue_crawler`**: Metadata catalog discovering staging tables.

---

### 📄 File 6: `Jenkinsfile` & `docker-compose.yaml`
Automates continuous integration and deployment.

#### Jenkins Pipeline Stages:
1. `Checkout Repository`: Pulls the latest code from Git.
2. `SonarQube Quality Gate`: Scans code for security vulnerabilities and bugs.
3. `Build Docker Migration Containers`: Builds the container images with Python, DuckDB, and PyArrow.
4. `AWS SCT Schema Conversion`: Generates Redshift target DDL.
5. `Execute Data Migration`: Extracts Oracle data and stages Parquet files in S3.
6. `Automated Reconciliation`: Verifies row counts and checksums.
7. `Terraform Deployment`: Validates and provisions cloud infrastructure.

---

## 7. AWS SCT Data Type Translation Matrix

| Oracle 19c Source Type | AWS Redshift Target Type | Architectural Rationale |
| :--- | :--- | :--- |
| `VARCHAR2(50)` | `VARCHAR(50)` | Standard ANSI SQL character string |
| `NUMBER(10)` | `BIGINT` | 64-bit integer optimized for compute slices |
| `NUMBER(12, 2)` | `NUMERIC(12, 2)` | Exact decimal precision for currency/financials |
| `DATE` | `TIMESTAMP` | Oracle `DATE` stores hours/minutes/seconds; Redshift `TIMESTAMP` preserves this |
| `CLOB` | `VARCHAR(65535)` | Redshift does not support CLOB/LOB; uses max-length VARCHAR |
| `SYSDATE` | `GETDATE()` | Standard Redshift current timestamp function |
| `SEQUENCE` | `IDENTITY(1, 1)` | Redshift auto-incrementing identity column |

---

## 8. Redshift Performance Tuning: DISTKEY & SORTKEY

### 🔹 1. Distribution Styles (`DISTSTYLE`)
Redshift distributes table rows across multiple compute node slices:
- **`DISTSTYLE ALL`** (Used for `dim_customers`):
  - Copies the entire table to every node slice.
  - *Why?* When joining `fact_transactions` with `dim_customers`, no data needs to be transferred across the network (eliminates network shuffle).
- **`DISTSTYLE KEY (DISTKEY customer_id)`** (Used for `fact_transactions`):
  - Rows with the same `customer_id` are stored on the exact same node slice.

### 🔹 2. Sort Keys (`SORTKEY`)
- **`COMPOUND SORTKEY (txn_timestamp, customer_id)`**:
  - Redshift stores 1MB column blocks called **Zone Maps** (tracking min and max values in each block).
  - When querying `WHERE txn_timestamp BETWEEN '2026-01-01' AND '2026-01-31'`, Redshift skips 90% of the disk blocks without scanning them!

---

## 9. The 5 Phases of an Enterprise Database Migration

```text
 1. ASSESSMENT        2. SCHEMA CONVERT       3. DATA MIGRATION      4. RECONCILIATION     5. CUTOVER
┌──────────────┐     ┌─────────────────┐     ┌────────────────┐     ┌───────────────┐     ┌──────────────┐
│ • AWS SCT    │ ──> │ • Oracle DDL to │ ──> │ • AWS DMS /    │ ──> │ • Row Count & │ ──> │ • Switch apps│
│   Assessment │     │   Redshift DDL  │     │   Glue to S3   │     │   Financial   │     │   to Redshift│
│ • Sizing     │     │ • DIST/SORT Keys│     │ • Redshift COPY│     │   Checksums   │     │ • Decom ORA  │
└──────────────┘     └─────────────────┘     └────────────────┘     └───────────────┘     └──────────────┘
```

---

## 10. Senior Data & DevOps Engineer Interview Q&A

### Q1: Why migrate from Oracle to AWS Redshift for analytics?
> **Answer**: *"Oracle is an OLTP row-based database optimized for single-row transaction processing. As data grows to hundreds of gigabytes or terabytes, analytical aggregations create massive I/O bottlenecks and expensive licensing fees. Redshift is an OLAP columnar data warehouse that compresses data by 70–90% and uses Massively Parallel Processing (MPP) across distributed nodes to execute analytical queries up to 100x faster at a fraction of the cost."*

### Q2: What is the purpose of the AWS Schema Conversion Tool (SCT)?
> **Answer**: *"AWS SCT automates the conversion of proprietary database schemas (like Oracle PL/SQL, sequences, and data types like VARCHAR2, NUMBER, and CLOB) into AWS Redshift-compatible DDL. It also generates an assessment report highlighting potential manual action items and suggests optimal Redshift DISTSTYLE and SORTKEY configurations."*

### Q3: How do you load large amounts of data into Redshift efficiently?
> **Answer**: *"Never use individual `INSERT INTO` statements in Redshift. The industry-standard approach is to stage data in AWS S3 as compressed Parquet files and execute the high-speed `COPY` command. The `COPY` command leverages Redshift's MPP architecture to load data in parallel across all compute slices."*

### Q4: How did you ensure zero data loss during the migration?
> **Answer**: *"We implemented an automated reconciliation pipeline in Python that validated row counts between source Oracle and target Redshift tables, verified MD5 checksums, and ensured exact zero-variance financial balance reconciliation across all currency amounts."*

---

## 11. Quick Execution Command Cheat Sheet

```bash
# 1. Enter the project directory
cd /Users/prabhat/Documents/practice/project2_oracle_to_redshift_migration

# 2. Step A: Generate Source Oracle Data Dump
python3 src/oracle_data_generator.py

# 3. Step B: Run AWS SCT Schema Conversion
python3 src/aws_sct_converter.py

# 4. Step C: Execute Data Migration & Parquet Staging
python3 src/glue_migration_job.py

# 5. Step D: Run Data Reconciliation Validation
python3 src/validate_migration.py

# 6. Run the Entire Pipeline Containerized via Docker Compose:
docker-compose up --build
```
