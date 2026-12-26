#!/usr/bin/env python3
"""
AL BLACK ARAKANIAN GUY (ABAG) - Professional Fixed Edition
Advanced cryptocurrency analysis with working data fetching
Created: July 16, 2025
"""

from flask import Flask, render_template_string, jsonify, request
import threading
import json
import time
from datetime import datetime, timedelta
import asyncio
from coinmarketcap_analyzer_fixed import CoinMarketCapAnalyzer, MASTER_COIN_LIST
from core.grok_ai_analyzer import GrokAIAnalyzer
from core.binance_client import BinanceClient

app = Flask(__name__)

# --- Global State & Configuration ---
analysis_status = {
    'is_running': False,
    'current_step': 'Ready',
    'progress': 0,
    'total_coins': 0,
    'analyzed_coins': 0,
    'start_time': None,
    'results': None,
}
live_market_data = {
    'gainers_1h': [],
    'losers_1h': [],
    'gainers_30m': [],
    'losers_30m': [],
    'timestamp': None
}
# Initialize key components
cmc_analyzer = CoinMarketCapAnalyzer()
grok_analyzer = GrokAIAnalyzer()
binance_client = BinanceClient() # Assuming default or env-based config

# --- Live Data Background Thread ---
def update_live_data_periodically():
    """Fetches live market data every 60 seconds."""
    while True:
        try:
            print("Fetching live market data...")
            # Fetch a small number of top coins to find movers
            top_coins = cmc_analyzer.get_top_cryptocurrencies(limit=100)
            if top_coins:
                # Calculate custom timeframes
                for coin in top_coins:
                    hist_data = cmc_analyzer.get_historical_data(coin['symbol'], count=12) # ~1hr of 5m data
                    changes = cmc_analyzer.calculate_price_changes(hist_data, coin['quote']['USD']['price'])
                    coin['quote']['USD'].update(changes)

                # Get movers for 30m and 1h
                live_market_data['gainers_30m'] = sorted([c for c in top_coins if c['quote']['USD'].get('change_30m') is not None], key=lambda x: x['quote']['USD']['change_30m'], reverse=True)[:10]
                live_market_data['losers_30m'] = sorted([c for c in top_coins if c['quote']['USD'].get('change_30m') is not None], key=lambda x: x['quote']['USD']['change_30m'])[:10]
                live_market_data['gainers_1h'] = sorted([c for c in top_coins if c['quote']['USD'].get('percent_change_1h') is not None], key=lambda x: x['quote']['USD']['percent_change_1h'], reverse=True)[:10]
                live_market_data['losers_1h'] = sorted([c for c in top_coins if c['quote']['USD'].get('percent_change_1h') is not None], key=lambda x: x['quote']['USD']['percent_change_1h'])[:10]
                live_market_data['timestamp'] = datetime.now().isoformat()
        except Exception as e:
            print(f"Error updating live data: {e}")
        
        time.sleep(60) # Update every 60 seconds

live_data_thread = threading.Thread(target=update_live_data_periodically, daemon=True)
live_data_thread.start()

