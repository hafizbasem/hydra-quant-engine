@echo off
echo ======================================================
echo    HYDRA ADVANCED CRYPTO AI DASHBOARD
echo    Real-time Analysis of 50+ Cryptocurrencies
echo    Powered by Grok 4 AI
echo ======================================================
echo.

set PYTHON=python

echo Installing required packages...
%PYTHON% -m pip install flask flask-cors aiohttp pandas numpy ta requests --quiet

echo.
echo Starting Advanced Crypto Dashboard...
echo.
echo Features:
echo ✓ Real-time price data for 50+ coins
echo ✓ Top 10 gainers/losers (30min, 1hr)
echo ✓ AI-powered predictions (1h, 2h, 3h)
echo ✓ Reversal detection with confidence scores
echo ✓ Grid bot recommendations
echo ✓ Detailed analysis for each coin
echo.
echo Dashboard URL: http://localhost:5000
echo.
echo Opening browser...
timeout /t 3 /nobreak >nul
start http://localhost:5000

%PYTHON% ultimate_crypto_dashboard.py

pause 