"""
Project 2: Oracle DB Migration & Cloud Integration
File: src/validate_migration.py
--------------------------------------------------
PART 1: Executable Local Simulation (Reconciles Row Counts & Financial Sums)
PART 2: Full Real-World Enterprise Production Reconciliation Script - IN COMMENTS AT BOTTOM
"""

import os
import pandas as pd

def run_reconciliation_validation():
    base_dir = os.path.dirname(__file__)
    oracle_dir = os.path.join(base_dir, "..", "data", "oracle_source")
    s3_staging_dir = os.path.join(base_dir, "..", "data", "s3_staging_lakehouse")
    
    print("=======================================================================")
    print("🔍 DATA RECONCILIATION & INTEGRITY VALIDATOR")
    print("=======================================================================")
    
    # Read Oracle Source
    src_cust = pd.read_csv(os.path.join(oracle_dir, "legacy_customers.csv"))
    src_txn = pd.read_csv(os.path.join(oracle_dir, "legacy_transactions.csv"))
    
    # Read Redshift Target
    tgt_cust = pd.read_parquet(os.path.join(s3_staging_dir, "dim_customers.parquet"))
    tgt_txn = pd.read_parquet(os.path.join(s3_staging_dir, "fact_transactions.parquet"))
    
    # 1. Row Count Check
    cust_match = len(src_cust) == len(tgt_cust)
    txn_match = len(src_txn) == len(tgt_txn)
    
    # 2. Financial Amount Check
    src_total_amount = round(src_txn["AMOUNT_GBP"].sum(), 2)
    tgt_total_amount = round(tgt_txn["AMOUNT_GBP"].sum(), 2)
    amount_match = src_total_amount == tgt_total_amount
    
    print("1. Table Row Count Reconciliation:")
    print(f"   • Customers:    Oracle ({len(src_cust)}) == Redshift ({len(tgt_cust)}) ➔ {'✅ PASS' if cust_match else '❌ FAIL'}")
    print(f"   • Transactions: Oracle ({len(src_txn)}) == Redshift ({len(tgt_txn)}) ➔ {'✅ PASS' if txn_match else '❌ FAIL'}")
    
    print("\n2. Financial Value Reconciliation (£ GBP):")
    print(f"   • Oracle Source Total:   £{src_total_amount:,.2f}")
    print(f"   • Redshift Target Total: £{tgt_total_amount:,.2f}")
    print(f"   • Variance:              £{abs(src_total_amount - tgt_total_amount):.2f} ➔ {'✅ PASS (Zero Variance)' if amount_match else '❌ FAIL'}")
    
    if cust_match and txn_match and amount_match:
        print("\n🏆 RECONCILIATION STATUS: 100% SUCCESS — READY FOR PRODUCTION SIGN-OFF!")
    else:
        print("\n❌ RECONCILIATION STATUS: FAILED")

if __name__ == "__main__":
    run_reconciliation_validation()


# =====================================================================================
# ☁️ PART 2: FULL REAL-WORLD ENTERPRISE RECONCILIATION CODE (ORACLE vs REDSHIFT)
# =====================================================================================
#
# In a live migration, Data Engineers run automated SQL reconciliation across both engines:
#
# -------------------------------------------------------------------------------------
# import oracledb
# import psycopg2
#
# def live_production_reconciliation():
#     # 1. Connect to Oracle 19c Source
#     ora_conn = oracledb.connect(user="audit_user", password="pwd", dsn="oracle.internal:1521/ORCL")
#     ora_cur = ora_conn.cursor()
#     ora_cur.execute("SELECT COUNT(*), SUM(amount_gbp), ORA_HASH(SUM(amount_gbp)) FROM legacy_transactions")
#     ora_count, ora_sum, ora_hash = ora_cur.fetchone()
#
#     # 2. Connect to AWS Redshift Cluster Target
#     rs_conn = psycopg2.connect(dbname="enterprise_dw", user="adminuser", password="pwd", host="redshift-dw.aws.com", port=5439)
#     rs_cur = rs_conn.cursor()
#     rs_cur.execute("SELECT COUNT(*), SUM(amount_gbp) FROM fact_transactions")
#     rs_count, rs_sum = rs_cur.fetchone()
#
#     # 3. Automated Reconciliation Assertion Check
#     assert ora_count == rs_count, f"Row count mismatch! Oracle: {ora_count} vs Redshift: {rs_count}"
#     assert float(ora_sum) == float(rs_sum), f"Financial mismatch! Oracle: £{ora_sum} vs Redshift: £{rs_sum}"
#     print("🏆 Live Production Sign-Off: Zero Data Loss Verified between Oracle and Redshift!")
# =====================================================================================
