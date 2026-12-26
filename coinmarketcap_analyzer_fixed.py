#!/usr/bin/env python3
"""
CoinMarketCap Fixed Analyzer for ABAG System
Real-time cryptocurrency analysis using CoinMarketCap Pro API with SSL fix
Created: July 16, 2025
"""

import requests
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging
import time
import ssl
import urllib3
import random # Added for news sentiment simulation

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# The user-provided master list of allowed cryptocurrencies
MASTER_COIN_LIST = [
    "BTC", "ETH", "XRP", "USDT", "BNB", "SOL", "USDC", "DOGE", "TRX", "STETH", "ADA", "HYPE", "WBTC", "SUI", 
    "XLM", "WSTETH", "LINK", "BCH", "HBAR", "AVAX", "WEETH", "LEO", "SHIB", "TON", "WETH", "LTC", "USDS", 
    "BSC-USD", "WBT", "DOT", "CBBTC", "UNI", "USDE", "PEPE", "BGB", "AAVE", "TAO", "DAI", "PI", "CRO", "APT", 
    "NEAR", "SUSDE", "ICP", "ONDO", "OKB", "ETC", "BUIDL", "JITOSOL", "ALGO", "MNT", "PUMP", "KAS", "BONK", 
    "ENA", "USD1", "SEI", "VET", "ATOM", "ARB", "POL", "PENGU", "RENDER", "FTN", "FET", "SUSDS", "GT", 
    "TRUMP", "WLD", "FIL", "LBTC", "SKY", "QNT", "BNSOL", "JLP", "JUP", "KCS", "RSETH", "FDUSD", "USDTB", 
    "RETH", "SPX", "TIA", "USDT0", "NEXO", "IP", "INJ", "STX", "XDC", "FARTCOIN", "FLR", "OP", "METH", 
    "OSETH", "S", "SOLVBTC", "VIRTUAL", "WIF", "EZETH", "LSETH", "CRV", "IMX", "GRT", "FLOKI", "PAXG", 
    "SYRUPUSDC", "CLBTC", "WBNB", "KAIA", "A", "IOTA", "JUPSOL", "PYUSD", "CAKE", "THETA", "XAUT", "MSOL", 
    "LDO", "GALA", "ENS", "JASMY", "RAY", "SAND", "TKX", "AERO", "USTB", "PYTH", "OUSG", "SAROS", "M", 
    "XTZ", "CMETH", "BTT", "SUPEROETH", "USDX", "MORPHO", "JTO", "PENDLE", "WAL", "USDF", "CGETH.HASHKEY", 
    "MOG", "XCN", "FLOW", "USDY", "TBTC", "MANA", "TEL", "AB", "USD0", "XSOLVBTC", "HNT", "BRETT", "WHYPE", 
    "CORE", "BTC.B", "RUNE", "STHYPE", "APE", "CFX", "STRK", "RLUSD", "USDD", "B", "TUSD", "AR", "BDX", 
    "SYRUP", "ETHX", "RSR", "VENOM", "DEEP", "DYDX", "1INCH", "KAVA", "ETHFI", "COMP", "NEO", "CBETH", 
    "AIOZ", "EIGEN", "EGLD", "NFT", "ZK", "TURBO", "AXS", "XEC", "DEXE"
]

