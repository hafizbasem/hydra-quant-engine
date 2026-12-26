import os
from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO
import asyncio
from decimal import Decimal
import time
from typing import Dict, List

from config import config, TARGET_COINS
from core.coinmarketcap_client import CoinMarketCapClient
from core.grok_analyzer import GrokAnalyzer

# --- App Initialization ---
app = Flask(__name__)
app.config['SECRET_KEY'] = config.secret_key
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# --- Global Variables ---
cmc_client: CoinMarketCapClient = None
grok_analyzer: GrokAnalyzer = None
client_initialized = asyncio.Event()
latest_market_data = {}

# --- Client Management ---
async def initialize_clients():
    """Initializes the CoinMarketCap and Grok clients."""
    global cmc_client, grok_analyzer
    if cmc_client is None:
        print("Initializing CoinMarketCap Client...")
        cmc_client = CoinMarketCapClient(api_key=config.coinmarketcap_api_key.get_secret_value())
        
        print("Initializing Grok Analyzer...")
        grok_analyzer = GrokAnalyzer(cmc_client)
        
        client_initialized.set()
        print("✅ All Clients Initialized.")

# --- Data Fetching and Processing ---
def process_cmc_data(listings: Dict) -> List[Dict]:
    """Processes raw CoinMarketCap data to a structured format."""
    processed_data = []
    target_coins_set = set(TARGET_COINS)
    
    if not listings or 'data' not in listings:
        return []

    for coin in listings['data']:
        symbol = coin.get('symbol')
        if symbol in target_coins_set:
            quote = coin.get('quote', {}).get('USD', {})
            processed_data.append({
                "symbol": symbol,
                "price": f"{quote.get('price', 0):.4f}",
                "change_24h": f"{quote.get('percent_change_24h', 0):.2f}",
                "change_1h": f"{quote.get('percent_change_1h', 0):.2f}",
                # CMC doesn't provide 2h/3h/30m directly in this endpoint
                "change_2h": "N/A",
                "change_3h": "N/A",
                "change_30m": "N/A",
            })
    return processed_data

def get_top_movers(coin_data, key, n=10):
    """Gets the top N gainers or losers based on a key."""
    # Filter out N/A values and sort
    valid_coins = [c for c in coin_data if c[key] != "N/A" and isinstance(c[key], str)]
    
    # Sort gainers (descending)
    gainers = sorted(valid_coins, key=lambda x: float(x[key]), reverse=True)[:n]
    
    # Sort losers (ascending)
    losers = sorted(valid_coins, key=lambda x: float(x[key]))[:n]

    return gainers, losers
    
async def fetch_market_data_loop():
    """The main loop to fetch and broadcast market data from CMC."""
    global latest_market_data
    await client_initialized.wait()
    
    while True:
        try:
            print("Fetching latest listings from CoinMarketCap...")
            listings = await cmc_client.get_latest_listings(limit=5000)
            if not listings:
                print("Could not fetch listings from CoinMarketCap.")
                await asyncio.sleep(120) # Wait longer on error
                continue

            coin_data = process_cmc_data(listings)
            
            # --- Calculate Movers ---
            gainers_1h, losers_1h = get_top_movers(coin_data, 'change_1h')
            
            # Since we don't have 30m data, we can just show 1h for both for now
            gainers_30m, losers_30m = get_top_movers(coin_data, 'change_1h')


            # --- Prepare final data structure for emission ---
            latest_market_data = {
                "top_gainers_1h": [{"symbol": g['symbol'], "change": g['change_1h']} for g in gainers_1h],
                "top_losers_1h": [{"symbol": l['symbol'], "change": l['change_1h']} for l in losers_1h],
                "top_gainers_30m": [{"symbol": g['symbol'], "change": g['change_1h']} for g in gainers_30m],
                "top_losers_30m": [{"symbol": l['symbol'], "change": l['change_1h']} for l in losers_30m],
                "coin_data": coin_data
            }
            
            # --- Emit to clients ---
            socketio.emit('market_update', latest_market_data)
            print("Market data from CoinMarketCap updated and broadcasted.")

        except Exception as e:
            print(f"Error in CMC background task: {e}")
        
        await asyncio.sleep(300) # CMC has stricter rate limits, e.g., 5 minutes

# --- Flask Routes and SocketIO Events ---
@app.route('/')
def index():
    """Serve the main dashboard page."""
    return render_template('dashboard.html')

@socketio.on('connect')
def handle_connect():
    """Handle new client connections."""
    print("✅ Client connected.")
    # Send the latest data immediately to the new client if available
    if latest_market_data:
        socketio.emit('market_update', latest_market_data)

def run_analysis_in_background(num_coins: int):
    """Runs the Grok analysis in a background thread."""
    async def analysis_coroutine():
        print(f"Starting async analysis for {num_coins} coins.")
        try:
            async for update in grok_analyzer.start_analysis(num_coins):
                socketio.emit('analysis_update', update)
            print("✅ Analysis coroutine finished.")
        except Exception as e:
            print(f"Error during analysis coroutine: {e}")
            socketio.emit('analysis_update', {"step": "Error", "message": str(e)})


@app.route('/api/start_analysis', methods=['POST'])
def start_analysis():
    """API endpoint to start the analysis process."""
    from flask import request
    
    num_coins = request.json.get('num_coins', 50)
    print(f"Received request to start analysis for {num_coins} coins.")
    
    if not client_initialized.is_set():
        return jsonify({"status": "error", "message": "Clients are not initialized yet."}), 503

    # Run the analysis in a background thread managed by socketio
    socketio.start_background_task(run_analysis_in_background, int(num_coins))
    
    return jsonify({"status": "success", "message": "Analysis initiated."})

# --- Main Application Runner ---
def run_async_loop():
    """Run the asyncio event loop."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(initialize_clients())
    loop.run_until_complete(fetch_market_data_loop())

if __name__ == '__main__':
    print("🚀 Starting Hydra Analysis Dashboard...")
    from threading import Thread
    
    # Run the asyncio logic in a separate thread
    async_thread = Thread(target=run_async_loop, daemon=True)
    async_thread.start()
    
    socketio.run(app, host=config.web_host, port=config.web_port, debug=config.debug) 