# --- HTML Template ---
# This will be heavily updated with a new professional design
ABAG_PROFESSIONAL_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ABAG Professional - Hydra System</title>
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0-beta3/css/all.min.css" rel="stylesheet">
    <style>
        :root {
            --bg-primary: #0d1117;
            --bg-secondary: #161b22;
            --border-color: #30363d;
            --text-primary: #c9d1d9;
            --text-secondary: #8b949e;
            --blue-primary: #58a6ff;
            --blue-secondary: #1f6feb;
            --green: #3fb950;
            --red: #f85149;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif;
            background-color: var(--bg-primary);
            color: var(--text-primary);
            margin: 0;
            line-height: 1.5;
        }
        .container { max-width: 1600px; margin: auto; padding: 20px; }
        .grid { display: grid; grid-template-columns: repeat(12, 1fr); gap: 24px; }
        
        /* Header */
        .header {
            grid-column: 1 / -1;
            text-align: center;
            padding-bottom: 20px;
            border-bottom: 1px solid var(--border-color);
        }
        .header h1 {
            color: var(--blue-primary);
            font-size: 2.5em;
            margin: 0;
        }
        .header p {
            color: var(--text-secondary);
            font-size: 1.2em;
        }

        /* Card styles */
        .card {
            background-color: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: 6px;
            padding: 20px;
        }
        .card-title {
            font-size: 1.4em;
            color: var(--text-primary);
            margin: 0 0 20px 0;
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 10px;
        }

        /* Control Panel */
        .control-panel { grid-column: 1 / -1; display: flex; align-items: center; gap: 20px; }
        #coins-count {
            background-color: var(--bg-primary);
            color: var(--text-primary);
            border: 1px solid var(--border-color);
            border-radius: 6px;
            padding: 8px 12px;
            width: 80px;
        }
        #start-analysis-btn {
            background-color: var(--blue-secondary);
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 6px;
            cursor: pointer;
            font-weight: bold;
            transition: background-color 0.2s;
        }
        #start-analysis-btn:hover { background-color: var(--blue-primary); }

        /* Status Panel */
        .status-panel { grid-column: 1 / -1; }
        #status-text { font-size: 1.1em; margin-bottom: 10px; }
        #status-progress { width: 100%; -webkit-appearance: none; appearance: none; height: 10px; border-radius: 5px; overflow: hidden; }
        #status-progress::-webkit-progress-bar { background-color: var(--bg-primary); }
        #status-progress::-webkit-progress-value { background-color: var(--blue-primary); }
        
        /* Live Data Tables */
        .live-data { grid-column: 1 / 5; }
        .data-table { width: 100%; border-collapse: collapse; }
        .data-table th, .data-table td { padding: 8px; text-align: left; border-bottom: 1px solid var(--border-color); }
        .data-table th { color: var(--text-secondary); }
        .positive { color: var(--green); }
        .negative { color: var(--red); }
        
        /* Analysis Results */
        .results-container { grid-column: 5 / 13; display: none; }
        .results-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-top: 20px; }
        .prediction-card { background-color: var(--bg-primary); border: 1px solid var(--border-color); padding: 15px; border-radius: 6px; }
        .full-analysis-table { grid-column: 1 / -1; margin-top: 20px; }
        
        /* Grok AI Chat */
        .grok-chat { grid-column: 1 / -1; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>ABAG Professional</h1>
            <p>Hydra Real-Time Analysis System</p>
        </div>
        
        <div class="grid">
            <!-- Controls Section -->
            <div class="card control-panel">
                <label for="coins-count">Coins to Analyze:</label>
                <input type="number" id="coins-count" value="50" min="10" max="100">
                <button id="start-analysis-btn"><i class="fas fa-play"></i> Start Full Analysis</button>
            </div>

            <!-- Status Section -->
            <div class="card status-panel">
                <h3 class="card-title">Analysis Status</h3>
                <p id="status-text">Ready</p>
                <progress id="status-progress" value="0" max="100"></progress>
            </div>

            <!-- Live Market Movers -->
            <div class="card live-data">
                <h3 class="card-title">Live Movers (1h)</h3>
                <h4><i class="fas fa-arrow-up positive"></i> Gainers</h4>
                <table class="data-table" id="gainers-1h"></table>
                <h4 style="margin-top: 20px;"><i class="fas fa-arrow-down negative"></i> Losers</h4>
                <table class="data-table" id="losers-1h"></table>
            </div>
            <div class="card live-data">
                <h3 class="card-title">Live Movers (30min)</h3>
                <h4><i class="fas fa-arrow-up positive"></i> Gainers</h4>
                <table class="data-table" id="gainers-30m"></table>
                <h4 style="margin-top: 20px;"><i class="fas fa-arrow-down negative"></i> Losers</h4>
                <table class="data-table" id="losers-30m"></table>
            </div>

            <!-- Analysis Results -->
            <div class="card results-container">
                <h3 class="card-title">AI Analysis & Predictions</h3>
                <!-- AI predictions and detailed coin analysis will be rendered here -->
            </div>

            <!-- Grok AI Chat -->
            <div class="card grok-chat">
                <h3 class="card-title">Grok AI Chat</h3>
                <!-- Chat interface will go here -->
            </div>
        </div>
    </div>
    <script>
        document.addEventListener('DOMContentLoaded', () => {
            const coinsCountInput = document.getElementById('coins-count');
            const startBtn = document.getElementById('start-analysis-btn');
            const statusText = document.getElementById('status-text');
            const statusBar = document.getElementById('status-progress');
            const resultsContainer = document.querySelector('.results-container');

            let analysisPollingInterval;

            // --- Event Listeners ---
            startBtn.addEventListener('click', startAnalysis);

            // --- Core Functions ---
            function startAnalysis() {
                const coinsCount = parseInt(coinsCountInput.value);
                if (isNaN(coinsCount) || coinsCount < 10) {
                    alert("Please enter a valid number of coins (at least 10).");
                    return;
                }

                startBtn.disabled = true;
                startBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Starting...';
                resultsContainer.style.display = 'none';

                fetch('/api/start_analysis', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ coins_count: coinsCount })
                })
                .then(res => res.json())
                .then(data => {
                    if (data.error) {
                        throw new Error(data.error);
                    }
                    // Start polling for status updates
                    analysisPollingInterval = setInterval(pollAnalysisStatus, 2000);
                })
                .catch(error => {
                    console.error('Error starting analysis:', error);
                    statusText.innerText = `Error: ${error.message}`;
                    resetControls();
                });
            }

            function pollAnalysisStatus() {
                fetch('/api/analysis_status')
                    .then(res => res.json())
                    .then(data => {
                        statusText.innerText = data.current_step;
                        statusBar.value = data.progress;

                        if (!data.is_running) {
                            clearInterval(analysisPollingInterval);
                            resetControls();
                            if (data.results) {
                                displayResults(data.results);
                            } else if (data.current_step.toLowerCase().includes('error')) {
                                // Handle error state
                                resultsContainer.style.display = 'block';
                                resultsContainer.innerHTML = `<h3 class="card-title">Analysis Failed</h3><p class="negative">${data.current_step}</p>`;
                            }
                        }
                    })
                    .catch(error => {
                        console.error('Error polling status:', error);
                        clearInterval(analysisPollingInterval);
                        resetControls();
                    });
            }
            
            function displayResults(results) {
                resultsContainer.style.display = 'block';
                const { predictions, all_coins_analysis } = results;

                let html = `<h3 class="card-title">AI Analysis Results</h3>`;
                html += `<p><strong>Market Outlook:</strong> ${predictions.market_outlook}</p>`;

                // Top Picks
                html += '<h4>Top 3 Predictions</h4><div class="results-grid">';
                predictions.top_picks.forEach(pick => {
                    html += `
                        <div class="prediction-card">
                            <h5><i class="fas fa-star" style="color: #fdd835;"></i> ${pick.symbol}</h5>
                            <p><strong>Reason:</strong> ${pick.reason}</p>
                            <ul>
                                <li><strong>1-Hour:</strong> <span class="positive">${pick.predictions['1_hour'].change_percent}%</span> (Confidence: ${pick.predictions['1_hour'].confidence}%)</li>
                                <li><strong>2-Hour:</strong> <span class="positive">${pick.predictions['2_hour'].change_percent}%</span> (Confidence: ${pick.predictions['2_hour'].confidence}%)</li>
                                <li><strong>3-Hour:</strong> <span class="positive">${pick.predictions['3_hour'].change_percent}%</span> (Confidence: ${pick.predictions['3_hour'].confidence}%)</li>
                            </ul>
                        </div>
                    `;
                });
                html += '</div>';

                // Full analysis table
                html += `<div class="full-analysis-table">
                            <h4>Full Analysis Report</h4>
                            <table class="data-table">
                                <thead>
                                    <tr>
                                        <th>Symbol</th>
                                        <th>Price</th>
                                        <th>1h %</th>
                                        <th>24h %</th>
                                        <th>AI Rating</th>
                                        <th>AI Summary</th>
                                    </tr>
                                </thead>
                                <tbody>`;
                all_coins_analysis.forEach(coin => {
                    html += `
                        <tr>
                            <td><strong>${coin.symbol}</strong></td>
                            <td>$${coin.current_price.toFixed(4)}</td>
                            <td class="${coin.change_1h >= 0 ? 'positive' : 'negative'}">${coin.change_1h.toFixed(2)}%</td>
                            <td class="${coin.change_24h >= 0 ? 'positive' : 'negative'}">${coin.change_24h.toFixed(2)}%</td>
                            <td>${coin.analysis.rating}/100</td>
                            <td>${coin.analysis.summary}</td>
                        </tr>
                    `;
                });
                html += `</tbody></table></div>`;

                resultsContainer.innerHTML = html;
            }

            function resetControls() {
                startBtn.disabled = false;
                startBtn.innerHTML = '<i class="fas fa-play"></i> Start Full Analysis';
            }

            // --- Live Data Rendering ---
            function fetchLiveData() {
                fetch('/api/live_data')
                    .then(res => res.json())
                    .then(data => {
                        updateMoverTable('gainers-1h', data.gainers_1h, 'percent_change_1h');
                        updateMoverTable('losers-1h', data.losers_1h, 'percent_change_1h');
                        updateMoverTable('gainers-30m', data.gainers_30m, 'change_30m');
                        updateMoverTable('losers-30m', data.losers_30m, 'change_30m');
                    });
            }

            function updateMoverTable(tableId, data, changeKey) {
                const table = document.getElementById(tableId);
                if (!table) return;
                
                let html = '<thead><tr><th>Symbol</th><th>Price</th><th>Change</th></tr></thead><tbody>';
                if (data && data.length > 0) {
                    data.forEach(coin => {
                        const price = coin.quote.USD.price;
                        const change = coin.quote.USD[changeKey];
                        html += `
                            <tr>
                                <td><strong>${coin.symbol}</strong></td>
                                <td>$${price.toFixed(4)}</td>
                                <td class="${change >= 0 ? 'positive' : 'negative'}">${change.toFixed(2)}%</td>
                            </tr>
                        `;
                    });
                } else {
                    html += '<tr><td colspan="3">Loading...</td></tr>';
                }
                html += '</tbody>';
                table.innerHTML = html;
            }

            // Initial load and periodic refresh
            fetchLiveData();
            setInterval(fetchLiveData, 30000); // Refresh every 30 seconds
        });
    </script>
