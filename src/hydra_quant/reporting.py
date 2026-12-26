"""Standalone Interactive SVG HTML Tearsheet & JSON Report Exporter."""

from __future__ import annotations

import html
import json
from pathlib import Path

from hydra_quant.backtest import BacktestResult


def _build_svg_curve(values: list[float], width: int = 920, height: int = 240) -> str:
    if len(values) < 2:
        return ""
    lo = min(values)
    hi = max(values)
    span = max(hi - lo, 1e-6)
    pad = 16
    pts = []
    for i, v in enumerate(values):
        x = pad + (i / (len(values) - 1)) * (width - 2 * pad)
        y = height - pad - ((v - lo) / span) * (height - 2 * pad)
        pts.append(f"{x:.1f},{y:.1f}")
    poly = " ".join(pts)
    area = f"{pad},{height - pad} {poly} {width - pad},{height - pad}"
    return f"""<svg viewBox="0 0 {width} {height}" width="100%" height="{height}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="eqFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#38BDF8" stop-opacity="0.0"/>
    </linearGradient>
  </defs>
  <rect width="{width}" height="{height}" rx="12" fill="#0B1120"/>
  <polygon points="{area}" fill="url(#eqFill)"/>
  <polyline points="{poly}" fill="none" stroke="#38BDF8" stroke-width="2.5"/>
</svg>"""


def render_html_tearsheet(result: BacktestResult) -> str:
    svg = _build_svg_curve(result.equity_curve)
    rows = "".join(
        f"<tr><td>{t.timestamp}</td><td>{html.escape(t.side)}</td><td>${t.price:,.2f}</td>"
        f"<td>{t.quantity:.5f}</td><td>${t.fee_usd:.2f}</td><td>${t.pnl_usd:+.2f}</td></tr>"
        for t in result.trades[-40:]
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width,initial-scale=1.0" />
<title>Hydra Quant Tearsheet — {html.escape(result.symbol)} ({html.escape(result.strategy)})</title>
<style>
  body {{ background:#07090f; color:#f8fafc; font-family:Inter,Segoe UI,system-ui,sans-serif; margin:0; padding:32px; }}
  .wrap {{ max-width:980px; margin:0 auto; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:12px; margin:20px 0; }}
  .kpi {{ background:#0f172a; border:1px solid rgba(148,163,184,0.2); border-radius:12px; padding:14px; }}
  .kpi span {{ display:block; font-size:12px; color:#94a3b8; }}
  .kpi strong {{ font-size:22px; color:#38bdf8; }}
  table {{ width:100%; border-collapse:collapse; margin-top:20px; font-size:13px; }}
  th, td {{ border-bottom:1px solid rgba(148,163,184,0.15); padding:8px 10px; text-align:left; }}
  th {{ color:#94a3b8; font-weight:600; }}
</style>
</head>
<body>
  <div class="wrap">
    <h1>Hydra Quant Engine — Backtest Tearsheet</h1>
    <p style="color:#94a3b8">{html.escape(result.symbol)} · Strategy: <strong>{html.escape(result.strategy)}</strong></p>
    <div class="grid">
      <div class="kpi"><span>Final Equity</span><strong>${result.final_equity:,.2f}</strong></div>
      <div class="kpi"><span>Total Return</span><strong>{result.total_return_pct:+.2f}%</strong></div>
      <div class="kpi"><span>Sharpe Ratio</span><strong>{result.sharpe_ratio}</strong></div>
      <div class="kpi"><span>Sortino Ratio</span><strong>{result.sortino_ratio}</strong></div>
      <div class="kpi"><span>Max Drawdown</span><strong>{result.max_drawdown_pct:.2f}%</strong></div>
      <div class="kpi"><span>Win Rate</span><strong>{result.win_rate_pct:.1f}%</strong></div>
      <div class="kpi"><span>Profit Factor</span><strong>{result.profit_factor}</strong></div>
      <div class="kpi"><span>Total Trades</span><strong>{result.total_trades}</strong></div>
    </div>
    {svg}
    <h2>Recent Trade Ledger (Last 40)</h2>
    <table>
      <thead><tr><th>Timestamp</th><th>Side</th><th>Fill Price</th><th>Qty</th><th>Fee</th><th>Realized PnL</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
  </div>
</body>
</html>"""


def export_tearsheet(result: BacktestResult, out_dir: str | Path) -> tuple[Path, Path]:
    dest = Path(out_dir)
    dest.mkdir(parents=True, exist_ok=True)
    slug = f"{result.symbol.replace('/', '_').lower()}_{result.strategy}"
    html_path = dest / f"{slug}_tearsheet.html"
    json_path = dest / f"{slug}_metrics.json"
    html_path.write_text(render_html_tearsheet(result), encoding="utf-8")
    json_path.write_text(json.dumps(result.to_dict(), indent=2), encoding="utf-8")
    return html_path, json_path
