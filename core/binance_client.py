"""
Modern Binance Trading Client - UPDATED 2024
============================================
Enhanced Binance client with latest API features, WebSocket optimization, and advanced grid trading
"""

import asyncio
import time
import json
import logging
from typing import Dict, List, Any, Optional, Tuple, Union
from decimal import Decimal, ROUND_DOWN
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import pandas as pd
import numpy as np

# Modern Binance libraries
from binance import AsyncClient, BinanceSocketManager
from binance.exceptions import BinanceAPIException, BinanceOrderException
from binance.enums import *

# Advanced WebSocket handling
try:
    from unicorn_binance_websocket_api import BinanceWebSocketApiManager
    UNICORN_AVAILABLE = True
except ImportError:
    UNICORN_AVAILABLE = False

# Technical analysis
try:
    import talib
    TALIB_AVAILABLE = True
except ImportError:
    TALIB_AVAILABLE = False

from config import config
from utils.logger import setup_logger, log_trade_summary


class OrderSide(Enum):
    """Order sides"""
    BUY = "BUY"
    SELL = "SELL"


class OrderType(Enum):
    """Order types"""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LOSS = "STOP_LOSS"
    STOP_LOSS_LIMIT = "STOP_LOSS_LIMIT"
    TAKE_PROFIT = "TAKE_PROFIT"
    TAKE_PROFIT_LIMIT = "TAKE_PROFIT_LIMIT"


class GridStrategy(Enum):
    """Grid trading strategies"""
    CLASSIC = "classic"
    FIBONACCI = "fibonacci"
    ADAPTIVE = "adaptive"
    DYNAMIC = "dynamic"


@dataclass
class TradingPair:
    """Trading pair information"""
    symbol: str
    base_asset: str
    quote_asset: str
    min_qty: Decimal
    max_qty: Decimal
    step_size: Decimal
    tick_size: Decimal
    min_notional: Decimal
    
    @classmethod
    def from_exchange_info(cls, symbol_info: Dict[str, Any]) -> 'TradingPair':
        """Create from Binance exchange info"""
        filters = {f['filterType']: f for f in symbol_info['filters']}
        
        return cls(
            symbol=symbol_info['symbol'],
            base_asset=symbol_info['baseAsset'],
            quote_asset=symbol_info['quoteAsset'],
            min_qty=Decimal(filters['LOT_SIZE']['minQty']),
            max_qty=Decimal(filters['LOT_SIZE']['maxQty']),
            step_size=Decimal(filters['LOT_SIZE']['stepSize']),
            tick_size=Decimal(filters['PRICE_FILTER']['tickSize']),
            min_notional=Decimal(filters['NOTIONAL']['minNotional'])
        )


@dataclass
class GridBotConfig:
    """Advanced grid bot configuration"""
    symbol: str
    investment_amount: Decimal
    grid_count: int = 10
    strategy: GridStrategy = GridStrategy.ADAPTIVE
    upper_limit: Optional[Decimal] = None
    lower_limit: Optional[Decimal] = None
    profit_per_grid: Decimal = Decimal('0.005')  # 0.5%
    stop_loss_percentage: Optional[Decimal] = None
    take_profit_percentage: Optional[Decimal] = None
    auto_adjust_range: bool = True
    use_trailing_stop: bool = False
    max_position_size: Optional[Decimal] = None
    risk_management: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Order:
    """Order information"""
    id: str
    symbol: str
    side: OrderSide
    type: OrderType
    quantity: Decimal
    price: Decimal
    status: str
    timestamp: datetime
    filled_qty: Decimal = Decimal('0')
    filled_price: Decimal = Decimal('0')
    commission: Decimal = Decimal('0')
    
    @property
    def is_filled(self) -> bool:
        return self.status == 'FILLED'
    
    @property
    def is_partially_filled(self) -> bool:
        return self.status == 'PARTIALLY_FILLED'


