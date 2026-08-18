-- ====================================================================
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
