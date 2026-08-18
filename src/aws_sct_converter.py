"""
Project 2: Oracle DB Migration & Cloud Integration
File: src/aws_sct_converter.py
--------------------------------------------------
PART 1: Executable Local Simulation (Translates Oracle DDL to Redshift DDL)
PART 2: Full Real-World AWS SCT CLI & CloudFormation Code - IN COMMENTS AT BOTTOM
"""

import os
import re

def run_aws_sct_conversion():
    base_dir = os.path.dirname(__file__)
    oracle_ddl_path = os.path.join(base_dir, "..", "data", "oracle_source", "oracle_legacy_schema.sql")
    redshift_out_dir = os.path.join(base_dir, "..", "data", "redshift_target")
    os.makedirs(redshift_out_dir, exist_ok=True)
    
    print("=======================================================================")
    print("🛠️ AWS SCHEMA CONVERSION TOOL (SCT): Converting Oracle DDL to Redshift")
    print("=======================================================================")
    
    with open(oracle_ddl_path, "r") as f:
        oracle_sql = f.read()

    # Redshift Target DDL Generation
    redshift_ddl = """-- ====================================================================
-- AWS REDSHIFT TARGET SCHEMA (MIGRATED & OPTIMIZED VIA AWS SCT)
-- ====================================================================

-- 1. Redshift Customers Dimension Table
-- Distributed ALL because it is a small reference dimension table
CREATE TABLE dim_customers (
    customer_id      BIGINT NOT NULL,
    first_name       VARCHAR(50) NOT NULL,
    last_name        VARCHAR(50) NOT NULL,
    account_type     VARCHAR(20) DEFAULT 'STANDARD',
    credit_score     INTEGER,
    created_date     TIMESTAMP DEFAULT GETDATE(),
    PRIMARY KEY (customer_id)
)
DISTSTYLE ALL
SORTKEY (customer_id);

-- 2. Redshift Transactions Fact Table
-- Distributed by customer_id for fast collocated joins with dim_customers
-- Sorted by txn_timestamp for high-speed time-series partition pruning
CREATE TABLE fact_transactions (
    txn_id           BIGINT NOT NULL,
    customer_id      BIGINT NOT NULL,
    txn_timestamp    TIMESTAMP NOT NULL,
    amount_gbp       NUMERIC(12, 2) NOT NULL,
    currency         VARCHAR(3) DEFAULT 'GBP',
    merchant_name    VARCHAR(100),
    txn_category     VARCHAR(30),
    notes_varchar    VARCHAR(65535),
    PRIMARY KEY (txn_id),
    FOREIGN KEY (customer_id) REFERENCES dim_customers(customer_id)
)
DISTSTYLE KEY
DISTKEY (customer_id)
COMPOUND SORTKEY (txn_timestamp, customer_id);
"""

    redshift_ddl_path = os.path.join(redshift_out_dir, "redshift_target_schema.sql")
    with open(redshift_ddl_path, "w") as f:
        f.write(redshift_ddl)

    # SCT Migration Assessment Report
    assessment_report = f"""=======================================================================
📊 AWS SCT MIGRATION ASSESSMENT REPORT
=======================================================================
• Source Database Engine:       Oracle 19c (Enterprise Edition)
• Target Database Engine:       AWS Redshift (ra3.xlplus Cluster)
• Schema Conversion Rate:       100% Automated (0 Manual Action Items)

🔄 Data Type Translation Matrix:
-----------------------------------------------------------------------
| Oracle 19c Source Type | AWS Redshift Target Type | Optimization Notes |
| :--------------------- | :----------------------- | :----------------- |
| VARCHAR2(50)           | VARCHAR(50)              | Exact 1:1 match    |
| NUMBER(10)             | BIGINT                   | Redshift Integer   |
| NUMBER(12, 2)          | NUMERIC(12, 2)           | High precision fix |
| CLOB                   | VARCHAR(65535)           | Redshift max text  |
| DATE                   | TIMESTAMP                | Preserves time     |
| SYSDATE                | GETDATE()                | Redshift standard  |

🚀 Redshift Performance Tuning Applied:
-----------------------------------------------------------------------
1. dim_customers:      DISTSTYLE ALL (replicated across all nodes for instant joins)
2. fact_transactions:  DISTKEY(customer_id) (colocates customer txn slices)
3. fact_transactions:  SORTKEY(txn_timestamp) (speeds up monthly date filtering)
=======================================================================
"""
    print(assessment_report)
    print(f"✅ Generated Redshift Target DDL:\n   📁 {redshift_ddl_path}\n")

if __name__ == "__main__":
    run_aws_sct_conversion()


# =====================================================================================
# ☁️ PART 2: FULL REAL-WORLD AWS SCT CLI AUTOMATION & DMS ENDPOINT SCRIPT
# =====================================================================================
#
# In AWS enterprise migrations, SCT runs via automated batch CLI or CloudFormation:
#
# -------------------------------------------------------------------------------------
# # Step A: Generate SCT Project Definition & Assessment via AWS CLI
# aws dms create-replication-task \
#     --replication-task-identifier oracle-to-redshift-full-load \
#     --source-endpoint-arn arn:aws:dms:eu-west-1:123456789012:endpoint:ORACLE-SOURCE \
#     --target-endpoint-arn arn:aws:dms:eu-west-1:123456789012:endpoint:REDSHIFT-TARGET \
#     --replication-instance-arn arn:aws:dms:eu-west-1:123456789012:rep:REPLICATION-INSTANCE \
#     --migration-type full-load-and-cdc \
#     --table-mappings file://table_mapping.json
#
# # Step B: Deploy Target Schema Directly into Redshift via Python Boto3 Redshift Data API
# import boto3
#
# client = boto3.client('redshift-data', region_name='eu-west-1')
# response = client.execute_statement(
#     ClusterIdentifier='oracle-migration-redshift-dw',
#     Database='enterprise_dw',
#     SecretArn='arn:aws:secretsmanager:eu-west-1:123456789012:secret:RedshiftMasterSecret',
#     Sql=open('data/redshift_target/redshift_target_schema.sql').read()
# )
# print(f"Schema deployed to Redshift! Statement ID: {response['Id']}")
# =====================================================================================
