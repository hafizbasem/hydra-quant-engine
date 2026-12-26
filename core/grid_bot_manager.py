#!/usr/bin/env python3
"""
Hydra Trading Bot - Grid Bot Manager
Version: 2025.7.15
Manages automated grid trading bots with profit/loss thresholds
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from decimal import Decimal

from .binance_client import BinanceClient
from .state_manager import StateManager
from ..utils.logger import setup_logger

logger = setup_logger(__name__)

class GridBotManager:
    """Manages multiple grid trading bots with automated controls"""
    
    def __init__(self, binance_client: BinanceClient, state_manager: StateManager):
        self.client = binance_client
        self.state_manager = state_manager
        self.active_bots = {}
        self.bot_history = []
        self.profit_threshold = 0.4  # 0.4% default profit target
        self.loss_threshold = 0.7   # 0.7% default stop loss
        self.max_active_bots = 3
        
    async def initialize(self):
        """Initialize the grid bot manager"""
        try:
            # Load saved bot states
            saved_state = await self.state_manager.get_state()
            if saved_state and 'grid_bots' in saved_state:
                self.active_bots = saved_state['grid_bots']
                logger.info(f"Loaded {len(self.active_bots)} active bots from state")
            
            # Load configuration
            if saved_state and 'bot_config' in saved_state:
                config = saved_state['bot_config']
                self.profit_threshold = config.get('profit_threshold', 0.4)
                self.loss_threshold = config.get('loss_threshold', 0.7)
                self.max_active_bots = config.get('max_active_bots', 3)
            
            return True
            
        except Exception as e:
            logger.error(f"Error initializing grid bot manager: {e}")
            return False
    
    def update_thresholds(self, profit_threshold: float, loss_threshold: float):
        """Update profit and loss thresholds"""
        self.profit_threshold = profit_threshold
        self.loss_threshold = loss_threshold
        
        # Save to state
        self.state_manager.update_state({
            'bot_config': {
                'profit_threshold': profit_threshold,
                'loss_threshold': loss_threshold,
                'max_active_bots': self.max_active_bots
            }
        })
        
        logger.info(f"Updated thresholds - Profit: {profit_threshold}%, Loss: {loss_threshold}%")
    
    async def create_grid_bot(self, config: Dict) -> Dict:
        """Create a new grid bot with the given configuration"""
        try:
            bot_id = f"bot_{config['symbol']}_{int(datetime.now().timestamp())}"
            
            # Validate configuration
            required_fields = ['symbol', 'upper_limit', 'lower_limit', 'grid_number', 'investment_amount']
            for field in required_fields:
                if field not in config:
                    raise ValueError(f"Missing required field: {field}")
            
            # Calculate grid levels
            grid_levels = self._calculate_grid_levels(
                config['upper_limit'],
                config['lower_limit'],
                config['grid_number']
            )
            
            # Get current price
            ticker = await self.client.get_ticker_price(config['symbol'])
            current_price = float(ticker['price'])
            
            # Create bot structure
            bot = {
                'id': bot_id,
                'symbol': config['symbol'],
                'status': 'active',
                'config': config,
                'grid_levels': grid_levels,
                'orders': [],
                'trades': [],
                'metrics': {
                    'initial_investment': config['investment_amount'],
                    'current_value': config['investment_amount'],
                    'realized_profit': 0,
                    'unrealized_profit': 0,
                    'total_profit_pct': 0,
                    'grid_profits': 0,
                    'entry_price': current_price,
                    'current_price': current_price,
                    'created_at': datetime.now().isoformat(),
                    'updated_at': datetime.now().isoformat()
                }
            }
            
            # Place initial orders
            orders = await self._place_grid_orders(bot)
            bot['orders'] = orders
            
            # Add to active bots
            self.active_bots[bot_id] = bot
            
            # Save state
            await self._save_state()
            
            logger.info(f"Created grid bot {bot_id} for {config['symbol']}")
            
            return bot
            
        except Exception as e:
            logger.error(f"Error creating grid bot: {e}")
            return {}
    
    def _calculate_grid_levels(self, upper_limit: float, lower_limit: float, 
                              grid_number: int) -> List[float]:
        """Calculate grid price levels"""
        levels = []
        price_range = upper_limit - lower_limit
        grid_size = price_range / (grid_number - 1)
        
        for i in range(grid_number):
            level = lower_limit + (grid_size * i)
            levels.append(round(level, 8))
        
        return levels
    
    async def _place_grid_orders(self, bot: Dict) -> List[Dict]:
        """Place grid orders for the bot"""
        orders = []
        
        try:
            # Get current price
            ticker = await self.client.get_ticker_price(bot['symbol'])
            current_price = float(ticker['price'])
            
            # Calculate order size
            investment_per_grid = bot['config']['investment_amount'] / bot['config']['grid_number']
            
            # Place buy orders below current price
            for level in bot['grid_levels']:
                if level < current_price:
                    # Place buy order
                    quantity = investment_per_grid / level
                    order = {
                        'symbol': bot['symbol'],
                        'side': 'BUY',
                        'type': 'LIMIT',
                        'price': level,
                        'quantity': round(quantity, 8),
                        'status': 'pending'
                    }
                    orders.append(order)
                    
                elif level > current_price:
                    # Place sell order (if we had inventory)
                    # For now, we'll just track the levels
                    order = {
                        'symbol': bot['symbol'],
                        'side': 'SELL',
                        'type': 'LIMIT',
                        'price': level,
                        'quantity': 0,  # Will be calculated based on filled buys
                        'status': 'waiting'
                    }
                    orders.append(order)
            
            return orders
            
        except Exception as e:
            logger.error(f"Error placing grid orders: {e}")
            return []
    
    async def monitor_bots(self):
        """Monitor all active bots and check profit/loss thresholds"""
        try:
            for bot_id, bot in list(self.active_bots.items()):
                if bot['status'] != 'active':
                    continue
                
                # Update current metrics
                await self._update_bot_metrics(bot)
                
                # Check profit threshold
                if bot['metrics']['total_profit_pct'] >= self.profit_threshold:
                    logger.info(f"Bot {bot_id} reached profit target: {bot['metrics']['total_profit_pct']}%")
                    await self.stop_bot(bot_id, reason='profit_target')
                    continue
                
                # Check loss threshold
                if bot['metrics']['total_profit_pct'] <= -self.loss_threshold:
                    logger.warning(f"Bot {bot_id} reached stop loss: {bot['metrics']['total_profit_pct']}%")
                    await self.stop_bot(bot_id, reason='stop_loss')
                    continue
                
                # Update grid orders if needed
                await self._update_grid_orders(bot)
            
        except Exception as e:
            logger.error(f"Error monitoring bots: {e}")
    
    async def _update_bot_metrics(self, bot: Dict):
        """Update bot performance metrics"""
        try:
            # Get current price
            ticker = await self.client.get_ticker_price(bot['symbol'])
            current_price = float(ticker['price'])
            bot['metrics']['current_price'] = current_price
            
            # Calculate total value (simplified for example)
            # In production, this would account for actual positions
            initial_investment = bot['metrics']['initial_investment']
            price_change_pct = ((current_price - bot['metrics']['entry_price']) / 
                               bot['metrics']['entry_price']) * 100
            
            # Simulate grid profits (in production, this would be from actual trades)
            grid_profits = len(bot['trades']) * bot['config'].get('profit_per_grid', 0.1)
            
            # Calculate total profit
            total_profit_pct = grid_profits + (price_change_pct * 0.5)  # Assuming 50% position
            
            bot['metrics']['grid_profits'] = grid_profits
            bot['metrics']['total_profit_pct'] = round(total_profit_pct, 3)
            bot['metrics']['current_value'] = initial_investment * (1 + total_profit_pct / 100)
            bot['metrics']['updated_at'] = datetime.now().isoformat()
            
        except Exception as e:
            logger.error(f"Error updating bot metrics: {e}")
    
    async def _update_grid_orders(self, bot: Dict):
        """Update grid orders based on market movement"""
        # This would implement logic to:
        # 1. Check filled orders
        # 2. Place new grid orders
        # 3. Adjust grid if price moves outside range
        pass
    
    async def stop_bot(self, bot_id: str, reason: str = 'manual'):
        """Stop a grid bot and close all positions"""
        try:
            if bot_id not in self.active_bots:
                logger.warning(f"Bot {bot_id} not found")
                return False
            
            bot = self.active_bots[bot_id]
            bot['status'] = 'stopped'
            bot['metrics']['stopped_at'] = datetime.now().isoformat()
            bot['metrics']['stop_reason'] = reason
            
            # Cancel all pending orders
            for order in bot['orders']:
                if order['status'] == 'pending':
                    order['status'] = 'cancelled'
            
            # Move to history
            self.bot_history.append(bot)
            del self.active_bots[bot_id]
            
            # Save state
            await self._save_state()
            
            logger.info(f"Stopped bot {bot_id} - Reason: {reason}, Profit: {bot['metrics']['total_profit_pct']}%")
            
            return True
            
        except Exception as e:
            logger.error(f"Error stopping bot: {e}")
            return False
    
    async def get_bot_status(self, bot_id: str) -> Optional[Dict]:
        """Get status of a specific bot"""
        if bot_id in self.active_bots:
            return self.active_bots[bot_id]
        
        # Check history
        for bot in self.bot_history:
            if bot['id'] == bot_id:
                return bot
        
        return None
    
    def get_active_bots(self) -> List[Dict]:
        """Get all active bots"""
        return list(self.active_bots.values())
    
    def get_bot_history(self, limit: int = 50) -> List[Dict]:
        """Get bot history"""
        return self.bot_history[-limit:]
    
    def get_performance_summary(self) -> Dict:
        """Get overall performance summary"""
        total_bots = len(self.active_bots) + len(self.bot_history)
        active_bots = len(self.active_bots)
        
        total_profit = 0
        winning_bots = 0
        losing_bots = 0
        
        # Calculate from active bots
        for bot in self.active_bots.values():
            profit_pct = bot['metrics']['total_profit_pct']
            total_profit += profit_pct
            if profit_pct > 0:
                winning_bots += 1
            elif profit_pct < 0:
                losing_bots += 1
        
        # Calculate from history
        for bot in self.bot_history:
            profit_pct = bot['metrics']['total_profit_pct']
            total_profit += profit_pct
            if profit_pct > 0:
                winning_bots += 1
            elif profit_pct < 0:
                losing_bots += 1
        
        avg_profit = total_profit / total_bots if total_bots > 0 else 0
        win_rate = (winning_bots / total_bots * 100) if total_bots > 0 else 0
        
        return {
            'total_bots': total_bots,
            'active_bots': active_bots,
            'completed_bots': len(self.bot_history),
            'total_profit_pct': round(total_profit, 2),
            'average_profit_pct': round(avg_profit, 2),
            'winning_bots': winning_bots,
            'losing_bots': losing_bots,
            'win_rate': round(win_rate, 1),
            'current_investment': sum(bot['metrics']['current_value'] for bot in self.active_bots.values())
        }
    
    async def _save_state(self):
        """Save current state"""
        state = {
            'grid_bots': self.active_bots,
            'bot_history': self.bot_history[-100:],  # Keep last 100
            'bot_config': {
                'profit_threshold': self.profit_threshold,
                'loss_threshold': self.loss_threshold,
                'max_active_bots': self.max_active_bots
            }
        }
        await self.state_manager.update_state(state) 