class CoinMarketCapAnalyzer:
    """Advanced cryptocurrency analyzer using CoinMarketCap Pro API with SSL fix"""
    
    def __init__(self, api_key: str = "54eae4fb-b861-413e-8c2e-924012ccbf7d"):
        self.api_key = api_key
        self.base_url = "https://pro-api.coinmarketcap.com/v1"
        self.headers = {
            'Accepts': 'application/json',
            'X-CMC_PRO_API_KEY': self.api_key,
            'User-Agent': 'ABAG-CryptoAnalyzer/1.0'
        }
        
        # Create session with SSL verification disabled
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.session.verify = False  # Disable SSL verification
        
        self.market_data = {}
        self.historical_data = {}
        
    def get_filtered_cryptocurrencies(self, symbols: List[str]) -> List[Dict]:
        """Get cryptocurrency data for a specific list of symbols."""
        try:
            logger.info(f"🔍 Fetching data for {len(symbols)} specified cryptocurrencies from CoinMarketCap...")
            
            cryptocurrencies = []
            # CoinMarketCap API allows up to 100 symbols per request
            batch_size = 100
            
            for i in range(0, len(symbols), batch_size):
                batch_symbols = symbols[i:i + batch_size]
                quotes = self.get_cryptocurrency_quotes(batch_symbols)
                if quotes:
                    # The quotes endpoint returns a dictionary, we need the values
                    for symbol, data in quotes.items():
                        if isinstance(data, list): # API can sometimes wrap in a list
                            cryptocurrencies.extend(data)
                        else:
                            cryptocurrencies.append(data)

                # Add a small delay to respect API rate limits
                time.sleep(1)
            
            if cryptocurrencies:
                logger.info(f"✅ Successfully fetched data for {len(cryptocurrencies)} cryptocurrencies.")
                # Sort by market cap rank by default
                cryptocurrencies.sort(key=lambda x: x.get('cmc_rank', float('inf')))
                return cryptocurrencies
            else:
                logger.error("❌ Failed to fetch any data from the API for the specified symbols.")
                return []
                
        except Exception as e:
            logger.error(f"❌ An error occurred while fetching specified cryptocurrency data: {e}")
            return []

    def get_top_cryptocurrencies(self, limit: int = 100) -> List[Dict]:
        """Get top cryptocurrencies by market cap, filtered by the master list."""
        try:
            logger.info(f"🔍 Fetching the top {limit} cryptocurrencies from CoinMarketCap...")
            
            url = f"{self.base_url}/cryptocurrency/listings/latest"
            parameters = {
                'start': '1',
                'limit': str(limit),
                'convert': 'USD',
            }
            
            response = self.session.get(url, params=parameters, timeout=30)
            response.raise_for_status()
            data = response.json()

            if data['status']['error_code'] == 0:
                # Filter the response to only include coins from our master list
                all_cryptos = data['data']
                filtered_cryptos = [
                    crypto for crypto in all_cryptos if crypto['symbol'] in MASTER_COIN_LIST
                ]
                logger.info(f"✅ Fetched {len(all_cryptos)} coins, {len(filtered_cryptos)} are in the master list.")
                return filtered_cryptos
            else:
                logger.error(f"❌ API Error: {data['status']['error_message']}")
                return []
                
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Network error fetching top cryptocurrencies: {e}")
            return []
        except Exception as e:
            logger.error(f"❌ An unexpected error occurred fetching top cryptocurrencies: {e}")
            return []
    
    def get_cryptocurrency_quotes(self, symbols: List[str]) -> Dict:
        """Get current quotes for specific cryptocurrencies"""
        try:
            # First, clean symbols to ensure they are in the master list
            valid_symbols = [s for s in symbols if s in MASTER_COIN_LIST]
            if not valid_symbols:
                logger.warning("⚠️ No valid symbols provided for quote fetching.")
                return {}

            url = f"{self.base_url}/cryptocurrency/quotes/latest"
            parameters = {
                'symbol': ','.join(valid_symbols),
                'convert': 'USD'
            }
            
            response = self.session.get(url, params=parameters, timeout=30)
            response.raise_for_status()
            data = response.json()

            if data['status']['error_code'] == 0:
                return data.get('data', {})
            
            logger.error(f"❌ API Error fetching quotes: {data['status']['error_message']}")
            return {}
                
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Network error fetching quotes: {e}")
            return {}
        except Exception as e:
            logger.error(f"❌ An unexpected error occurred fetching quotes: {e}")
            return {}

    def get_historical_data(self, symbol: str, interval: str = '5m', count: int = 100) -> List:
        """
        Fetches historical k-line data for a single cryptocurrency.
        'interval' can be e.g., '5m', '15m', '1h', '4h', '1d'.
        """
        try:
            if symbol not in MASTER_COIN_LIST:
                logger.warning(f"⚠️ {symbol} is not in the master list. Skipping historical data fetch.")
                return []

            logger.info(f"🔍 Fetching historical data for {symbol} with interval {interval}...")
            url = f"{self.base_url}/cryptocurrency/ohlcv/historical"
            parameters = {
                'symbol': symbol,
                'convert': 'USD',
                'time_period': 'hourly', # We will aggregate this ourselves
                'count': count, # Fetch enough data points to calculate changes
            }
            
            response = self.session.get(url, params=parameters, timeout=30)
            response.raise_for_status()
            data = response.json()

            if data['status']['error_code'] == 0 and data.get('data'):
                # The V2 API nests data differently
                quotes = data['data'].get(symbol, [])
                if quotes:
                    return quotes[0].get('quotes', [])
                return []
            else:
                logger.error(f"❌ API Error fetching historical data for {symbol}: {data['status'].get('error_message')}")
                return []

        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Network error fetching historical data for {symbol}: {e}")
            return []
        except Exception as e:
            logger.error(f"❌ An unexpected error occurred fetching historical data for {symbol}: {e}")
            return []

    def analyze_cryptocurrency(self, crypto_data: Dict) -> Dict:
        """Comprehensive analysis of a single cryptocurrency"""
        try:
            symbol = crypto_data['symbol']
            
            logger.info(f"🔍 Analyzing {symbol}...")
            
            # Basic data
            quote = crypto_data.get('quote', {}).get('USD', {})
            analysis = {
                'symbol': symbol,
                'name': crypto_data.get('name', 'N/A'),
                'current_price': quote.get('price'),
                'market_cap': quote.get('market_cap', 0),
                'volume_24h': quote.get('volume_24h', 0),
                'circulating_supply': crypto_data.get('circulating_supply', 0),
                'total_supply': crypto_data.get('total_supply', 0),
                'max_supply': crypto_data.get('max_supply', 0),
                'market_cap_rank': crypto_data['cmc_rank'],
                
                # Price changes - ensure keys exist
                'change_1h': quote.get('percent_change_1h'),
                'change_24h': quote.get('percent_change_24h'),
                'change_7d': quote.get('percent_change_7d'),
                'change_30d': quote.get('percent_change_30d'),
                'change_60d': quote.get('percent_change_60d'),
                'change_90d': quote.get('percent_change_90d'),
                
                # Custom timeframes - we will calculate these separately
                'change_30m': None,
                'change_2h': None,
                'change_3h': None,

                # Technical indicators
                'volume_change_24h': quote.get('volume_change_24h'),
                'market_cap_dominance': quote.get('market_cap_dominance', 0),
                'fully_diluted_market_cap': quote.get('fully_diluted_market_cap', 0),
                
                'last_updated': quote['last_updated'],
                'timestamp': datetime.now().isoformat()
            }
            
            # Calculate technical scores
            analysis.update(self.calculate_technical_scores(analysis))
            
            # Calculate reversal probability
            analysis['reversal_score'] = self.calculate_reversal_probability(analysis)
            analysis['is_reversal_candidate'] = analysis['reversal_score'] > 70
            
            # Generate signals
            analysis['signals'] = self.generate_trading_signals(analysis)
            
            # Calculate custom price changes
            analysis.update(self.calculate_price_changes(self.historical_data.get(symbol, []), analysis['current_price']))
            
            logger.info(f"✅ Analysis for {symbol} complete. Score: {analysis.get('reversal_score', 0):.1f}")
            return analysis
            
        except Exception as e:
            logger.error(f"❌ Error analyzing {crypto_data.get('symbol', 'Unknown')}: {e}")
            return {
                'symbol': crypto_data.get('symbol', 'Unknown'),
                'error': str(e),
                'reversal_score': 0,
                'timestamp': datetime.now().isoformat()
            }
    
    def calculate_technical_scores(self, analysis: Dict) -> Dict:
        """Calculate technical analysis scores"""
        try:
            # Momentum score (based on price changes)
            momentum_score = 0
            if analysis['change_1h'] > 0:
                momentum_score += 20
            if analysis['change_24h'] > 0:
                momentum_score += 30
            if analysis['change_7d'] > 0:
                momentum_score += 25
            
            # Volume analysis
            volume_score = 0
            if analysis['volume_change_24h'] > 10:
                volume_score += 25
            elif analysis['volume_change_24h'] > 0:
                volume_score += 15
            
            # Market cap strength
            market_cap_score = 0
            if analysis['market_cap_rank'] <= 10:
                market_cap_score += 30
            elif analysis['market_cap_rank'] <= 50:
                market_cap_score += 20
            elif analysis['market_cap_rank'] <= 100:
                market_cap_score += 10
            
            # Volatility assessment
            volatility = abs(analysis['change_1h']) + abs(analysis['change_24h']) / 2
            volatility_score = min(25, volatility * 2)  # Higher volatility = higher opportunity
            
            return {
                'momentum_score': momentum_score,
                'volume_score': volume_score,
                'market_cap_score': market_cap_score,
                'volatility_score': volatility_score,
                'technical_score': momentum_score + volume_score + market_cap_score + volatility_score
            }
            
        except Exception as e:
            logger.error(f"خطأ في حساب النقاط التقنية: {e}")
            return {
                'momentum_score': 0, 'volume_score': 0, 'market_cap_score': 0,
                'volatility_score': 0, 'technical_score': 0
            }
    
    def calculate_reversal_probability(self, analysis: Dict) -> float:
        """Calculate probability of price reversal"""
        try:
            score = 0
            
            # Strong decline followed by volume increase
            if analysis['change_1h'] < -2 and analysis['volume_change_24h'] > 10:
                score += 30
            
            # Oversold conditions
            if analysis['change_24h'] < -10:
                score += 25
            elif analysis['change_24h'] < -5:
                score += 15
            
            # Technical rebound signals
            if analysis['change_1h'] > 0 and analysis['change_24h'] < 0:
                score += 20  # Recent recovery from decline
            
            # Market cap strength (stronger coins more likely to recover)
            score += analysis.get('market_cap_score', 0) * 0.5
            
            # Volume confirmation
            score += analysis.get('volume_score', 0) * 0.8
            
            # Volatility opportunity
            if analysis.get('volatility_score', 0) > 15:
                score += 15
            
            return min(100, max(0, score))
            
        except Exception as e:
            logger.error(f"خطأ في حساب احتمالية الانعكاس: {e}")
            return 0
    
    def generate_trading_signals(self, analysis: Dict) -> Dict:
        """Generate trading signals"""
        try:
            signals = {
                'action': 'hold',
                'strength': 'weak',
                'confidence': 0,
                'entry_price': analysis.get('current_price', 0),
                'target_1h': 0,
                'target_2h': 0,
                'target_3h': 0
            }
            
            reversal_score = analysis.get('reversal_score', 0)
            change_1h = analysis.get('change_1h', 0)
            change_24h = analysis.get('change_24h', 0)
            
            # Determine action based on multiple factors
            if reversal_score > 80 and change_24h < -5:
                signals['action'] = 'strong_buy'
                signals['strength'] = 'strong'
                signals['confidence'] = min(95, reversal_score)
                
                # Aggressive targets for strong signals
                signals['target_1h'] = 3.0
                signals['target_2h'] = 5.5
                signals['target_3h'] = 8.0
                
            elif reversal_score > 65 and (change_1h > 0 or change_24h < -3):
                signals['action'] = 'buy'
                signals['strength'] = 'medium'
                signals['confidence'] = min(85, reversal_score)
                
                # Moderate targets
                signals['target_1h'] = 1.5
                signals['target_2h'] = 3.0
                signals['target_3h'] = 5.0
                
            elif reversal_score > 50:
                signals['action'] = 'watch'
                signals['strength'] = 'weak'
                signals['confidence'] = min(70, reversal_score)
                
                # Conservative targets
                signals['target_1h'] = 0.8
                signals['target_2h'] = 1.5
                signals['target_3h'] = 2.5
            
            return signals
            
        except Exception as e:
            logger.error(f"خطأ في توليد الإشارات: {e}")
            return {'action': 'hold', 'strength': 'weak', 'confidence': 0}
    
    def get_market_movers(self, cryptocurrencies: List[Dict], timeframe: str = '1h') -> Dict:
        """Get top gainers and losers for specified timeframe"""
        try:
            change_key = f'percent_change_{timeframe}'
            
            # Filter out cryptocurrencies without the required change data
            valid_cryptos = [
                crypto for crypto in cryptocurrencies 
                if crypto.get('quote', {}).get('USD', {}).get(change_key) is not None
            ]
            
            if not valid_cryptos:
                return {'gainers': [], 'losers': []}
            
            # Sort by price change
            sorted_by_change = sorted(
                valid_cryptos,
                key=lambda x: x['quote']['USD'].get(change_key, 0),
                reverse=True
            )
            
            gainers = sorted_by_change[:10]
            losers = sorted_by_change[-10:][::-1]  # Reverse to show biggest losers first
            
            return {
                'gainers': [self.format_mover_data(crypto, timeframe) for crypto in gainers],
                'losers': [self.format_mover_data(crypto, timeframe) for crypto in losers]
            }
            
        except Exception as e:
            logger.error(f"خطأ في جلب أكثر العملات تحركاً: {e}")
            return {'gainers': [], 'losers': []}
    
    def format_mover_data(self, crypto: Dict, timeframe: str) -> Dict:
        """Format cryptocurrency data for movers display"""
        quote = crypto['quote']['USD']
        change_key = f'percent_change_{timeframe}'
        
        return {
            'symbol': crypto['symbol'],
            'name': crypto['name'],
            'current_price': quote['price'],
            'change': quote.get(change_key, 0),
            'volume_24h': quote.get('volume_24h', 0),
            'market_cap': quote.get('market_cap', 0),
            'rank': crypto['cmc_rank']
        }
    
    def analyze_batch(self, cryptocurrencies: List[Dict], batch_size: int = 10) -> List[Dict]:
        """Analyze cryptocurrencies in batches"""
        try:
            all_analysis = []
            total_batches = (len(cryptocurrencies) + batch_size - 1) // batch_size
            
            for i in range(0, len(cryptocurrencies), batch_size):
                batch = cryptocurrencies[i:i + batch_size]
                batch_num = (i // batch_size) + 1
                
                logger.info(f"📊 Analyzing batch {batch_num} of {total_batches} ({len(batch)} coins)...")
                
                batch_analysis = []
                for crypto in batch:
                    analysis = self.analyze_cryptocurrency(crypto)
                    batch_analysis.append(analysis)
                    time.sleep(0.1)  # Small delay to avoid rate limits
                
                all_analysis.extend(batch_analysis)
                
                # Small delay between batches
                if i + batch_size < len(cryptocurrencies):
                    time.sleep(1)
            
            logger.info(f"✅ Successfully analyzed {len(all_analysis)} coins.")
            return all_analysis
            
        except Exception as e:
            logger.error(f"❌ Error during batch analysis: {e}")
            return []
    
    def get_top_opportunities(self, analysis_results: List[Dict], n: int = 3) -> List[Dict]:
        """Get top N trading opportunities"""
        try:
            # Filter out errors and sort by reversal score
            valid_results = [
                result for result in analysis_results 
                if 'error' not in result and result.get('reversal_score', 0) > 0
            ]
            
            sorted_results = sorted(
                valid_results,
                key=lambda x: x.get('reversal_score', 0),
                reverse=True
            )
            
            top_opportunities = sorted_results[:n]
            
            # Add detailed reasoning for each opportunity
            for i, opportunity in enumerate(top_opportunities):
                opportunity['rank'] = i + 1
                opportunity['detailed_reason'] = self.generate_detailed_reasoning(opportunity)
            
            return top_opportunities
            
        except Exception as e:
            logger.error(f"❌ Error extracting top opportunities: {e}")
            return []
    
    def generate_detailed_reasoning(self, analysis: Dict) -> str:
        """Generate detailed reasoning for cryptocurrency selection"""
        try:
            reasons = []
            
            # Price action analysis
            if analysis.get('change_24h', 0) < -5:
                reasons.append(f"انخفاض قوي {analysis['change_24h']:.2f}% خلال 24 ساعة يشير لفرصة انعكاس")
            
            if analysis.get('change_1h', 0) > 0 and analysis.get('change_24h', 0) < 0:
                reasons.append("بداية تعافي في الساعة الأخيرة بعد انخفاض")
            
            # Volume analysis
            if analysis.get('volume_change_24h', 0) > 10:
                reasons.append(f"زيادة حجم التداول {analysis['volume_change_24h']:.1f}% تؤكد الاهتمام")
            
            # Market cap strength
            rank = analysis.get('market_cap_rank', 999)
            if rank <= 10:
                reasons.append("عملة من الطبقة الأولى (Top 10) بسيولة عالية")
            elif rank <= 50:
                reasons.append("عملة راسخة في السوق مع استقرار نسبي")
            
            # Technical scores
            if analysis.get('technical_score', 0) > 70:
                reasons.append("مؤشرات تقنية قوية تدعم التوقع")
            
            # Volatility opportunity
            if analysis.get('volatility_score', 0) > 15:
                reasons.append("تقلبات عالية توفر فرص ربح أكبر")
            
            if not reasons:
                reasons.append("تحليل شامل للمؤشرات التقنية والأساسية")
            
            return " | ".join(reasons)
            
        except Exception as e:
            logger.error(f"خطأ في توليد التبرير: {e}")
            return "تحليل تقني شامل للعملة"

    def calculate_price_changes(self, historical_quotes: List, current_price: float) -> Dict:
        """Calculate price changes for custom timeframes (30m, 2h, 3h)."""
        if not historical_quotes or not current_price:
            return {
                'change_30m': 0, 'change_2h': 0, 'change_3h': 0
            }

        now = datetime.utcnow()
        changes = {}

        for timeframe_min in [30, 120, 180]: # 30m, 2h, 3h
            key = f"change_{int(timeframe_min/60)}h" if timeframe_min >= 60 else f"change_{timeframe_min}m"
            
            time_ago = now - timedelta(minutes=timeframe_min)
            
            # Find the closest quote to the target time
            closest_quote = min(historical_quotes, key=lambda q: abs(datetime.fromisoformat(q['timestamp'].replace('Z', '')) - time_ago))
            
            past_price = closest_quote['quote']['USD']['close']
            if past_price > 0:
                changes[key] = ((current_price - past_price) / past_price) * 100
            else:
                changes[key] = 0
        
        return changes

    def get_news_sentiment(self, symbol: str) -> Dict:
        """Placeholder for news sentiment analysis."""
        logger.info(f"⚡️ Fetching news sentiment for {symbol} (simulation)...")
        # In a real implementation, this would call a news API
        return {
            'score': round(random.uniform(-1, 1), 2),
            'articles_analyzed': random.randint(5, 25)
        }


# Test function
def test_analyzer():
    """Test the CoinMarketCap analyzer"""
    print("🧪 Testing CoinMarketCap Analyzer...")
    
    analyzer = CoinMarketCapAnalyzer()
    
    # Test getting top cryptocurrencies
    cryptocurrencies = analyzer.get_top_cryptocurrencies(20)
    print(f"✅ Successfully fetched {len(cryptocurrencies)} coins.")
    
    if cryptocurrencies:
        # Test analyzing a single cryptocurrency
        analysis = analyzer.analyze_cryptocurrency(cryptocurrencies[0])
        print(f"✅ Analysis for {cryptocurrencies[0]['symbol']}: Score = {analysis.get('reversal_score', 0)}")
        
        # Test market movers
        movers = analyzer.get_market_movers(cryptocurrencies, '24h')
        print(f"✅ Determining top movers: {len(movers['gainers'])} gainers, {len(movers['losers'])} losers")


if __name__ == "__main__":
    test_analyzer() 