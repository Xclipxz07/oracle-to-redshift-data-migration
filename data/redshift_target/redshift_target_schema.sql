-- ====================================================================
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
