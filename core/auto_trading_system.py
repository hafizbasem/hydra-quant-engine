#!/usr/bin/env python3
"""
Hydra Trading Bot - Auto Trading System
Version: 2025.7.15
Orchestrates the entire automated trading workflow
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import traceback

from .crypto_analyzer import CryptoAnalyzer
from .grok_ai_analyzer import GrokAIAnalyzer
from .grid_bot_manager import GridBotManager
from .binance_client import BinanceClient
from .gemini_client import AIClient
from .state_manager import StateManager
from ..utils.logger import setup_logger

logger = setup_logger(__name__)

class AutoTradingSystem:
    """Main orchestrator for the automated cryptocurrency trading system"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.running = False
        self.analysis_interval = 300  # 5 minutes default
        self.last_analysis = None
        
        # --- TRADING DISABLED ---
        self.trading_enabled = False
        # --- TRADING DISABLED ---

        # Initialize components
        self.binance_client = None
        self.ai_client = None
        self.crypto_analyzer = None
        self.ai_analyzer = None
        self.bot_manager = None
        self.state_manager = None
        
    async def initialize(self):
        """Initialize all components"""
        try:
            logger.info("Initializing Auto Trading System...")
            
            # Initialize Binance client
            self.binance_client = BinanceClient(
                api_key=self.config.get('binance_api_key'),
                api_secret=self.config.get('binance_api_secret'),
                testnet=self.config.get('use_testnet', True)
            )
            await self.binance_client.initialize()
            
            # Initialize AI client (Grok 4)
            self.ai_client = AIClient(
                api_key=self.config.get('grok_api_key'),
                provider='xai'  # X.AI for Grok
            )
            
            # Initialize state manager
            self.state_manager = StateManager()
            
            # Initialize analyzers
            self.crypto_analyzer = CryptoAnalyzer(self.binance_client)
            self.ai_analyzer = GrokAIAnalyzer(self.ai_client)
            
            # Initialize bot manager
            self.bot_manager = GridBotManager(self.binance_client, self.state_manager)
            await self.bot_manager.initialize()
            
            logger.info("Auto Trading System initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error initializing Auto Trading System: {e}")
            return False
    
    async def start(self):
        """Start the automated trading system"""
        if self.running:
            logger.warning("Auto Trading System is already running")
            return
        
        if not self.trading_enabled:
            logger.warning("TRADING IS DISABLED. The system will run in analysis-only mode.")
            return

        self.running = True
        logger.info("Starting Auto Trading System...")
        
        # Start monitoring tasks
        asyncio.create_task(self._market_analysis_loop())
        asyncio.create_task(self._bot_monitoring_loop())
        asyncio.create_task(self._performance_tracking_loop())
        
        logger.info("Auto Trading System started")
    
    async def stop(self):
        """Stop the automated trading system"""
        logger.info("Stopping Auto Trading System...")
        self.running = False
        
        if self.trading_enabled:
            # Stop all active bots
            active_bots = self.bot_manager.get_active_bots()
            for bot in active_bots:
                await self.bot_manager.stop_bot(bot['id'], reason='system_shutdown')
        
        logger.info("Auto Trading System stopped")
    
    async def _market_analysis_loop(self):
        """Main loop for market analysis and bot creation"""
        while self.running:
            try:
                # Analysis part will always run
                if self._should_run_analysis():
                    await self.run_market_analysis()
                
                # Wait before next iteration
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Error in market analysis loop: {e}")
                await asyncio.sleep(60)
    
    async def _bot_monitoring_loop(self):
        """Monitor active bots for profit/loss thresholds"""
        if not self.trading_enabled:
            return # Do not run if trading is disabled

        while self.running:
            try:
                # Monitor all active bots
                await self.bot_manager.monitor_bots()
                
                # Check if we need to create new bots
                active_bots = self.bot_manager.get_active_bots()
                if len(active_bots) < self.bot_manager.max_active_bots:
                    # Find replacement bots
                    await self._find_replacement_bots()
                
                # Wait before next check
                await asyncio.sleep(30)  # Check every 30 seconds
                
            except Exception as e:
                logger.error(f"Error in bot monitoring loop: {e}")
                await asyncio.sleep(30)
    
    async def _performance_tracking_loop(self):
        """Track and log performance metrics"""
        if not self.trading_enabled:
            return # Do not run if trading is disabled
            
        while self.running:
            try:
                # Get performance summary
                performance = self.bot_manager.get_performance_summary()
                
                # Log performance
                logger.info(f"Performance Update - Active: {performance['active_bots']}, "
                          f"Win Rate: {performance['win_rate']}%, "
                          f"Avg Profit: {performance['average_profit_pct']}%")
                
                # Save to state
                await self.state_manager.update_state({
                    'performance_metrics': performance,
                    'last_update': datetime.now().isoformat()
                })
                
                # Wait before next update
                await asyncio.sleep(300)  # Update every 5 minutes
                
            except Exception as e:
                logger.error(f"Error in performance tracking: {e}")
                await asyncio.sleep(300)
    
    def _should_run_analysis(self) -> bool:
        """Check if it's time to run market analysis"""
        if not self.last_analysis:
            return True
        
        time_since_analysis = datetime.now() - self.last_analysis
        return time_since_analysis.total_seconds() >= self.analysis_interval
    
    async def run_market_analysis(self) -> Dict:
        """Run comprehensive market analysis"""
        try:
            logger.info("Starting comprehensive market analysis...")
            
            # Step 1: Fetch and analyze top 50 coins
            analyzed_coins = await self.crypto_analyzer.analyze_all_coins()
            
            if not analyzed_coins:
                logger.warning("No coins found with reversal signals")
                return {}
            
            logger.info(f"Found {len(analyzed_coins)} coins with reversal signals")
            
            # Step 2: Get AI recommendations
            ai_analysis = await self.ai_analyzer.analyze_market(analyzed_coins)
            
            if not ai_analysis or not ai_analysis.get('recommendations'):
                logger.warning("No AI recommendations received")
                return {}
            
            # --- TRADING DISABLED ---
            if not self.trading_enabled:
                logger.info("Trading is disabled. Skipping bot creation.")
                self.last_analysis = datetime.now()
                return ai_analysis # Return analysis without trading
            # --- TRADING DISABLED ---

            # Step 3: Create bots for top recommendations
            recommendations = ai_analysis['recommendations']
            created_bots = []
            
            for i, recommendation in enumerate(recommendations[:3]):
                # Check if we have space for more bots
                if len(self.bot_manager.get_active_bots()) >= self.bot_manager.max_active_bots:
                    logger.info("Maximum active bots reached")
                    break
                
                # Create bot from recommendation
                bot = await self._create_bot_from_recommendation(recommendation)
                if bot:
                    created_bots.append(bot)
            
            # Update last analysis time
            self.last_analysis = datetime.now()
            
            # Return analysis results
            return {
                'timestamp': datetime.now().isoformat(),
                'analyzed_coins': len(analyzed_coins),
                'ai_recommendations': len(recommendations),
                'created_bots': len(created_bots),
                'recommendations': recommendations,
                'bots': created_bots
            }
            
        except Exception as e:
            logger.error(f"Error in market analysis: {e}")
            logger.error(traceback.format_exc())
            return {}
    
    async def _create_bot_from_recommendation(self, recommendation: Dict) -> Optional[Dict]:
        """Create a grid bot from AI recommendation"""
        try:
            symbol = recommendation.get('symbol')
            if not symbol:
                logger.error("No symbol in recommendation")
                return None
            
            # Get grid configuration
            grid_config = recommendation.get('grid_config', {})
            
            # If AI didn't provide complete config, generate it
            if not all(k in grid_config for k in ['upper_limit', 'lower_limit', 'grid_number']):
                # Get current price and generate config
                ticker = await self.binance_client.get_ticker_price(symbol)
                current_price = float(ticker['price'])
                
                # Analyze the coin for volatility
                analysis = await self.crypto_analyzer.analyze_price_action(symbol)
                volatility = 2.0  # Default medium volatility
                trend = 'neutral'
                
                if analysis and 'timeframes' in analysis:
                    # Calculate volatility from 1h data
                    if '1h' in analysis['timeframes']:
                        momentum = abs(analysis['timeframes']['1h'].get('momentum', 0))
                        volatility = min(momentum, 5.0)  # Cap at 5%
                        trend = analysis['timeframes']['1h'].get('trend', 'neutral')
                
                # Generate optimized config
                grid_config = await self.ai_analyzer.generate_grid_bot_config(
                    symbol, current_price, volatility, trend
                )
            
            # Add investment amount if not specified
            if 'investment_amount' not in grid_config:
                grid_config['investment_amount'] = 1000  # Default $1000
            
            # Create the bot
            bot = await self.bot_manager.create_grid_bot(grid_config)
            
            if bot:
                logger.info(f"Created grid bot for {symbol}")
                return bot
            else:
                logger.error(f"Failed to create bot for {symbol}")
                return None
                
        except Exception as e:
            logger.error(f"Error creating bot from recommendation: {e}")
            return None
    
    async def _find_replacement_bots(self):
        """Find and create replacement bots when slots are available"""
        try:
            active_count = len(self.bot_manager.get_active_bots())
            available_slots = self.bot_manager.max_active_bots - active_count
            
            if available_slots <= 0:
                return
            
            logger.info(f"Finding {available_slots} replacement bots...")
            
            # Get latest recommendations
            recommendations = self.ai_analyzer.get_latest_recommendations()
            
            if not recommendations:
                # Run new analysis if no recent recommendations
                await self.run_market_analysis()
                return
            
            # Try to create bots from existing recommendations
            created = 0
            for recommendation in recommendations:
                if created >= available_slots:
                    break
                
                # Check if we already have a bot for this symbol
                symbol = recommendation.get('symbol')
                existing = any(bot['symbol'] == symbol for bot in self.bot_manager.get_active_bots())
                
                if not existing:
                    bot = await self._create_bot_from_recommendation(recommendation)
                    if bot:
                        created += 1
            
            if created < available_slots:
                # Need more recommendations - run new analysis
                await self.run_market_analysis()
                
        except Exception as e:
            logger.error(f"Error finding replacement bots: {e}")
    
    async def get_market_movers(self) -> Dict:
        """Get top gainers and losers"""
        try:
            movers_1h = await self.crypto_analyzer.get_top_movers('1h')
            movers_30m = await self.crypto_analyzer.get_top_movers('30m')
            
            return {
                'gainers_1h': movers_1h.get('gainers', []),
                'losers_1h': movers_1h.get('losers', []),
                'gainers_30m': movers_30m.get('gainers', []),
                'losers_30m': movers_30m.get('losers', []),
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting market movers: {e}")
            return {}
    
    def get_system_status(self) -> Dict:
        """Get current system status"""
        return {
            'running': self.running,
            'last_analysis': self.last_analysis.isoformat() if self.last_analysis else None,
            'active_bots': len(self.bot_manager.get_active_bots()) if self.bot_manager else 0,
            'performance': self.bot_manager.get_performance_summary() if self.bot_manager else {},
            'config': {
                'profit_threshold': self.bot_manager.profit_threshold if self.bot_manager else 0,
                'loss_threshold': self.bot_manager.loss_threshold if self.bot_manager else 0,
                'max_active_bots': self.bot_manager.max_active_bots if self.bot_manager else 0
            }
        }
    
    def update_config(self, profit_threshold: float = None, loss_threshold: float = None,
                     analysis_interval: int = None):
        """Update system configuration"""
        if profit_threshold is not None and loss_threshold is not None:
            self.bot_manager.update_thresholds(profit_threshold, loss_threshold)
        
        if analysis_interval is not None:
            self.analysis_interval = analysis_interval
            logger.info(f"Updated analysis interval to {analysis_interval} seconds") 