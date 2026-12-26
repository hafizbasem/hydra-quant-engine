import logging
import sys
from datetime import datetime
from colorama import init, Fore, Style
import os
from pathlib import Path
from typing import Optional, Dict, Any

# Initialize colorama for Windows
init(autoreset=True)

class ColoredFormatter(logging.Formatter):
    """Custom formatter with colors"""
    
    COLORS = {
        'DEBUG': Fore.CYAN,
        'INFO': Fore.GREEN,
        'WARNING': Fore.YELLOW,
        'ERROR': Fore.RED,
        'CRITICAL': Fore.MAGENTA + Style.BRIGHT,
    }
    
    def format(self, record):
        # Add color to level name
        levelname = record.levelname
        if levelname in self.COLORS:
            record.levelname = f"{self.COLORS[levelname]}{levelname}{Style.RESET_ALL}"
        
        # Format the message
        formatted = super().format(record)
        
        # Add emoji indicators
        if 'ERROR' in levelname:
            formatted = f"❌ {formatted}"
        elif 'WARNING' in levelname:
            formatted = f"⚠️  {formatted}"
        elif 'INFO' in levelname and '✅' not in formatted and '📊' not in formatted:
            formatted = f"ℹ️  {formatted}"
            
        return formatted


def setup_logger(name: str, log_file: Optional[str] = None, level: Optional[str] = None) -> logging.Logger:
    """إعداد logger مخصص"""
    
    # Get log level from config or default
    if level is None:
        try:
            from config import config
            level = config.log_level if hasattr(config, 'log_level') else 'INFO'
        except ImportError:
            level = 'INFO'
    
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # Remove existing handlers
    logger.handlers = []
    
    # Console handler with colors
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, level.upper()))
    
    # Format for console
    console_format = ColoredFormatter(
        '%(asctime)s | %(name)s | %(levelname)s | %(message)s',
        datefmt='%H:%M:%S'
    )
    console_handler.setFormatter(console_format)
    logger.addHandler(console_handler)
    
    # File handler if specified
    if log_file:
        # Create logs directory if not exists
        log_dir = Path('logs')
        log_dir.mkdir(exist_ok=True)
        
        file_handler = logging.FileHandler(log_dir / log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)  # Log everything to file
        
        file_format = logging.Formatter(
            '%(asctime)s | %(name)s | %(levelname)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_format)
        logger.addHandler(file_handler)
    
    return logger


def log_banner():
    """عرض شعار البوت"""
    banner = f"""
{Fore.CYAN}============================================================
{Fore.YELLOW}🤖 Hydra Trading Bot - نظام التداول الآلي المتقدم
{Fore.GREEN}📈 مدعوم بـ x.AI Grok & Binance API
{Fore.CYAN}============================================================{Style.RESET_ALL}
"""
    print(banner)


def log_trade_summary(symbol: str, action: str, profit: float = 0.0, details: Optional[Dict[str, Any]] = None):
    """عرض ملخص الصفقة"""
    logger = logging.getLogger('TradeSummary')
    
    summary = f"\n{'='*50}\n"
    summary += f"📊 ملخص الصفقة\n"
    summary += f"{'='*50}\n"
    summary += f"🪙 العملة: {symbol}\n"
    summary += f"🎯 الإجراء: {action}\n"
    
    if profit != 0.0:
        emoji = "💰" if profit > 0 else "📉"
        summary += f"{emoji} الربح/الخسارة: {profit:.2f}%\n"
    
    if details:
        for key, value in details.items():
            summary += f"  • {key}: {value}\n"
    
    summary += f"{'='*50}"
    
    if profit > 0:
        logger.info(f"{Fore.GREEN}{summary}{Style.RESET_ALL}")
    else:
        logger.info(summary)


def log_bot_status(active_bots: list, total_profit: float, daily_profit: float):
    """عرض حالة البوتات النشطة"""
    logger = logging.getLogger('BotStatus')
    
    status = f"\n{'='*60}\n"
    status += f"🤖 حالة البوتات النشطة\n"
    status += f"{'='*60}\n"
    status += f"📊 عدد البوتات النشطة: {len(active_bots)}\n"
    status += f"💰 إجمالي الربح: ${total_profit:.2f}\n"
    status += f"📈 الربح اليومي: ${daily_profit:.2f}\n"
    
    if active_bots:
        status += f"\n🔄 البوتات النشطة:\n"
        for bot in active_bots:
            emoji = "🟢" if bot.get('profit', 0) > 0 else "🔴"
            status += f"  {emoji} {bot['symbol']}: {bot.get('profit', 0):.2f}% | ${bot.get('investment', 0):.2f}\n"
    
    status += f"{'='*60}"
    
    logger.info(status)


class TradingLogger:
    """Logger مخصص للتداول"""
    
    def __init__(self, name: str = "TradingBot"):
        self.logger = setup_logger(name, f"{name}_{datetime.now().strftime('%Y%m%d')}.log")
        self.trades_logger = setup_logger(f"{name}.Trades", "trades.log")
        self.errors_logger = setup_logger(f"{name}.Errors", "errors.log", "WARNING")
    
    def log_trade(self, trade_type: str, symbol: str, amount: float, price: float, **kwargs):
        """تسجيل صفقة"""
        trade_info = {
            'timestamp': datetime.now().isoformat(),
            'type': trade_type,
            'symbol': symbol,
            'amount': amount,
            'price': price,
            **kwargs
        }
        self.trades_logger.info(f"TRADE: {trade_info}")
    
    def log_error(self, error: Exception, context: str = ""):
        """تسجيل خطأ"""
        self.errors_logger.error(f"{context}: {str(error)}", exc_info=True)
    
    def log_performance(self, metrics: dict):
        """تسجيل مقاييس الأداء"""
        self.logger.info(f"PERFORMANCE: {metrics}")


# Global logger instance
main_logger = setup_logger("HydraBot") 