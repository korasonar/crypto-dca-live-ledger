import csv
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TARGET_WEEKS = 70
CSV_HEADERS = [
    "semana", "fecha", "ars_invertidos", "tc_usdt", "usd_invertidos",
    "precio_btc", "btc_comprado", "fee_usd", "estado_custodia",
]

def fetch_binance_spot() -> float | None:
    try:
        url = "https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT"
        with urllib.request.urlopen(url, timeout=8) as resp:
            return round(float(json.loads(resp.read().decode("utf-8"))["price"]), 2)
    except Exception:
        return None

def load_rows(csv_path: Path) -> list[dict[str, Any]]:
    if not csv_path.exists():
        return []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def rebuild_summary(rows: list[dict[str, Any]], summary_path: Path) -> dict[str, Any]:
    total_ars = round(sum(float(r["ars_invertidos"]) for r in rows), 2)
    total_usd = round(sum(float(r["usd_invertidos"]) for r in rows), 2)
    total_btc = round(sum(float(r["btc_comprado"]) for r in rows), 8)
    total_fees = round(sum(float(r["fee_usd"]) for r in rows), 4)
    pending_btc = round(
        sum(float(r["btc_comprado"]) for r in rows if r["estado_custodia"] == "EXCHANGE_SPOT"), 8
    )
    avg_cost = round(total_usd / total_btc, 2) if total_btc > 0 else 0.0
    max_week = max((int(r["semana"]) for r in rows), default=0)
    progress_pct = round((max_week / TARGET_WEEKS) * 100, 2)

    summary = {
        "updated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "target_horizon_weeks": TARGET_WEEKS,
        "completed_weeks": max_week,
        "avance_plan_pct": progress_pct,
        "capital_acumulado_ars": total_ars,
        "capital_acumulado_usd": total_usd,
        "btc_acumulado": total_btc,
        "costo_promedio_usd": avg_cost,
        "fees_acumulados_usd": total_fees,
        "btc_pendiente_retiro": pending_btc,
        "btc_en_autocustodia": round(total_btc - pending_btc, 8),
        "recent_entries": rows[-5:],
    }
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary
def main() -> None:
    base = Path(__file__).resolve().parent.parent
    csv_path = base / "data" / "purchases_log.csv"
    summary_path = base / "reports" / "dca_live_summary.json"
    rows = load_rows(csv_path)

    if "--recalculate" in sys.argv:
        summary = rebuild_summary(rows, summary_path)
        print(f"Summary rebuilt: {summary['completed_weeks']}/{TARGET_WEEKS} weeks | BTC: {summary['btc_acumulado']}")
        return

    next_week = max((int(r["semana"]) for r in rows), default=0) + 1
    today_str = datetime.now().strftime("%Y-%m-%d")
    spot_now = fetch_binance_spot()
    print(f"\n=== LOG POSE DCA LEDGER | Semana #{next_week} de {TARGET_WEEKS} ===")
    if spot_now:
        print(f"Referencia Binance Spot BTC/USDT ahora: ${spot_now:,.2f}")

    fecha = input(f"Fecha [{today_str}]: ").strip() or today_str
    ars_inv = float(input("ARS invertidos (ej. 35000): ").strip())
    usd_inv = float(input("USDT acreditados (ej. 25.00): ").strip())
    tc_usdt = round(ars_inv / usd_inv, 2)
    precio_btc = float(input("Precio ejecucion BTC/USDT en Binance: ").strip())
    btc_comp = round(float(input("BTC neto recibido (ej. 0.00052140): ").strip()), 8)
    fee_usd = float(input("Fee pagado en USDT [0.025]: ").strip() or "0.025")
    custodia_in = input("Custodia [1 = EXCHANGE_SPOT, 2 = SELF_CUSTODY] (default 1): ").strip()
    estado = "SELF_CUSTODY" if custodia_in == "2" else "EXCHANGE_SPOT"

    new_row = {
        "semana": next_week,
        "fecha": fecha,
        "ars_invertidos": round(ars_inv, 2),
        "tc_usdt": tc_usdt,
        "usd_invertidos": round(usd_inv, 2),
        "precio_btc": round(precio_btc, 2),
        "btc_comprado": btc_comp,
        "fee_usd": round(fee_usd, 4),
        "estado_custodia": estado,
    }
    rows.append(new_row)

    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        writer.writeheader()
        writer.writerows(rows)

    summary = rebuild_summary(rows, summary_path)
    slip_str = f" | Slippage vs Spot: {((precio_btc - spot_now) / spot_now) * 100:+.2f}%" if spot_now else ""
    print(f"\n[OK] Compra registrada | TC Implicito: ${tc_usdt} ARS/USDT{slip_str}")
    print(f"Acumulado: {summary['btc_acumulado']:.8f} BTC | Costo Promedio: ${summary['costo_promedio_usd']:,.2f} | Avance: {summary['avance_plan_pct']}%")

if __name__ == "__main__":
    main()