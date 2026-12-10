# Crypto DCA Live Ledger (70-Week Horizon to 2028 Halving)

Production-grade personal finance & Data Operations pipeline tracking a **70-week Bitcoin Dollar-Cost Averaging (DCA)** accumulation plan (`~$100 USD/week`) from fiat on-ramp (`ARS`) to spot execution (`USDT → BTC`) and cold-storage batching through the **2028 Bitcoin Halving**.

---

## Architecture & Data Pipeline

```text
[Google Sheets: purchases_log] ──(External Table)──▶ [Google BigQuery: crypto_dca] ──▶ [v_dca_live_metrics] ──▶ [Tableau Public]
