CREATE OR REPLACE VIEW `jovial-syntax-461509-k5.crypto_dca.v_dca_live_metrics` AS
WITH ledger_acumulado AS (
  SELECT
    semana,
    fecha,
    ars_invertidos,
    tc_usdt,
    usd_invertidos,
    precio_btc,
    btc_comprado,
    fee_usd,
    estado_custodia,
    SUM(usd_invertidos) OVER (ORDER BY semana) AS capital_acumulado_usd,
    SUM(btc_comprado) OVER (ORDER BY semana) AS btc_acumulado,
    SUM(fee_usd) OVER (ORDER BY semana) AS fees_acumulados_usd,
    SUM(CASE WHEN estado_custodia = 'EXCHANGE_SPOT' THEN btc_comprado ELSE 0 END)
      OVER (ORDER BY semana) AS btc_pendiente_retiro
  FROM `jovial-syntax-461509-k5.crypto_dca.purchases_log`
)
SELECT
  *,
  ROUND(SAFE_DIVIDE(capital_acumulado_usd, btc_acumulado), 2) AS costo_promedio_usd,
  ROUND(SAFE_DIVIDE(semana, 70) * 100, 2) AS avance_plan_pct
FROM ledger_acumulado;
