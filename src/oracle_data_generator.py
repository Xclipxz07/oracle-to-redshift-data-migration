"""
Project 2: Oracle DB Migration & Cloud Integration
File: src/oracle_data_generator.py
--------------------------------------------------
PART 1: Executable Local Simulation (Generates Oracle DDL & 1,000 Financial Records)
PART 2: Full Real-World Enterprise Production Oracle Extraction Script - IN COMMENTS AT BOTTOM
"""

import os
import random
from datetime import datetime, timedelta
import pandas as pd

def create_oracle_source_database():
    output_dir = os.path.join(os.path.dirname(__file__), "..", "data", "oracle_source")
    os.makedirs(output_dir, exist_ok=True)
    
    # =========================================================================
    # 1. GENERATE ORACLE PROPRIETARY DDL (SCHEMA)
    # =========================================================================
    oracle_ddl_content = """-- ====================================================================
-- ON-PREMISES ORACLE 19c DATABASE DDL (LEGACY FINANCIAL SCHEMA)
-- ====================================================================

CREATE SEQUENCE customer_seq START WITH 1001 INCREMENT BY 1;
CREATE SEQUENCE txn_seq START WITH 50001 INCREMENT BY 1;

CREATE TABLE legacy_customers (
    customer_id      NUMBER(10) PRIMARY KEY,
    first_name       VARCHAR2(50) NOT NULL,
    last_name        VARCHAR2(50) NOT NULL,
    account_type     VARCHAR2(20) DEFAULT 'STANDARD',
    credit_score     NUMBER(4),
    created_date     DATE DEFAULT SYSDATE
);

CREATE TABLE legacy_transactions (
    txn_id           NUMBER(12) PRIMARY KEY,
    customer_id      NUMBER(10) REFERENCES legacy_customers(customer_id),
    txn_timestamp    DATE NOT NULL,
    amount_gbp       NUMBER(12, 2) NOT NULL,
    currency         VARCHAR2(3) DEFAULT 'GBP',
    merchant_name    VARCHAR2(100),
    txn_category     VARCHAR2(30),
    notes_clob       CLOB
);
"""
    ddl_file_path = os.path.join(output_dir, "oracle_legacy_schema.sql")
    with open(ddl_file_path, "w") as f:
        f.write(oracle_ddl_content)
    print(f"📄 Created Oracle Source DDL:\n   {ddl_file_path}")

    # =========================================================================
    # 2. GENERATE ORACLE RECORDS (DATA DUMP)
    # =========================================================================
    random.seed(42)
    merchants = ["Amazon UK", "Tesco", "Sainsbury's", "Apple Store", "Uber", "British Airways", "Netflix", "Shell"]
    categories = ["Groceries", "Entertainment", "Travel", "Electronics", "Utilities", "Dining"]
    account_types = ["STANDARD", "PREMIUM", "BUSINESS", "VIP"]
    
    customers = []
    for c_id in range(1001, 1201): # 200 Customers
        customers.append({
            "CUSTOMER_ID": c_id,
            "FIRST_NAME": f"User_{c_id}",
            "LAST_NAME": f"LastName_{c_id}",
            "ACCOUNT_TYPE": random.choice(account_types),
            "CREDIT_SCORE": random.randint(550, 850),
            "CREATED_DATE": (datetime(2023, 1, 1) + timedelta(days=random.randint(0, 1000))).strftime("%Y-%m-%d")
        })
        
    cust_df = pd.DataFrame(customers)
    cust_csv_path = os.path.join(output_dir, "legacy_customers.csv")
    cust_df.to_csv(cust_csv_path, index=False)

    transactions = []
    for t_id in range(50001, 51001): # 1,000 Transactions
        c_id = random.randint(1001, 1200)
        t_time = datetime(2026, 1, 1) + timedelta(days=random.randint(0, 220), hours=random.randint(0, 23), minutes=random.randint(0, 59))
        amount = round(random.uniform(2.50, 4850.00), 2)
        transactions.append({
            "TXN_ID": t_id,
            "CUSTOMER_ID": c_id,
            "TXN_TIMESTAMP": t_time.strftime("%Y-%m-%d %H:%M:%S"),
            "AMOUNT_GBP": amount,
            "CURRENCY": "GBP",
            "MERCHANT_NAME": random.choice(merchants),
            "TXN_CATEGORY": random.choice(categories),
            "NOTES_CLOB": f"Transaction authorized for customer {c_id} at {t_time.strftime('%H:%M')}"
        })
        
    txn_df = pd.DataFrame(transactions)
    txn_csv_path = os.path.join(output_dir, "legacy_transactions.csv")
    txn_df.to_csv(txn_csv_path, index=False)
    
    print(f"📦 Generated {len(cust_df)} Oracle Customer rows -> {cust_csv_path}")
    print(f"📦 Generated {len(txn_df)} Oracle Transaction rows -> {txn_csv_path}")

if __name__ == "__main__":
    create_oracle_source_database()


# =====================================================================================
# ☁️ PART 2: FULL REAL-WORLD ENTERPRISE ORACLE DATABASE EXTRACTION CODE
# =====================================================================================
#
# In a real enterprise (e.g. Barclays, HSBC, Sky, Channel 4), Data Engineers extract
# live tables from on-prem Oracle 19c using `oracledb` (or `cx_Oracle`) & AWS DMS:
#
# -------------------------------------------------------------------------------------
# import oracledb
# import boto3
# import pandas as pd
#
# ORACLE_HOST = "oracle-prod-db.internal.company.com"
# ORACLE_PORT = 1521
# ORACLE_SERVICE = "ORCLPDB1"
# ORACLE_USER = os.getenv("ORACLE_DB_USER")
# ORACLE_PASS = os.getenv("ORACLE_DB_PASSWORD")
#
# def extract_from_live_oracle():
#     # 1. Connect securely to Oracle Enterprise 19c
#     dsn = oracledb.makedsn(ORACLE_HOST, ORACLE_PORT, service_name=ORACLE_SERVICE)
#     connection = oracledb.connect(user=ORACLE_USER, password=ORACLE_PASS, dsn=dsn)
#     print("Connected to Live On-Premises Oracle 19c Database.")
#
#     # 2. Extract Customer and Transaction partitions using parallel chunks
#     query = "SELECT * FROM legacy_transactions WHERE txn_timestamp >= SYSDATE - 365"
#     cursor = connection.cursor()
#     cursor.execute(query)
#     
#     # 3. Stream in chunks of 50,000 rows to prevent RAM memory overflow
#     while True:
#         rows = cursor.fetchmany(50000)
#         if not rows:
#             break
#         df_chunk = pd.DataFrame(rows, columns=[desc[0] for desc in cursor.description])
#         # Direct upload stream to S3 staging bucket
#         df_chunk.to_parquet("s3://oracle-migration-staging/live_chunks/txn_chunk.parquet")
#
#     cursor.close()
#     connection.close()
# =====================================================================================