</body>
</html>
"""

# --- API Endpoints ---
@app.route('/')
def dashboard():
    """Serve the main dashboard page."""
    return render_template_string(ABAG_PROFESSIONAL_HTML)

@app.route('/api/start_analysis', methods=['POST'])
def start_analysis_endpoint():
    """Endpoint to kick off the comprehensive analysis."""
    global analysis_status
    if analysis_status['is_running']:
        return jsonify({'error': 'Analysis is already in progress.'}), 400

    data = request.get_json()
    coins_count = int(data.get('coins_count', 50))

    # Run analysis in a background thread
    thread = threading.Thread(target=run_comprehensive_analysis, args=(coins_count,))
    thread.start()

    return jsonify({'message': 'Analysis started successfully.'})

@app.route('/api/analysis_status')
def get_analysis_status():
    """Endpoint to poll for the current status of the analysis."""
    return jsonify(analysis_status)

@app.route('/api/live_data')
def get_live_data():
    """Endpoint to get live market data (gainers/losers)."""
    # This should be updated by a background thread periodically
    return jsonify(live_market_data)

# --- Background Analysis Logic ---
def run_comprehensive_analysis(coins_count: int):
    """The main analysis function, designed to run in a background thread."""
    global analysis_status
    
    try:
        # --- Initialization ---
        analysis_status.update({
            'is_running': True, 'current_step': 'Initializing...', 'progress': 5,
            'start_time': datetime.now().isoformat(), 'results': None
        })

        # --- Step 1: Fetch Top Coins from Binance ---
        analysis_status.update({'current_step': f'Fetching top {coins_count} coins from Binance...', 'progress': 10})
        
        # Get top coins by volume from Binance and filter against our master list
        top_binance_symbols = asyncio.run(binance_client.get_top_coins_by_volume(limit=coins_count * 2)) # Fetch more to ensure we get enough from our list
        
        analysis_status.update({'current_step': 'Filtering against master coin list...', 'progress': 20})
        
        symbols_to_analyze = [s for s in top_binance_symbols if s in MASTER_COIN_LIST][:coins_count]
        analysis_status['total_coins'] = len(symbols_to_analyze)

        # --- Step 2: Fetch Detailed Data from CoinMarketCap ---
        analysis_status.update({'current_step': f'Fetching detailed data for {len(symbols_to_analyze)} coins...', 'progress': 30})
        
        # Fetch data for the filtered list
        cryptocurrencies = cmc_analyzer.get_filtered_cryptocurrencies(symbols_to_analyze)

        if not cryptocurrencies:
            raise ValueError("Failed to fetch cryptocurrency data from CoinMarketCap.")

        # --- Step 3: Detailed Technical Analysis (including custom timeframes) ---
        analysis_status.update({'current_step': 'Performing technical analysis...', 'progress': 50})
        
        all_analysis = []
        for i, crypto in enumerate(cryptocurrencies):
            # Fetch historical data for custom change calculations
            hist_data = cmc_analyzer.get_historical_data(crypto['symbol'])
            cmc_analyzer.historical_data[crypto['symbol']] = hist_data
            
            # Run the main analysis
            analysis = cmc_analyzer.analyze_cryptocurrency(crypto)
            all_analysis.append(analysis)
            
            # Update progress
            analysis_status['analyzed_coins'] = i + 1
            analysis_status['progress'] = 50 + int((i + 1) / len(cryptocurrencies) * 30)
            analysis_status['current_step'] = f"Analyzing {crypto['symbol']} ({i+1}/{len(cryptocurrencies)})"

        # --- Step 4: Grok AI Analysis ---
        analysis_status.update({'current_step': 'Running Grok AI analysis and predictions...', 'progress': 80})
        grok_results = grok_analyzer.run_full_analysis_process(all_analysis)

        # --- Finalization ---
        analysis_status.update({
            'is_running': False, 'current_step': 'Analysis complete!', 'progress': 100,
            'results': grok_results
        })

    except Exception as e:
        analysis_status.update({
            'is_running': False, 'current_step': f'Error: {str(e)}', 'progress': 0
        })
        print(f"Error during analysis: {e}")

# --- Main Execution ---
if __name__ == '__main__':
    # You would typically run this via a WSGI server like Gunicorn or Waitress
    # For development:
    app.run(host='0.0.0.0', port=5000, debug=True) 