import json
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from pathlib import Path
import aiofiles
from config import config
from utils.logger import setup_logger, log_bot_status
from core.grok_client import GrokClient
from core.binance_client import BinanceClient

class StateManager:
    """مدير حالة البوت والتنسيق بين المكونات"""
    
    def __init__(self):
        self.logger = setup_logger(self.__class__.__name__)
        self.grok_client = GrokClient(config.xai_api_key)
        self.binance_client = BinanceClient()
        
        # Bot state
        self.running = False
        self.start_time = None
        self.total_profit = 0.0
        self.daily_profit = 0.0
        self.daily_reset_time = None
        self.trade_history = []
        self.state_file = Path('data/bot_state.json')
        
        # Ensure data directory exists
        self.state_file.parent.mkdir(exist_ok=True)
    
    async def initialize(self):
        """تهيئة مدير الحالة"""
        try:
            # Initialize Binance client
            await self.binance_client.initialize()
            
            # Load previous state
            await self.load_state()
            
            self.logger.info("✅ تم تهيئة مدير الحالة بنجاح")
            
        except Exception as e:
            self.logger.error(f"❌ فشل في تهيئة مدير الحالة: {e}")
            raise
    
    async def start_trading(self):
        """بدء عملية التداول"""
        if self.running:
            self.logger.warning("⚠️ البوت يعمل بالفعل")
            return
        
        self.running = True
        self.start_time = datetime.utcnow()
        self.logger.info("🚀 بدء عملية التداول الآلي")
        
        # Start main trading loop
        asyncio.create_task(self._trading_loop())
        
        # Start monitoring loop
        asyncio.create_task(self._monitoring_loop())
    
    async def stop_trading(self):
        """إيقاف عملية التداول"""
        self.logger.info("🛑 إيقاف عملية التداول...")
        self.running = False
        
        # Stop all active bots
        for symbol in list(self.binance_client.active_bots.keys()):
            await self.binance_client.stop_bot(symbol, "System shutdown")
        
        # Save state
        await self.save_state()
        
        # Close connections
        await self.binance_client.close()
        
        self.logger.info("✅ تم إيقاف البوت بنجاح")
    
    async def _trading_loop(self):
        """حلقة التداول الرئيسية"""
        while self.running:
            try:
                # Check if we need to add new bots
                active_bots_count = len(self.binance_client.active_bots)
                
                if active_bots_count < config.max_concurrent_bots:
                    await self._add_new_bots(config.max_concurrent_bots - active_bots_count)
                
                # Wait before next iteration
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                self.logger.error(f"❌ خطأ في حلقة التداول: {e}")
                await asyncio.sleep(30)
    
    async def _monitoring_loop(self):
        """حلقة مراقبة البوتات"""
        while self.running:
            try:
                # Get all bot statuses
                statuses = await self.binance_client.get_all_bots_status()
                
                # Check each bot
                for status in statuses:
                    await self._check_bot_status(status)
                
                # Update daily profit
                await self._update_daily_profit()
                
                # Log current status
                log_bot_status(statuses, self.total_profit, self.daily_profit)
                
                # Save state
                await self.save_state()
                
                # Wait before next check
                await asyncio.sleep(config.check_interval_seconds)
                
            except Exception as e:
                self.logger.error(f"❌ خطأ في حلقة المراقبة: {e}")
                await asyncio.sleep(10)
    
    async def _check_bot_status(self, bot_status: Dict[str, Any]):
        """فحص حالة بوت واحد"""
        symbol = bot_status['symbol']
        profit_percent = bot_status['profit_percent']
        
        # Check if bot reached profit target
        if profit_percent >= config.profit_target_percent:
            self.logger.info(f"🎯 البوت {symbol} وصل لهدف الربح: {profit_percent:.2f}%")
            result = await self.binance_client.stop_bot(symbol, f"هدف الربح: {profit_percent:.2f}%")
            await self._record_trade(result)
            
            # Add replacement bot
            if config.enable_auto_restart:
                await asyncio.sleep(config.restart_delay_minutes * 60)
                await self._add_new_bots(1)
        
        # Check if bot hit stop loss
        elif profit_percent <= -config.stop_loss_percent:
            self.logger.warning(f"📉 البوت {symbol} وصل لوقف الخسارة: {profit_percent:.2f}%")
            result = await self.binance_client.stop_bot(symbol, f"وقف الخسارة: {profit_percent:.2f}%")
            await self._record_trade(result)
            
            # Add replacement bot
            if config.enable_auto_restart:
                await asyncio.sleep(config.restart_delay_minutes * 60)
                await self._add_new_bots(1)
    
    async def _add_new_bots(self, count: int):
        """إضافة بوتات جديدة"""
        try:
            # Get trading signals from Grok
            symbols = await self.binance_client.get_all_symbols()
            signals = await self.grok_client.analyze_market(symbols)
            
            if not signals:
                self.logger.warning("⚠️ لم يتم الحصول على إشارات تداول من Grok")
                return
            
            # Add bots for each signal
            added = 0
            for signal in signals[:count]:
                if added >= count:
                    break
                
                symbol = signal['symbol']
                
                # Skip if already has active bot
                if symbol in self.binance_client.active_bots:
                    continue
                
                # Check portfolio limits
                investment = signal['grid_bot_config'].get('investment_amount', config.default_investment_per_bot)
                if not await self.binance_client.check_portfolio_limits(investment):
                    self.logger.warning(f"⚠️ تم تجاوز حدود المحفظة للعملة {symbol}")
                    continue
                
                # Create grid bot
                try:
                    bot = await self.binance_client.create_grid_bot(symbol, signal['grid_bot_config'])
                    self.logger.info(f"✅ تم إنشاء بوت جديد للعملة {symbol}")
                    added += 1
                except Exception as e:
                    self.logger.error(f"❌ فشل في إنشاء بوت للعملة {symbol}: {e}")
            
            if added > 0:
                self.logger.info(f"📊 تم إضافة {added} بوت جديد")
            
        except Exception as e:
            self.logger.error(f"❌ خطأ في إضافة بوتات جديدة: {e}")
    
    async def _record_trade(self, trade_result: Dict[str, Any]):
        """تسجيل نتيجة الصفقة"""
        trade_result['timestamp'] = datetime.utcnow().isoformat()
        self.trade_history.append(trade_result)
        
        # Update total profit
        self.total_profit += trade_result.get('total_profit', 0)
        self.daily_profit += trade_result.get('total_profit', 0)
        
        # Log trade
        self.logger.info(f"📝 تم تسجيل الصفقة: {trade_result['symbol']} - ربح: ${trade_result.get('total_profit', 0):.2f}")
    
    async def _update_daily_profit(self):
        """تحديث الربح اليومي"""
        now = datetime.utcnow()
        
        # Reset daily profit at midnight
        if self.daily_reset_time is None or now.date() > self.daily_reset_time.date():
            self.daily_profit = 0.0
            self.daily_reset_time = now
            self.logger.info("🔄 تم إعادة تعيين الربح اليومي")
        
        # Check daily loss limit
        if config.enable_risk_management and abs(self.daily_profit) >= config.daily_loss_limit:
            self.logger.error(f"❌ تم الوصول للحد اليومي للخسارة: ${self.daily_profit:.2f}")
            await self.stop_trading()
    
    async def save_state(self):
        """حفظ حالة البوت"""
        try:
            state = {
                'total_profit': self.total_profit,
                'daily_profit': self.daily_profit,
                'daily_reset_time': self.daily_reset_time.isoformat() if self.daily_reset_time else None,
                'trade_history': self.trade_history[-100:],  # Keep last 100 trades
                'active_bots': [bot.get_status() for bot in self.binance_client.active_bots.values()],
                'last_update': datetime.utcnow().isoformat()
            }
            
            async with aiofiles.open(self.state_file, 'w', encoding='utf-8') as f:
                await f.write(json.dumps(state, ensure_ascii=False, indent=2))
                
        except Exception as e:
            self.logger.error(f"❌ خطأ في حفظ الحالة: {e}")
    
    async def load_state(self):
        """تحميل حالة البوت السابقة"""
        try:
            if self.state_file.exists():
                async with aiofiles.open(self.state_file, 'r', encoding='utf-8') as f:
                    content = await f.read()
                    state = json.loads(content)
                    
                    self.total_profit = state.get('total_profit', 0.0)
                    self.daily_profit = state.get('daily_profit', 0.0)
                    self.trade_history = state.get('trade_history', [])
                    
                    if state.get('daily_reset_time'):
                        self.daily_reset_time = datetime.fromisoformat(state['daily_reset_time'])
                    
                    self.logger.info(f"✅ تم تحميل الحالة السابقة - إجمالي الربح: ${self.total_profit:.2f}")
        
        except Exception as e:
            self.logger.error(f"❌ خطأ في تحميل الحالة: {e}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """الحصول على إحصائيات البوت"""
        active_bots = self.binance_client.active_bots
        
        return {
            'running': self.running,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'total_profit': self.total_profit,
            'daily_profit': self.daily_profit,
            'active_bots_count': len(active_bots),
            'total_trades': len(self.trade_history),
            'winning_trades': len([t for t in self.trade_history if t.get('profit_percent', 0) > 0]),
            'losing_trades': len([t for t in self.trade_history if t.get('profit_percent', 0) < 0]),
            'active_bots': [bot.get_status() for bot in active_bots.values()]
        } 