class ModernBinanceGridBot:
    """Advanced Grid Trading Bot with modern features"""
    
    def __init__(self, client: 'ModernBinanceClient', config: GridBotConfig):
        self.client = client
        self.config = config
        self.logger = setup_logger(f"GridBot.{config.symbol}")
        
        # Bot state
        self.bot_id = f"{config.symbol}_{int(time.time())}"
        self.active = False
        self.start_time = None
        self.grid_orders: List[Order] = []
        self.completed_trades: List[Dict[str, Any]] = []
        self.total_profit = Decimal('0')
        self.current_price = Decimal('0')
        
        # Grid levels
        self.grid_levels: List[Decimal] = []
        self.buy_orders: Dict[str, Order] = {}
        self.sell_orders: Dict[str, Order] = {}
        
        # Performance tracking
        self.metrics = {
            'total_trades': 0,
            'winning_trades': 0,
            'total_volume': Decimal('0'),
            'max_drawdown': Decimal('0'),
            'sharpe_ratio': 0.0,
            'profit_factor': 0.0
        }

    async def initialize(self) -> bool:
        """Initialize the grid bot"""
        try:
            self.logger.info(f"🤖 Initializing grid bot for {self.config.symbol}")
            
            # Get trading pair info
            self.trading_pair = await self.client.get_trading_pair_info(self.config.symbol)
            
            # Get current price
            self.current_price = await self.client.get_current_price(self.config.symbol)
            
            # Calculate grid range if not provided
            if not self.config.upper_limit or not self.config.lower_limit:
                await self._calculate_dynamic_range()
            
            # Calculate grid levels
            self._calculate_grid_levels()
            
            # Validate configuration
            if not self._validate_config():
                return False
            
            self.logger.info(f"✅ Grid bot initialized: {len(self.grid_levels)} levels")
            self.logger.info(f"💰 Investment: {self.config.investment_amount} {self.trading_pair.quote_asset}")
            self.logger.info(f"📊 Range: {self.config.lower_limit} - {self.config.upper_limit}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Failed to initialize grid bot: {e}")
            return False

    async def start(self) -> bool:
        """Start the grid bot"""
        try:
            if not await self.initialize():
                return False
            
            self.active = True
            self.start_time = datetime.now()
            
            # Place initial grid orders
            await self._place_initial_grid_orders()
            
            # Start monitoring
            asyncio.create_task(self._monitor_orders())
            
            self.logger.info(f"🚀 Grid bot started for {self.config.symbol}")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Failed to start grid bot: {e}")
            return False

    async def stop(self):
        """Stop the grid bot"""
        try:
            self.active = False
            
            # Cancel all open orders
            await self._cancel_all_orders()
            
            # Calculate final metrics
            await self._calculate_final_metrics()
            
            self.logger.info(f"🛑 Grid bot stopped for {self.config.symbol}")
            self.logger.info(f"💰 Total profit: {self.total_profit}")
            
        except Exception as e:
            self.logger.error(f"❌ Error stopping grid bot: {e}")

    async def _calculate_dynamic_range(self):
        """Calculate dynamic grid range based on volatility"""
        try:
            # Get historical data for volatility calculation
            klines = await self.client.get_klines(
                symbol=self.config.symbol,
                interval='1h',
                limit=168  # 7 days
            )
            
            prices = [Decimal(k[4]) for k in klines]  # Close prices
            
            # Calculate ATR-based range
            if TALIB_AVAILABLE:
                highs = np.array([float(k[2]) for k in klines])
                lows = np.array([float(k[3]) for k in klines])
                closes = np.array([float(k[4]) for k in klines])
                
                atr = talib.ATR(highs, lows, closes, timeperiod=14)[-1]
                volatility_factor = Decimal(str(atr)) / self.current_price
            else:
                # Simple volatility calculation
                returns = [prices[i] / prices[i-1] - 1 for i in range(1, len(prices))]
                volatility = Decimal(str(np.std(returns))) * Decimal('2.5')
                volatility_factor = volatility
            
            # Set range based on volatility
            range_factor = max(volatility_factor * 3, Decimal('0.1'))  # Minimum 10% range
            
            if not self.config.upper_limit:
                self.config.upper_limit = self.current_price * (1 + range_factor)
            
            if not self.config.lower_limit:
                self.config.lower_limit = self.current_price * (1 - range_factor)
            
            self.logger.info(f"📊 Dynamic range calculated: {self.config.lower_limit:.6f} - {self.config.upper_limit:.6f}")
            
        except Exception as e:
            self.logger.warning(f"⚠️ Failed to calculate dynamic range: {e}")
            # Fallback to simple percentage range
            self.config.upper_limit = self.current_price * Decimal('1.1')  # +10%
            self.config.lower_limit = self.current_price * Decimal('0.9')  # -10%

    def _calculate_grid_levels(self):
        """Calculate grid levels based on strategy"""
        if self.config.strategy == GridStrategy.CLASSIC:
            self._calculate_classic_grid()
        elif self.config.strategy == GridStrategy.FIBONACCI:
            self._calculate_fibonacci_grid()
        elif self.config.strategy == GridStrategy.ADAPTIVE:
            self._calculate_adaptive_grid()
        elif self.config.strategy == GridStrategy.DYNAMIC:
            self._calculate_dynamic_grid()

    def _calculate_classic_grid(self):
        """Calculate classic linear grid levels"""
        step = (self.config.upper_limit - self.config.lower_limit) / (self.config.grid_count - 1)
        
        self.grid_levels = [
            self.config.lower_limit + (step * i) 
            for i in range(self.config.grid_count)
        ]

    def _calculate_fibonacci_grid(self):
        """Calculate Fibonacci-based grid levels"""
        fib_ratios = [0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0]
        
        # Extend or interpolate ratios to match grid count
        if len(fib_ratios) < self.config.grid_count:
            # Interpolate additional levels
            for i in range(len(fib_ratios), self.config.grid_count):
                ratio = i / (self.config.grid_count - 1)
                fib_ratios.append(ratio)
        
        range_size = self.config.upper_limit - self.config.lower_limit
        
        self.grid_levels = [
            self.config.lower_limit + (range_size * Decimal(str(ratio)))
            for ratio in fib_ratios[:self.config.grid_count]
        ]

    def _calculate_adaptive_grid(self):
        """Calculate adaptive grid based on current market conditions"""
        # Denser levels near current price, wider apart at extremes
        center = self.current_price
        
        # Calculate relative position in range
        if center < self.config.lower_limit:
            center = self.config.lower_limit
        elif center > self.config.upper_limit:
            center = self.config.upper_limit
        
        levels = []
        half_count = self.config.grid_count // 2
        
        # Levels below current price (exponential spacing)
        for i in range(half_count, 0, -1):
            factor = (i / half_count) ** 1.5  # Exponential factor
            price = center - (center - self.config.lower_limit) * Decimal(str(factor))
            levels.append(price)
        
        # Current price level
        levels.append(center)
        
        # Levels above current price
        for i in range(1, half_count + 1):
            factor = (i / half_count) ** 1.5
            price = center + (self.config.upper_limit - center) * Decimal(str(factor))
            levels.append(price)
        
        self.grid_levels = sorted(levels)

    def _calculate_dynamic_grid(self):
        """Calculate dynamic grid that adjusts to volatility"""
        # Start with classic grid but adjust based on recent volatility
        self._calculate_classic_grid()
        
        # This would be enhanced with real-time volatility adjustments
        # For now, it's the same as classic but would be updated periodically

    async def _place_initial_grid_orders(self):
        """Place initial grid orders"""
        try:
            # Determine position in grid
            current_level_index = self._get_nearest_grid_level_index()
            
            # Calculate order sizes
            base_quantity = self.config.investment_amount / (self.config.grid_count * self.current_price)
            
            # Place buy orders below current price
            for i, level in enumerate(self.grid_levels):
                if level < self.current_price:
                    quantity = self._calculate_order_quantity(base_quantity, level)
                    
                    if quantity >= self.trading_pair.min_qty:
                        order = await self.client.place_limit_order(
                            symbol=self.config.symbol,
                            side=OrderSide.BUY,
                            quantity=quantity,
                            price=level
                        )
                        
                        if order:
                            self.buy_orders[order.id] = order
                            self.grid_orders.append(order)
            
            # Place sell orders above current price (if we have base asset)
            base_balance = await self.client.get_asset_balance(self.trading_pair.base_asset)
            
            if base_balance > 0:
                for i, level in enumerate(self.grid_levels):
                    if level > self.current_price and base_balance > 0:
                        quantity = min(base_quantity, base_balance)
                        
                        if quantity >= self.trading_pair.min_qty:
                            order = await self.client.place_limit_order(
                                symbol=self.config.symbol,
                                side=OrderSide.SELL,
                                quantity=quantity,
                                price=level
                            )
                            
                            if order:
                                self.sell_orders[order.id] = order
                                self.grid_orders.append(order)
                                base_balance -= quantity
            
            self.logger.info(f"📋 Placed {len(self.grid_orders)} initial grid orders")
            
        except Exception as e:
            self.logger.error(f"❌ Error placing initial grid orders: {e}")

    def _calculate_order_quantity(self, base_quantity: Decimal, price: Decimal) -> Decimal:
        """Calculate order quantity with proper precision"""
        quantity = base_quantity
        
        # Round to step size
        step_size = self.trading_pair.step_size
        quantity = (quantity // step_size) * step_size
        
        # Ensure minimum quantity
        if quantity < self.trading_pair.min_qty:
            quantity = self.trading_pair.min_qty
        
        # Ensure minimum notional
        notional = quantity * price
        if notional < self.trading_pair.min_notional:
            quantity = self.trading_pair.min_notional / price
            quantity = (quantity // step_size) * step_size
        
        return quantity

    def _get_nearest_grid_level_index(self) -> int:
        """Get index of nearest grid level to current price"""
        min_diff = float('inf')
        nearest_index = 0
        
        for i, level in enumerate(self.grid_levels):
            diff = abs(float(level - self.current_price))
            if diff < min_diff:
                min_diff = diff
                nearest_index = i
        
        return nearest_index

    async def _monitor_orders(self):
        """Monitor and manage grid orders"""
        while self.active:
            try:
                # Check order status
                await self._check_order_status()
                
                # Rebalance if needed
                if self.config.auto_adjust_range:
                    await self._rebalance_grid()
                
                # Risk management
                await self._check_risk_management()
                
                await asyncio.sleep(5)  # Check every 5 seconds
                
            except Exception as e:
                self.logger.error(f"❌ Error in order monitoring: {e}")
                await asyncio.sleep(10)

    async def _check_order_status(self):
        """Check status of all orders"""
        for order in self.grid_orders[:]:  # Copy list to avoid modification during iteration
            try:
                updated_order = await self.client.get_order_status(order.symbol, order.id)
                
                if updated_order and updated_order.is_filled:
                    await self._handle_filled_order(updated_order)
                    
            except Exception as e:
                self.logger.warning(f"⚠️ Error checking order {order.id}: {e}")

    async def _handle_filled_order(self, filled_order: Order):
        """Handle a filled order"""
        try:
            self.logger.info(f"✅ Order filled: {filled_order.side} {filled_order.quantity} at {filled_order.filled_price}")
            
            # Remove from active orders
            self.grid_orders = [o for o in self.grid_orders if o.id != filled_order.id]
            
            if filled_order.id in self.buy_orders:
                del self.buy_orders[filled_order.id]
                # Place corresponding sell order
                await self._place_sell_order_after_buy(filled_order)
            elif filled_order.id in self.sell_orders:
                del self.sell_orders[filled_order.id]
                # Place corresponding buy order
                await self._place_buy_order_after_sell(filled_order)
            
            # Update metrics
            self._update_metrics(filled_order)
            
        except Exception as e:
            self.logger.error(f"❌ Error handling filled order: {e}")

    async def _place_sell_order_after_buy(self, buy_order: Order):
        """Place sell order after buy order is filled"""
        # Calculate sell price with profit
        sell_price = buy_order.filled_price * (1 + self.config.profit_per_grid)
        
        # Round to tick size
        tick_size = self.trading_pair.tick_size
        sell_price = (sell_price // tick_size) * tick_size
        
        # Place sell order
        sell_order = await self.client.place_limit_order(
            symbol=self.config.symbol,
            side=OrderSide.SELL,
            quantity=buy_order.filled_qty,
            price=sell_price
        )
        
        if sell_order:
            self.sell_orders[sell_order.id] = sell_order
            self.grid_orders.append(sell_order)

    async def _place_buy_order_after_sell(self, sell_order: Order):
        """Place buy order after sell order is filled"""
        # Calculate buy price
        buy_price = sell_order.filled_price * (1 - self.config.profit_per_grid)
        
        # Round to tick size
        tick_size = self.trading_pair.tick_size
        buy_price = (buy_price // tick_size) * tick_size
        
        # Calculate quantity (same notional value)
        quantity = (sell_order.filled_qty * sell_order.filled_price) / buy_price
        quantity = self._calculate_order_quantity(quantity, buy_price)
        
        # Place buy order
        buy_order = await self.client.place_limit_order(
            symbol=self.config.symbol,
            side=OrderSide.BUY,
            quantity=quantity,
            price=buy_price
        )
        
        if buy_order:
            self.buy_orders[buy_order.id] = buy_order
            self.grid_orders.append(buy_order)

    def _update_metrics(self, filled_order: Order):
        """Update performance metrics"""
        self.metrics['total_trades'] += 1
        self.metrics['total_volume'] += filled_order.filled_qty * filled_order.filled_price
        
        # Calculate profit for completed round trips
        if filled_order.side == OrderSide.SELL:
            profit = filled_order.filled_qty * filled_order.filled_price * self.config.profit_per_grid
            self.total_profit += profit
            self.metrics['winning_trades'] += 1

    async def _rebalance_grid(self):
        """Rebalance grid if price moves significantly"""
        # This would implement dynamic grid rebalancing
        pass

    async def _check_risk_management(self):
        """Check risk management rules"""
        if self.config.stop_loss_percentage:
            # Check stop loss
            current_value = await self._calculate_current_portfolio_value()
            initial_value = self.config.investment_amount
            
            loss_percentage = (initial_value - current_value) / initial_value
            
            if loss_percentage >= self.config.stop_loss_percentage:
                self.logger.warning(f"🛑 Stop loss triggered: {loss_percentage:.2%}")
                await self.stop()

    async def _calculate_current_portfolio_value(self) -> Decimal:
        """Calculate current portfolio value"""
        # Get balances
        base_balance = await self.client.get_asset_balance(self.trading_pair.base_asset)
        quote_balance = await self.client.get_asset_balance(self.trading_pair.quote_asset)
        
        # Convert to quote currency
        current_price = await self.client.get_current_price(self.config.symbol)
        total_value = quote_balance + (base_balance * current_price)
        
        return total_value

    async def _cancel_all_orders(self):
        """Cancel all grid orders"""
        for order in self.grid_orders:
            try:
                await self.client.cancel_order(order.symbol, order.id)
            except Exception as e:
                self.logger.warning(f"⚠️ Failed to cancel order {order.id}: {e}")

    async def _calculate_final_metrics(self):
        """Calculate final performance metrics"""
        if self.metrics['total_trades'] > 0:
            win_rate = self.metrics['winning_trades'] / self.metrics['total_trades']
            self.logger.info(f"📊 Win rate: {win_rate:.1%}")
            self.logger.info(f"📈 Total volume: {self.metrics['total_volume']}")

    def _validate_config(self) -> bool:
        """Validate grid bot configuration"""
        if self.config.upper_limit <= self.config.lower_limit:
            self.logger.error("❌ Upper limit must be greater than lower limit")
            return False
        
        if self.config.grid_count < 2:
            self.logger.error("❌ Grid count must be at least 2")
            return False
        
        return True


class ModernBinanceClient:
    """Modern Binance client with advanced features"""
    
    def __init__(self):
        self.logger = setup_logger(self.__class__.__name__)
        self.client: Optional[AsyncClient] = None
        self.websocket_manager: Optional[BinanceWebSocketApiManager] = None
        self.trading_pairs: Dict[str, TradingPair] = {}
        
        # Performance tracking
        self.request_count = 0
        self.error_count = 0
        self.last_request_time = 0
        
        # Rate limiting
        self.rate_limiter = asyncio.Semaphore(10)  # Max 10 concurrent requests

    async def initialize(self) -> bool:
        """Initialize the Binance client"""
        try:
            # Create async client
            if config.use_testnet:
                self.client = await AsyncClient.create(
                    api_key=config.testnet_api_key,
                    api_secret=config.testnet_secret_key,
                    testnet=True
                )
                base_url = "wss://testnet.binance.vision/ws"
            else:
                self.client = await AsyncClient.create(
                    api_key=config.api_key,
                    api_secret=config.secret_key
                )
                base_url = "wss://stream.binance.com:9443/ws"
            
            # Initialize advanced WebSocket if available
            if UNICORN_AVAILABLE:
                exchange = "binance.com-testnet" if config.use_testnet else "binance.com"
                self.websocket_manager = BinanceWebSocketApiManager(exchange=exchange)
                self.logger.info("✅ Advanced WebSocket manager initialized")
            
            # Test connection
            server_time = await self.client.get_server_time()
            self.logger.info(f"✅ Connected to Binance (Server time: {server_time})")
            
            # Load trading pairs info
            await self._load_exchange_info()
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Failed to initialize Binance client: {e}")
            return False

    async def _load_exchange_info(self):
        """Load exchange information for all trading pairs"""
        try:
            exchange_info = await self.client.get_exchange_info()
            
            for symbol_info in exchange_info['symbols']:
                if symbol_info['status'] == 'TRADING':
                    trading_pair = TradingPair.from_exchange_info(symbol_info)
                    self.trading_pairs[trading_pair.symbol] = trading_pair
            
            self.logger.info(f"📊 Loaded {len(self.trading_pairs)} trading pairs")
            
        except Exception as e:
            self.logger.error(f"❌ Failed to load exchange info: {e}")

    async def get_trading_pair_info(self, symbol: str) -> Optional[TradingPair]:
        """Get trading pair information"""
        return self.trading_pairs.get(symbol)

    async def get_current_price(self, symbol: str) -> Decimal:
        """Get current price for a symbol"""
        async with self.rate_limiter:
            try:
                ticker = await self.client.get_symbol_ticker(symbol=symbol)
                return Decimal(ticker['price'])
            except Exception as e:
                self.logger.error(f"❌ Failed to get price for {symbol}: {e}")
                raise

    async def get_klines(self, symbol: str, interval: str, limit: int = 500) -> List[List[str]]:
        """Get klines data"""
        async with self.rate_limiter:
            try:
                klines = await self.client.get_klines(
                    symbol=symbol,
                    interval=interval,
                    limit=limit
                )
                return klines
            except Exception as e:
                self.logger.error(f"❌ Failed to get klines for {symbol}: {e}")
                raise

    async def place_limit_order(
        self, 
        symbol: str, 
        side: OrderSide, 
        quantity: Decimal, 
        price: Decimal
    ) -> Optional[Order]:
        """Place a limit order"""
        async with self.rate_limiter:
            try:
                # Format values
                trading_pair = self.trading_pairs.get(symbol)
                if not trading_pair:
                    raise ValueError(f"Unknown trading pair: {symbol}")
                
                # Round quantity and price
                quantity = (quantity // trading_pair.step_size) * trading_pair.step_size
                price = (price // trading_pair.tick_size) * trading_pair.tick_size
                
                result = await self.client.order_limit(
                    symbol=symbol,
                    side=side.value,
                    quantity=str(quantity),
                    price=str(price),
                    timeInForce=TIME_IN_FORCE_GTC
                )
                
                order = Order(
                    id=result['orderId'],
                    symbol=symbol,
                    side=side,
                    type=OrderType.LIMIT,
                    quantity=Decimal(result['origQty']),
                    price=Decimal(result['price']),
                    status=result['status'],
                    timestamp=datetime.fromtimestamp(result['transactTime'] / 1000)
                )
                
                self.logger.info(f"📋 Placed {side.value} order: {quantity} {symbol} at {price}")
                return order
                
            except BinanceOrderException as e:
                self.logger.error(f"❌ Order error for {symbol}: {e}")
                return None
            except Exception as e:
                self.logger.error(f"❌ Failed to place order for {symbol}: {e}")
                return None

    async def place_market_order(
        self, 
        symbol: str, 
        side: OrderSide, 
        quantity: Decimal
    ) -> Optional[Order]:
        """Place a market order"""
        async with self.rate_limiter:
            try:
                trading_pair = self.trading_pairs.get(symbol)
                if not trading_pair:
                    raise ValueError(f"Unknown trading pair: {symbol}")
                
                # Round quantity
                quantity = (quantity // trading_pair.step_size) * trading_pair.step_size
                
                result = await self.client.order_market(
                    symbol=symbol,
                    side=side.value,
                    quantity=str(quantity)
                )
                
                order = Order(
                    id=result['orderId'],
                    symbol=symbol,
                    side=side,
                    type=OrderType.MARKET,
                    quantity=Decimal(result['origQty']),
                    price=Decimal(result.get('price', '0')),
                    status=result['status'],
                    timestamp=datetime.fromtimestamp(result['transactTime'] / 1000),
                    filled_qty=Decimal(result['executedQty'])
                )
                
                self.logger.info(f"🎯 Placed MARKET {side.value} order: {quantity} {symbol}")
                return order
                
            except Exception as e:
                self.logger.error(f"❌ Failed to place market order for {symbol}: {e}")
                return None

    async def cancel_order(self, symbol: str, order_id: str) -> bool:
        """Cancel an order"""
        async with self.rate_limiter:
            try:
                await self.client.cancel_order(symbol=symbol, orderId=order_id)
                self.logger.info(f"❌ Cancelled order {order_id} for {symbol}")
                return True
            except Exception as e:
                self.logger.error(f"❌ Failed to cancel order {order_id}: {e}")
                return False

    async def get_order_status(self, symbol: str, order_id: str) -> Optional[Order]:
        """Get order status"""
        async with self.rate_limiter:
            try:
                result = await self.client.get_order(symbol=symbol, orderId=order_id)
                
                order = Order(
                    id=result['orderId'],
                    symbol=symbol,
                    side=OrderSide(result['side']),
                    type=OrderType(result['type']),
                    quantity=Decimal(result['origQty']),
                    price=Decimal(result['price']),
                    status=result['status'],
                    timestamp=datetime.fromtimestamp(result['time'] / 1000),
                    filled_qty=Decimal(result['executedQty']),
                    filled_price=Decimal(result.get('avgPrice', result['price']))
                )
                
                return order
                
            except Exception as e:
                self.logger.error(f"❌ Failed to get order status {order_id}: {e}")
                return None

    async def get_asset_balance(self, asset: str) -> Decimal:
        """Get asset balance"""
        async with self.rate_limiter:
            try:
                account = await self.client.get_account()
                
                for balance in account['balances']:
                    if balance['asset'] == asset:
                        return Decimal(balance['free'])
                
                return Decimal('0')
                
            except Exception as e:
                self.logger.error(f"❌ Failed to get balance for {asset}: {e}")
                return Decimal('0')

    async def get_account_info(self) -> Dict[str, Any]:
        """Get account information"""
        async with self.rate_limiter:
            try:
                return await self.client.get_account()
            except Exception as e:
                self.logger.error(f"❌ Failed to get account info: {e}")
                return {}

    def create_grid_bot(self, config: GridBotConfig) -> ModernBinanceGridBot:
        """Create a new grid bot instance"""
        return ModernBinanceGridBot(self, config)

    async def start_price_stream(self, symbol: str, callback):
        """Start price stream for a symbol"""
        if self.websocket_manager and UNICORN_AVAILABLE:
            # Use advanced WebSocket manager
            stream_id = self.websocket_manager.create_stream(
                channels='ticker',
                markets=symbol.lower(),
                stream_label=f"price_stream_{symbol}"
            )
            
            # Process data in background
            asyncio.create_task(self._process_price_stream(stream_id, callback))
            
        else:
            # Fallback to basic WebSocket
            bm = BinanceSocketManager(self.client)
            ts = bm.symbol_ticker_socket(symbol)
            
            async with ts as tscm:
                while True:
                    res = await tscm.recv()
                    await callback(res)

    async def _process_price_stream(self, stream_id: str, callback):
        """Process price stream data"""
        while True:
            try:
                stream_data = self.websocket_manager.pop_stream_data_from_stream_buffer()
                if stream_data:
                    await callback(stream_data)
                await asyncio.sleep(0.1)
            except Exception as e:
                self.logger.error(f"❌ Error processing price stream: {e}")
                break

    async def get_24hr_ticker(self, symbol: str = None) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
        """Get 24hr ticker statistics for a specific symbol or all symbols."""
        async with self.rate_limiter:
            try:
                return await self.client.get_ticker(symbol=symbol)
            except Exception as e:
                self.logger.error(f"❌ Failed to get 24hr ticker for {symbol or 'all symbols'}: {e}")
                return {} if symbol else []

    async def get_top_coins_by_volume(self, limit: int = 50, quote_asset: str = 'USDT') -> List[str]:
        """
        Fetches all tickers and returns a list of the top symbols by quote asset volume.
        """
        self.logger.info(f"Fetching top {limit} coins by volume for quote asset {quote_asset}...")
        try:
            # Fetch 24hr ticker data for all symbols
            tickers = await self.get_24hr_ticker()
            if not tickers:
                self.logger.warning("Could not fetch tickers from Binance.")
                return []

            # Filter for the specified quote asset (e.g., 'USDT') and sort by volume
            usdt_pairs = [
                t for t in tickers 
                if t['symbol'].endswith(quote_asset) and float(t.get('quoteVolume', 0)) > 0
            ]
            
            # Sort by quoteVolume in descending order
            sorted_pairs = sorted(
                usdt_pairs, 
                key=lambda x: float(x.get('quoteVolume', 0)), 
                reverse=True
            )
            
            # Return the symbols of the top coins
            top_symbols = [pair['symbol'] for pair in sorted_pairs[:limit]]
            self.logger.info(f"✅ Found {len(top_symbols)} top coins by volume.")
            return top_symbols
            
        except Exception as e:
            self.logger.error(f"❌ Error fetching top coins by volume: {e}")
            return []

    async def cleanup(self):
        """Cleanup connections"""
        if self.client:
            await self.client.close_connection()
        
        if self.websocket_manager:
            self.websocket_manager.stop_manager_with_all_streams()
        
        self.logger.info("🧹 Binance client cleaned up")


# Legacy compatibility wrapper
class BinanceClient(ModernBinanceClient):
    """Legacy compatibility wrapper"""
    
    def __init__(self):
        super().__init__()
        self.logger.warning("⚠️ Using legacy BinanceClient wrapper. Consider migrating to ModernBinanceClient.")

    async def initialize(self):
        """Legacy initialize method"""
        return await super().initialize()


class BinanceGridBot(ModernBinanceGridBot):
    """Legacy compatibility wrapper for grid bot"""
    
    def __init__(self, client, symbol: str, bot_config: Dict[str, Any]):
        # Convert legacy config to modern config
        modern_config = GridBotConfig(
            symbol=symbol,
            investment_amount=Decimal(str(bot_config.get('investment_amount', 100))),
            grid_count=bot_config.get('grid_count', 10),
            strategy=GridStrategy.CLASSIC,
            upper_limit=Decimal(str(bot_config.get('upper_limit', 0))) if bot_config.get('upper_limit') else None,
            lower_limit=Decimal(str(bot_config.get('lower_limit', 0))) if bot_config.get('lower_limit') else None,
            profit_per_grid=Decimal(str(bot_config.get('profit_per_grid', 0.005)))
        )
        
        super().__init__(client, modern_config)
        self.logger.warning("⚠️ Using legacy BinanceGridBot wrapper. Consider migrating to ModernBinanceGridBot.") 