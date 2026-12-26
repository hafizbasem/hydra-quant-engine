@echo off
echo ================================================
echo    ADVANCED CRYPTO TRADING SYSTEM
echo    50+ Coins | Grok 4 AI | Real-time Analysis
echo ================================================
echo.

set PYTHON=python

echo [1/3] Installing required packages...
%PYTHON% -m pip install flask flask-cors aiohttp pandas numpy ta websockets fastapi uvicorn --quiet

echo.
echo [2/3] Starting integrated system...
echo.

REM Create the integrated launcher
(
echo import asyncio
echo import threading
echo from advanced_crypto_analyzer import AdvancedCryptoAnalyzer
echo from grok_market_analyzer import GrokMarketAnalyzer
echo from ultimate_crypto_dashboard import app, update_market_data
echo.
echo async def run_analyzer^(^):
echo     """Run the market analyzer"""
echo     analyzer = AdvancedCryptoAnalyzer^(^)
echo     grok = GrokMarketAnalyzer^("YOUR_XAI_API_KEYIHLkHtnZlihmmNj"^)
echo     
echo     while True:
echo         try:
echo             async with analyzer:
echo                 # Analyze market
echo                 market_data = await analyzer.analyze_all_coins^(^)
echo                 
echo                 # Get AI analysis
echo                 ai_analysis = await grok.analyze_market_data^(market_data^)
echo                 
echo                 # Update dashboard
echo                 update_market_data^(market_data, ai_analysis^)
echo                 
echo                 # Wait 5 minutes
echo                 await asyncio.sleep^(300^)
echo         except Exception as e:
echo             print^(f"Error in analyzer: {e}"^)
echo             await asyncio.sleep^(60^)
echo.
echo def run_analyzer_thread^(^):
echo     """Run analyzer in separate thread"""
echo     asyncio.run^(run_analyzer^(^)^)
echo.
echo if __name__ == "__main__":
echo     print^("Starting Advanced Crypto Trading System..."^)
echo     
echo     # Start analyzer in background
echo     analyzer_thread = threading.Thread^(target=run_analyzer_thread, daemon=True^)
echo     analyzer_thread.start^(^)
echo     
echo     # Start dashboard
echo     print^("Dashboard available at: http://localhost:5000"^)
echo     app.run^(host='0.0.0.0', port=5000, debug=False^)
) > integrated_launcher.py

echo.
echo [3/3] Launching system...
echo.
echo ================================================
echo Features:
echo - Real-time analysis of 50+ cryptocurrencies
echo - Grok 4 AI market predictions
echo - Top gainers/losers (30min, 1hr)
echo - Reversal detection algorithm
echo - Grid bot recommendations
echo - Price predictions (1h, 2h, 3h)
echo - Confidence scores
echo.
echo Dashboard: http://localhost:5000
echo ================================================
echo.

start http://localhost:5000
%PYTHON% integrated_launcher.py

pause 