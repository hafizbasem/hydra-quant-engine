"""Zero-Dependency Local HTTP Live Quant & Strategy Comparison Dashboard."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from hydra_quant.ai_signals import analyze_market_regime
from hydra_quant.backtest import BacktestConfig, BacktestEngine, generate_synthetic_candles
from hydra_quant.strategies import STRATEGY_REGISTRY

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width,initial-scale=1.0" />
<title>Hydra Quant Engine — Live Strategy & Backtest Lab</title>
<style>
  body { background:#07090f; color:#f8fafc; font-family:Inter,Segoe UI,system-ui,sans-serif; margin:0; padding:28px; }
  .wrap { max-width:1080px; margin:0 auto; }
  .bar { display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin:18px 0; }
  select, button { background:#0f172a; color:#f8fafc; border:1px solid rgba(148,163,184,0.28); border-radius:10px; padding:9px 14px; font-weight:600; cursor:pointer; }
  button.primary { background:linear-gradient(135deg,#f97316,#06b6d4); color:#07090f; border:none; }
  .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:12px; margin:18px 0; }
  .card { background:#0f172a; border:1px solid rgba(148,163,184,0.18); border-radius:14px; padding:16px; }
  .card h3 { margin:0 0 6px; font-size:15px; color:#38bdf8; }
  .muted { color:#94a3b8; font-size:13px; }
  canvas { width:100%; height:260px; background:#0b1120; border-radius:14px; border:1px solid rgba(148,163,184,0.16); }
</style>
</head>
<body>
<div class="wrap">
  <h1>Hydra Quant Engine v2.0 — Strategy Lab</h1>
  <p class="muted">Compare Arithmetic, Geometric, Fibonacci, and Volatility-Adaptive Grid strategies across market regimes.</p>
  <div class="bar">
    <select id="regime">
      <option value="mean_reverting">Mean-Reverting Market</option>
      <option value="trending">Trending Market</option>
      <option value="volatile">High-Volatility Market</option>
    </select>
    <button class="primary" onclick="runCompare()">Run 4-Strategy Backtest</button>
  </div>
  <div id="signalBox" class="card" style="margin-bottom:14px;">Loading regime telemetry...</div>
  <canvas id="chart" width="1040" height="260"></canvas>
  <div id="cards" class="grid"></div>
</div>
<script>
const COLORS = { arithmetic:'#38bdf8', geometric:'#34d399', fibonacci:'#f97316', volatility_adaptive:'#c084fc' };
async function runCompare() {
  const regime = document.getElementById('regime').value;
  const res = await fetch('/api/compare?regime=' + encodeURIComponent(regime));
  const data = await res.json();
  const sig = data.signal;
  document.getElementById('signalBox').innerHTML =
    `<strong>Regime:</strong> ${sig.regime} · <strong>Recommended:</strong> ${sig.recommended_strategy} · RSI(14): ${sig.rsi_14} · ATR: ${sig.atr_pct}% · Vol: ${sig.annualized_vol_pct}%<br><span class="muted">${sig.rationale}</span>`;
  document.getElementById('cards').innerHTML = data.results.map(r => `
    <div class="card">
      <h3 style="color:${COLORS[r.strategy]||'#38bdf8'}">${r.strategy.toUpperCase()}</h3>
      <div>Return: <strong>${r.total_return_pct >= 0 ? '+' : ''}${r.total_return_pct}%</strong> ($${r.final_equity.toLocaleString()})</div>
      <div class="muted">Sharpe: ${r.sharpe_ratio} · Sortino: ${r.sortino_ratio} · MaxDD: ${r.max_drawdown_pct}%</div>
      <div class="muted">Trades: ${r.total_trades} · Win Rate: ${r.win_rate_pct}% · PF: ${r.profit_factor}</div>
    </div>`).join('');
  drawChart(data.results);
}
function drawChart(results) {
  const c = document.getElementById('chart'), ctx = c.getContext('2d');
  ctx.clearRect(0, 0, c.width, c.height);
  const all = results.flatMap(r => r.equity_curve);
  const lo = Math.min(...all), hi = Math.max(...all), span = Math.max(hi - lo, 1);
  results.forEach(r => {
    ctx.strokeStyle = COLORS[r.strategy] || '#38bdf8';
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    r.equity_curve.forEach((v, i) => {
      const x = 16 + (i / (r.equity_curve.length - 1)) * (c.width - 32);
      const y = c.height - 16 - ((v - lo) / span) * (c.height - 32);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();
  });
}
runCompare();
</script>
</body>
</html>"""


def create_handler():
    class QuantHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            return

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/api/compare":
                qs = parse_qs(parsed.query)
                regime = qs.get("regime", ["mean_reverting"])[0]
                candles = generate_synthetic_candles(bars=360, regime=regime, seed=42)
                sig = analyze_market_regime(candles)
                results = []
                for strat in STRATEGY_REGISTRY:
                    res = BacktestEngine(BacktestConfig(strategy=strat)).run(candles)
                    results.append(
                        {
                            "strategy": res.strategy,
                            "final_equity": res.final_equity,
                            "total_return_pct": res.total_return_pct,
                            "sharpe_ratio": res.sharpe_ratio,
                            "sortino_ratio": res.sortino_ratio,
                            "max_drawdown_pct": res.max_drawdown_pct,
                            "win_rate_pct": res.win_rate_pct,
                            "profit_factor": res.profit_factor,
                            "total_trades": res.total_trades,
                            "equity_curve": res.equity_curve,
                        }
                    )
                payload = json.dumps({"signal": sig.__dict__, "results": results}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
                return

            body = DASHBOARD_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return QuantHandler


def serve_dashboard(host: str = "127.0.0.1", port: int = 8088) -> None:
    server = HTTPServer((host, port), create_handler())
    print(f"Hydra Quant Dashboard listening on http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
