#!/usr/bin/env python3
"""
Hydra Trading Bot - Cryptocurrency Market Analyzer
Version: 2025.7.15
Analyzes 50+ cryptocurrencies for optimal grid trading opportunities
"""

import asyncio
import json
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import aiohttp
import pandas as pd
from decimal import Decimal
import numpy as np

from ..core.binance_client import BinanceClient
from ..utils.logger import setup_logger

logger = setup_logger(__name__)

class CryptoAnalyzer:
    """Advanced cryptocurrency market analyzer for grid trading opportunities"""
    
    def __init__(self, binance_client: BinanceClient):
        self.client = binance_client
        self.market_data = {}
        self.analyzed_coins = []
        self.top_50_coins = []
        self.price_history = {}
        
    async def fetch_top_50_coins(self) -> List[str]:
        """Fetch top 50 tradable coins on Binance by volume"""
        try:
            # Get 24hr ticker data for all symbols
            tickers = await self.client.get_24hr_ticker()
            
            # Filter USDT pairs and sort by volume
            usdt_pairs = [
                ticker for ticker in tickers 
                if ticker['symbol'].endswith('USDT') and 
                float(ticker['quoteVolume']) > 1000000  # Min $1M volume
            ]
            
            # Sort by volume and get top 50
            sorted_pairs = sorted(
                usdt_pairs, 
                key=lambda x: float(x['quoteVolume']), 
                reverse=True
            )[:50]
            
            self.top_50_coins = [pair['symbol'] for pair in sorted_pairs]
            logger.info(f"Fetched top 50 coins: {len(self.top_50_coins)} symbols")
            
            return self.top_50_coins
            
        except Exception as e:
            logger.error(f"Error fetching top coins: {e}")
            return []
    
    async def get_historical_prices(self, symbol: str, intervals: List[str]) -> Dict:
        """Get historical price data for multiple intervals"""
        historical_data = {}
        
        try:
            for interval in intervals:
                klines = await self.client.get_klines(
                    symbol=symbol,
                    interval=interval,
                    limit=100
                )
                
                if klines:
                    df = pd.DataFrame(klines, columns=[
                        'timestamp', 'open', 'high', 'low', 'close', 
                        'volume', 'close_time', 'quote_volume', 'trades',
                        'taker_buy_base', 'taker_buy_quote', 'ignored'
                    ])
                    
                    # Convert to numeric
                    for col in ['open', 'high', 'low', 'close', 'volume']:
                        df[col] = pd.to_numeric(df[col])
                    
                    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
                    historical_data[interval] = df
            
            return historical_data
            
        except Exception as e:
            logger.error(f"Error fetching historical data for {symbol}: {e}")
            return {}
    
    async def calculate_technical_indicators(self, df: pd.DataFrame) -> Dict:
        """Calculate technical indicators for analysis"""
        indicators = {}
        
        try:
            # RSI
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            indicators['rsi'] = 100 - (100 / (1 + rs)).iloc[-1]
            
            # MACD
            exp1 = df['close'].ewm(span=12, adjust=False).mean()
            exp2 = df['close'].ewm(span=26, adjust=False).mean()
            macd = exp1 - exp2
            signal = macd.ewm(span=9, adjust=False).mean()
            indicators['macd'] = macd.iloc[-1]
            indicators['macd_signal'] = signal.iloc[-1]
            indicators['macd_histogram'] = (macd - signal).iloc[-1]
            
            # Bollinger Bands
            sma = df['close'].rolling(window=20).mean()
            std = df['close'].rolling(window=20).std()
            indicators['bb_upper'] = (sma + 2 * std).iloc[-1]
            indicators['bb_lower'] = (sma - 2 * std).iloc[-1]
            indicators['bb_middle'] = sma.iloc[-1]
            
            # Volume indicators
            indicators['volume_sma'] = df['volume'].rolling(window=20).mean().iloc[-1]
            indicators['volume_ratio'] = df['volume'].iloc[-1] / indicators['volume_sma']
            
            # Support and Resistance
            indicators['support'] = df['low'].rolling(window=20).min().iloc[-1]
            indicators['resistance'] = df['high'].rolling(window=20).max().iloc[-1]
            
            return indicators
            
        except Exception as e:
            logger.error(f"Error calculating indicators: {e}")
            return {}
    
    async def analyze_price_action(self, symbol: str) -> Dict:
        """Analyze price action for a specific symbol"""
        try:
            # Get current price
            ticker = await self.client.get_ticker_price(symbol)
            current_price = float(ticker['price'])
            
            # Get historical data
            intervals = ['1m', '5m', '15m', '1h', '4h']
            historical = await self.get_historical_prices(symbol, intervals)
            
            if not historical:
                return {}
            
            # Calculate metrics for different timeframes
            analysis = {
                'symbol': symbol,
                'current_price': current_price,
                'timestamp': datetime.now().isoformat(),
                'timeframes': {}
            }
            
            # Analyze each timeframe
            for interval, df in historical.items():
                if df.empty:
                    continue
                
                # Get price metrics
                high_1h = df['high'].tail(60).max() if interval == '1m' else None
                low_1h = df['low'].tail(60).min() if interval == '1m' else None
                high_3h = df['high'].tail(36).max() if interval == '5m' else None
                low_3h = df['low'].tail(36).min() if interval == '5m' else None
                high_24h = df['high'].tail(24).max() if interval == '1h' else None
                low_24h = df['low'].tail(24).min() if interval == '1h' else None
                
                # Technical indicators
                indicators = await self.calculate_technical_indicators(df)
                
                # Trend detection
                sma_short = df['close'].rolling(window=10).mean().iloc[-1]
                sma_long = df['close'].rolling(window=30).mean().iloc[-1]
                trend = 'bullish' if sma_short > sma_long else 'bearish'
                
                # Momentum
                momentum = (df['close'].iloc[-1] - df['close'].iloc[-10]) / df['close'].iloc[-10] * 100
                
                analysis['timeframes'][interval] = {
                    'high_1h': high_1h,
                    'low_1h': low_1h,
                    'high_3h': high_3h,
                    'low_3h': low_3h,
                    'high_24h': high_24h,
                    'low_24h': low_24h,
                    'indicators': indicators,
                    'trend': trend,
                    'momentum': momentum,
                    'volume_trend': 'increasing' if indicators.get('volume_ratio', 0) > 1.2 else 'decreasing'
                }
            
            # Determine if coin is bottoming out
            analysis['reversal_signals'] = self.detect_reversal_signals(analysis)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing {symbol}: {e}")
            return {}
    
    def detect_reversal_signals(self, analysis: Dict) -> Dict:
        """Detect potential reversal signals"""
        signals = {
            'strength': 0,
            'indicators': []
        }
        
        try:
            # Check RSI oversold
            for tf, data in analysis['timeframes'].items():
                if data.get('indicators', {}).get('rsi', 0) < 30:
                    signals['indicators'].append(f'RSI oversold on {tf}')
                    signals['strength'] += 2
            
            # Check MACD bullish crossover
            for tf, data in analysis['timeframes'].items():
                macd = data.get('indicators', {}).get('macd', 0)
                signal = data.get('indicators', {}).get('macd_signal', 0)
                if macd > signal and data.get('indicators', {}).get('macd_histogram', 0) > 0:
                    signals['indicators'].append(f'MACD bullish crossover on {tf}')
                    signals['strength'] += 3
            
            # Check price at support
            current_price = analysis['current_price']
            for tf, data in analysis['timeframes'].items():
                support = data.get('indicators', {}).get('support', 0)
                if support and abs(current_price - support) / support < 0.02:  # Within 2% of support
                    signals['indicators'].append(f'Price near support on {tf}')
                    signals['strength'] += 2
            
            # Check volume spike
            for tf, data in analysis['timeframes'].items():
                if data.get('indicators', {}).get('volume_ratio', 0) > 2:
                    signals['indicators'].append(f'Volume spike on {tf}')
                    signals['strength'] += 1
            
            # Check momentum shift
            for tf, data in analysis['timeframes'].items():
                if data.get('momentum', 0) > 0 and data.get('trend') == 'bearish':
                    signals['indicators'].append(f'Positive momentum in downtrend on {tf}')
                    signals['strength'] += 2
            
            return signals
            
        except Exception as e:
            logger.error(f"Error detecting reversal signals: {e}")
            return signals
    
    async def analyze_all_coins(self) -> List[Dict]:
        """Analyze all top 50 coins"""
        if not self.top_50_coins:
            await self.fetch_top_50_coins()
        
        analyzed_results = []
        
        # Analyze coins in batches to avoid rate limits
        batch_size = 5
        for i in range(0, len(self.top_50_coins), batch_size):
            batch = self.top_50_coins[i:i + batch_size]
            
            tasks = [self.analyze_price_action(symbol) for symbol in batch]
            results = await asyncio.gather(*tasks)
            
            for result in results:
                if result and result.get('reversal_signals', {}).get('strength', 0) > 0:
                    analyzed_results.append(result)
            
            # Small delay between batches
            await asyncio.sleep(0.5)
        
        # Sort by reversal signal strength
        analyzed_results.sort(
            key=lambda x: x.get('reversal_signals', {}).get('strength', 0), 
            reverse=True
        )
        
        self.analyzed_coins = analyzed_results
        logger.info(f"Analyzed {len(analyzed_results)} coins with reversal signals")
        
        return analyzed_results
    
    async def get_top_movers(self, timeframe: str = '1h') -> Dict[str, List]:
        """Get top gainers and losers for specified timeframe"""
        try:
            movers = {
                'gainers': [],
                'losers': []
            }
            
            # Get price changes for all symbols
            tickers = await self.client.get_24hr_ticker()
            
            for ticker in tickers:
                if not ticker['symbol'].endswith('USDT'):
                    continue
                
                symbol = ticker['symbol']
                current_price = float(ticker['lastPrice'])
                
                # Calculate price change based on timeframe
                if timeframe == '30m':
                    # Get 30m klines
                    klines = await self.client.get_klines(
                        symbol=symbol,
                        interval='1m',
                        limit=30
                    )
                    if klines and len(klines) >= 30:
                        price_30m_ago = float(klines[0][1])  # Open price 30m ago
                        change_pct = ((current_price - price_30m_ago) / price_30m_ago) * 100
                    else:
                        continue
                        
                elif timeframe == '1h':
                    # Get 1h klines
                    klines = await self.client.get_klines(
                        symbol=symbol,
                        interval='1m',
                        limit=60
                    )
                    if klines and len(klines) >= 60:
                        price_1h_ago = float(klines[0][1])  # Open price 1h ago
                        change_pct = ((current_price - price_1h_ago) / price_1h_ago) * 100
                    else:
                        continue
                else:
                    # Default to 24h change
                    change_pct = float(ticker['priceChangePercent'])
                
                mover_data = {
                    'symbol': symbol,
                    'price': current_price,
                    'change_pct': change_pct,
                    'volume': float(ticker['quoteVolume'])
                }
                
                if change_pct > 0:
                    movers['gainers'].append(mover_data)
                else:
                    movers['losers'].append(mover_data)
            
            # Sort and get top 10
            movers['gainers'].sort(key=lambda x: x['change_pct'], reverse=True)
            movers['losers'].sort(key=lambda x: x['change_pct'])
            
            movers['gainers'] = movers['gainers'][:10]
            movers['losers'] = movers['losers'][:10]
            
            return movers
            
        except Exception as e:
            logger.error(f"Error getting top movers: {e}")
            return {'gainers': [], 'losers': []} 