# Crypto DCA Live Ledger (70-Week Horizon to 2028 Halving)

Production-grade personal finance & Data Operations pipeline tracking a **70-week Bitcoin Dollar-Cost Averaging (DCA)** accumulation plan (`~$100 USD/week`) from fiat on-ramp (`ARS`) to spot execution (`USDT → BTC`) and cold-storage batching through the **2028 Bitcoin Halving**.

---

## Architecture & Data Pipeline

    [Google Sheets: purchases_log] ──(External Table)──▶ [Google BigQuery: crypto_dca] ──▶ [v_dca_live_metrics] ──▶ [Tableau Public]

1. **Ingestion Layer (`Google Sheets`):** Lightweight operational ledger logging weekly fiat funding (`ars_invertidos`), implicit FX rate (`tc_usdt`), spot execution price (`precio_btc`), exchange fees (`fee_usd`), and custody status (`EXCHANGE_SPOT` vs. `COLD_WALLET`).
2. **Warehouse & Schema Enforcement (`Google BigQuery`):** Explicit JSON schema (`schemas/sql/purchases_log_schema.json`) mapping the external Google Sheet to prevent type-inference drift across decimal inputs.
3. **Analytical Modeling (`schemas/sql/01_dca_live_metrics.sql`):** Window-function SQL view computing real-time cumulative capital deployed, stacked BTC, weighted average cost basis (`costo_promedio_usd`), unwithdrawn exchange exposure (`btc_pendiente_retiro`), and 70-week completion percentage (`avance_plan_pct`).

---

## Operational Rules

* **Cadence:** Fixed weekly deployment (`~$100 USD` equivalent) regardless of short-term volatility.
* **Execution:** Spot market limit/market orders to minimize spread and maker/taker fees.
* **Custody Hygiene:** Batch withdrawals from `EXCHANGE_SPOT` to `COLD_WALLET` to optimize network UTXO fees while tracking live counterparty exposure in SQL.

---

## Repository Structure

    ├── schemas/
    │   └── sql/
    │       ├── 01_dca_live_metrics.sql
    │       └── purchases_log_schema.json
    └── README.md

---

**Author:** David Alejandro Bustamante — Data Analytics & AI Operations Portfolio
