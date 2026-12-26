"""
Modern Configuration System - UPDATED JULY 2025
===============================================
Enhanced configuration with Pydantic validation, Grok 4 as primary AI, and advanced features
Current Date: July 15, 2025
"""

import os
from typing import Optional, Dict, Any, List, Literal
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

# Modern configuration libraries
from pydantic_settings import BaseSettings
from pydantic import Field, validator, SecretStr

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Environment detection
ENV = os.getenv('ENV', 'production').lower()
PRODUCTION = ENV == 'production'
DEVELOPMENT = ENV == 'development'
TESTING = ENV == 'testing'


class ModernBotConfig(BaseSettings):
    """Modern configuration with Pydantic validation - July 2025"""
    
    # === ENVIRONMENT SETTINGS ===
    env: Literal['development', 'production', 'testing'] = Field(
        default='production',
        description="Application environment"
    )
    debug: bool = Field(
        default=False,
        description="Debug mode (auto-disabled in production)"
    )
    
    # === GROK 4 AI CONFIGURATION (PRIMARY) ===
    # X.AI Grok 4 Configuration (Primary AI Provider)
    xai_api_key: SecretStr = Field(
        default=SecretStr('YOUR_XAI_API_KEYIHLkHtnZlihmmNj'),
        description="X.AI Grok 4 API Key (Primary AI Provider)"
    )
    xai_model: str = Field(
        default="grok-4",
        description="X.AI Grok 4 model version"
    )
    xai_base_url: str = Field(
        default="https://api.x.ai/v1",
        description="X.AI API base URL"
    )
    
    # === COINMARKETCAP API (SECONDARY DATA SOURCE) ===
    coinmarketcap_api_key: SecretStr = Field(
        default=SecretStr(os.getenv('COINMARKETCAP_API_KEY', '54eae4fb-b861-413e-8c2e-924012ccbf7d')),
        description="CoinMarketCap API Key for market data"
    )

    # === BACKUP AI PROVIDERS ===
    # OpenAI Configuration (Backup)
    openai_api_key: Optional[SecretStr] = Field(
        default=None,
        description="OpenAI API Key for GPT models (backup)"
    )
    openai_model: str = Field(
        default="gpt-4-turbo",
        description="OpenAI model to use"
    )
    openai_max_tokens: int = Field(
        default=4000,
        ge=1,
        le=8000,
        description="Maximum tokens for OpenAI"
    )
    
    # Anthropic Configuration (Backup)
    anthropic_api_key: Optional[SecretStr] = Field(
        default=None,
        description="Anthropic API Key for Claude models (backup)"
    )
    anthropic_model: str = Field(
        default="claude-3-sonnet-20240229",
        description="Anthropic model to use"
    )
    
    # Google Gemini Configuration (Backup)
    google_api_key: Optional[SecretStr] = Field(
        default=None,
        description="Google API Key for Gemini models (backup)"
    )
    google_model: str = Field(
        default="gemini-1.5-pro",
        description="Google model to use"
    )
    
    # Preferred AI Provider (Grok 4 by default)
    preferred_ai_provider: Literal['grok4', 'openai', 'anthropic', 'google'] = Field(
        default='grok4',
        description="Preferred AI provider - Grok 4 optimized for July 2025"
    )
    
    # === ACTIVE DATA SOURCE ===
    active_data_source: Literal['binance', 'coinmarketcap'] = Field(
        default='coinmarketcap',
        description="Primary data source for market information"
    )

    # === BINANCE API CONFIGURATION ===
    use_testnet: bool = Field(
        default=True,
        description="Use Binance testnet instead of mainnet"
    )
    
    # Testnet credentials
    testnet_api_key: str = Field(
        default='',
        description="Binance testnet API key"
    )
    testnet_secret_key: SecretStr = Field(
        default=SecretStr(''),
        description="Binance testnet secret key"
    )
    testnet_base_url: str = Field(
        default='https://testnet.binancefuture.com',
        description="Binance testnet URL"
    )
    
    # Mainnet credentials
    api_key: str = Field(
        default='',
        description="Binance mainnet API key"
    )
    secret_key: SecretStr = Field(
        default=SecretStr(''),
        description="Binance mainnet secret key"
    )
    
    # === TRADING CONFIGURATION ===
    max_concurrent_bots: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Maximum concurrent trading bots"
    )
    default_investment_per_bot: Decimal = Field(
        default=Decimal('200'),
        ge=Decimal('10'),
        le=Decimal('10000'),
        description="Default investment amount per bot"
    )
    profit_target_percent: Decimal = Field(
        default=Decimal('0.4'),
        ge=Decimal('0.1'),
        le=Decimal('5.0'),
        description="Profit target percentage"
    )
    stop_loss_percent: Decimal = Field(
        default=Decimal('0.7'),
        ge=Decimal('0.1'),
        le=Decimal('2.0'),
        description="Stop loss percentage"
    )
    check_interval_seconds: int = Field(
        default=60,
        ge=5,
        le=300,
        description="Check interval in seconds"
    )
    max_portfolio_percentage: Decimal = Field(
        default=Decimal('10'),
        ge=Decimal('1'),
        le=Decimal('50'),
        description="Maximum portfolio percentage per trade"
    )
    
    # === GRID TRADING SETTINGS (DISABLED FOR ANALYSIS MODE) ===
    # default_grid_count: int = Field(
    #     default=10,
    #     ge=3,
    #     le=50,
    #     description="Default number of grid levels"
    # )
    # grid_profit_per_trade: Decimal = Field(
    #     default=Decimal('0.005'),
    #     ge=Decimal('0.001'),
    #     le=Decimal('0.05'),
    #     description="Profit per grid trade"
    # )
    # grid_strategy: Literal['classic', 'fibonacci', 'adaptive', 'dynamic'] = Field(
    #     default='adaptive',
    #     description="Default grid strategy"
    # )
    # auto_rebalance: bool = Field(
    #     default=True,
    #     description="Enable automatic grid rebalancing"
    # )
    
    # === RISK MANAGEMENT ===
    max_drawdown_percent: Decimal = Field(
        default=Decimal('15'),
        ge=Decimal('5'),
        le=Decimal('50'),
        description="Maximum allowed drawdown"
    )
    position_size_multiplier: Decimal = Field(
        default=Decimal('1.0'),
        ge=Decimal('0.1'),
        le=Decimal('5.0'),
        description="Position size multiplier"
    )
    enable_trailing_stop: bool = Field(
        default=False,
        description="Enable trailing stop loss"
    )
    trailing_stop_percent: Decimal = Field(
        default=Decimal('2'),
        ge=Decimal('0.5'),
        le=Decimal('10'),
        description="Trailing stop percentage"
    )
    
    # === DATABASE CONFIGURATION ===
    database_url: str = Field(
        default="sqlite:///data/hydra_bot.db",
        description="Database URL"
    )
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        description="Redis URL for caching"
    )
    
    # === WEB DASHBOARD SETTINGS ===
    web_host: str = Field(
        default="0.0.0.0",
        description="Web dashboard host"
    )
    web_port: int = Field(
        default=5000,
        ge=1000,
        le=65535,
        description="Web dashboard port"
    )
    flask_secret_key: str = Field(
        default="hydra-bot-super-secret-key-july-2025",
        min_length=20,
        description="Flask secret key"
    )
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:5000"],
        description="CORS allowed origins"
    )
    
    # === LOGGING CONFIGURATION ===
    log_level: Literal['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'] = Field(
        default='INFO',
        description="Logging level"
    )
    log_to_file: bool = Field(
        default=True,
        description="Enable file logging"
    )
    log_file_path: str = Field(
        default="logs/hydra_bot.log",
        description="Log file path"
    )
    max_log_files: int = Field(
        default=10,
        ge=1,
        le=100,
        description="Maximum number of log files"
    )
    
    # === NOTIFICATION SETTINGS ===
    enable_notifications: bool = Field(
        default=True,
        description="Enable notifications"
    )
    discord_webhook_url: Optional[str] = Field(
        default=None,
        description="Discord webhook URL"
    )
    telegram_bot_token: Optional[SecretStr] = Field(
        default=None,
        description="Telegram bot token"
    )
    telegram_chat_id: Optional[str] = Field(
        default=None,
        description="Telegram chat ID"
    )
    email_smtp_server: Optional[str] = Field(
        default=None,
        description="SMTP server for email notifications"
    )
    email_smtp_port: int = Field(
        default=587,
        description="SMTP port"
    )
    email_username: Optional[str] = Field(
        default=None,
        description="Email username"
    )
    email_password: Optional[SecretStr] = Field(
        default=None,
        description="Email password"
    )
    
    # === PERFORMANCE SETTINGS ===
    enable_caching: bool = Field(
        default=True,
        description="Enable caching"
    )
    cache_ttl_seconds: int = Field(
        default=300,
        ge=30,
        le=3600,
        description="Cache TTL in seconds"
    )
    max_concurrent_requests: int = Field(
        default=10,
        ge=1,
        le=50,
        description="Maximum concurrent API requests"
    )
    request_timeout_seconds: int = Field(
        default=30,
        ge=5,
        le=300,
        description="API request timeout"
    )
    
    # === ADVANCED FEATURES ===
    enable_backtesting: bool = Field(
        default=True,
        description="Enable backtesting features"
    )
    enable_paper_trading: bool = Field(
        default=True,
        description="Enable paper trading mode"
    )
    enable_portfolio_optimization: bool = Field(
        default=True,
        description="Enable portfolio optimization"
    )
    enable_sentiment_analysis: bool = Field(
        default=True,
        description="Enable sentiment analysis with Grok 4"
    )
    
    # === DATA SOURCES ===
    enable_market_data_backup: bool = Field(
        default=True,
        description="Enable market data backup"
    )
    data_retention_days: int = Field(
        default=90,
        ge=7,
        le=365,
        description="Data retention period in days"
    )
    
    # === VERSION INFO ===
    version: str = Field(
        default="2025.7.15",
        description="Current version - July 15, 2025"
    )
    upgrade_date: str = Field(
        default="July 15, 2025",
        description="Last upgrade date"
    )
    
    @validator('env')
    def validate_env(cls, v):
        if v not in ['development', 'production', 'testing']:
            raise ValueError('env must be one of: development, production, testing')
        return v
    
    @validator('profit_target_percent', 'stop_loss_percent')
    def validate_percentages(cls, v):
        if v <= 0:
            raise ValueError('Percentage values must be positive')
        return v
    
    @validator('max_concurrent_bots')
    def validate_max_bots(cls, v):
        if v < 1:
            raise ValueError('Must have at least 1 concurrent bot')
        return v
    
    @validator('preferred_ai_provider')
    def validate_ai_provider(cls, v):
        if v not in ['grok4', 'openai', 'anthropic', 'google']:
            raise ValueError('AI provider must be one of: grok4, openai, anthropic, google')
        return v
    
    def get_active_binance_config(self) -> Dict[str, str]:
        """Get active Binance configuration"""
        if self.use_testnet:
            return {
                'api_key': self.testnet_api_key,
                'secret_key': self.testnet_secret_key.get_secret_value(),
                'base_url': self.testnet_base_url
            }
        else:
            return {
                'api_key': self.api_key,
                'secret_key': self.secret_key.get_secret_value(),
                'base_url': 'https://api.binance.com'
            }
    
    def get_active_ai_config(self) -> Dict[str, Any]:
        """Get active AI provider configuration - prioritizes Grok 4"""
        config_map = {
            'grok4': {
                'api_key': self.xai_api_key.get_secret_value(),
                'model': self.xai_model,
                'base_url': self.xai_base_url,
                'provider_type': 'grok4'
            },
            'openai': {
                'api_key': self.openai_api_key.get_secret_value() if self.openai_api_key else None,
                'model': self.openai_model,
                'max_tokens': self.openai_max_tokens,
                'provider_type': 'openai'
            },
            'anthropic': {
                'api_key': self.anthropic_api_key.get_secret_value() if self.anthropic_api_key else None,
                'model': self.anthropic_model,
                'provider_type': 'anthropic'
            },
            'google': {
                'api_key': self.google_api_key.get_secret_value() if self.google_api_key else None,
                'model': self.google_model,
                'provider_type': 'google'
            }
        }
        return config_map.get(self.preferred_ai_provider, config_map['grok4'])
    
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.env == 'production'
    
    def is_development(self) -> bool:
        """Check if running in development"""
        return self.env == 'development'
    
    def validate(self) -> bool:
        """Validate configuration"""
        try:
            # Check required API keys
            if self.use_testnet:
                if not self.testnet_api_key or not self.testnet_secret_key.get_secret_value():
                    print("❌ Testnet API credentials required")
                    # return False # Disabled for analysis-only mode
            else:
                if not self.api_key or not self.secret_key.get_secret_value():
                    print("❌ Mainnet API credentials required")
                    # return False # Disabled for analysis-only mode
            
            # Check Grok 4 API key (primary requirement)
            grok4_key = self.xai_api_key.get_secret_value()
            if not grok4_key or len(grok4_key) < 10:
                print("❌ Grok 4 API key required (primary AI provider)")
                return False
            
            # Check CMC API Key
            cmc_key = self.coinmarketcap_api_key.get_secret_value()
            if not cmc_key or len(cmc_key) < 10:
                print("❌ CoinMarketCap API key is required.")
                return False

            print("✅ Configuration validation passed")
            return True
            
        except Exception as e:
            print(f"❌ Configuration validation failed: {e}")
            return False
    
    def display_config(self):
        """Display current configuration"""
        print("\n" + "="*70)
        print("🤖 HYDRA TRADING BOT - JULY 2025 CONFIGURATION")
        print("🤖 Optimized for Grok 4 AI Integration")
        print("="*70)
        print(f"📅 Current Date: July 15, 2025")
        print(f"📈 Version: {self.version}")
        print(f"🌍 Environment: {self.env.upper()}")
        print(f"🔧 Debug Mode: {'ON' if self.debug else 'OFF'}")
        print(f"🤖 Primary AI: {self.preferred_ai_provider.upper()} (Grok 4 Optimized)")
        print(f"📊 Data Source: {self.active_data_source.upper()}")
        print(f"🌐 Web Port: {self.web_port}")
        print(f"🚀 Last Upgrade: {self.upgrade_date}")
        print("="*70)
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = 'ignore'
            
# Create config instance
config = ModernBotConfig()

print(f"🔧 Configuration loaded: {config.__class__.__name__} (July 15, 2025)")
print(f"🤖 Primary AI Provider: Grok 4")
if hasattr(config, 'validate'):
    config.validate()

# ==============================================================================
# === MASTER COIN LIST FOR ANALYSIS - Provided by User ===
# ==============================================================================
# This list contains all the coins the user wants to focus on for analysis.
# The system will only track and analyze cryptocurrencies from this list.
TARGET_COINS = sorted(list(set([
    "BTC", "ETH", "XRP", "USDT", "BNB", "SOL", "USDC", "DOGE", "TRX", "STETH",
    "ADA", "HYPE", "WBTC", "SUI", "XLM", "WSTETH", "LINK", "BCH", "HBAR", "AVAX",
    "WEETH", "LEO", "SHIB", "TON", "WETH", "LTC", "USDS", "BSC-USD", "WBT", "DOT",
    "CBBTC", "UNI", "USDE", "PEPE", "BGB", "AAVE", "TAO", "DAI", "PI", "CRO",
    "APT", "NEAR", "SUSDE", "ICP", "ONDO", "OKB", "ETC", "BUIDL", "JITOSOL", "ALGO",
    "MNT", "PUMP", "KAS", "BONK", "ENA", "USD1", "SEI", "VET", "ATOM", "ARB",
    "POL", "PENGU", "RENDER", "FTN", "FET", "SUSDS", "GT", "TRUMP", "WLD", "FIL",
    "LBTC", "SKY", "QNT", "BNSOL", "JLP", "JUP", "KCS", "RSETH", "FDUSD", "USDTB",
    "RETH", "SPX", "TIA", "USDT0", "NEXO", "IP", "INJ", "STX", "XDC", "FARTCOIN",
    "FLR", "OP", "METH", "OSETH", "S", "SOLVBTC", "VIRTUAL", "WIF", "EZETH", "LSETH",
    "CRV", "IMX", "GRT", "FLOKI", "PAXG", "SYRUPUSDC", "CLBTC", "WBNB", "KAIA", "A",
    "IOTA", "JUPSOL", "PYUSD", "CAKE", "THETA", "XAUT", "MSOL", "LDO", "GALA", "ENS",
    "JASMY", "RAY", "SAND", "TKX", "AERO", "USTB", "PYTH", "OUSG", "SAROS", "M",
    "XTZ", "CMETH", "BTT", "SUPEROETH", "USDX", "MORPHO", "WAL", "USDF", "CGETH.HASHKEY",
    "MOG", "XCN", "FLOW", "USDY", "TBTC", "MANA", "TEL", "AB", "USD0", "XSOLVBTC",
    "HNT", "BRETT", "WHYPE", "CORE", "BTC.B", "RUNE", "STHYPE", "APE", "CFX", "STRK",
    "RLUSD", "USDD", "B", "TUSD", "AR", "BDX", "SYRUP", "ETHX", "RSR", "VENOM",
    "DEEP", "DYDX", "1INCH", "KAVA", "ETHFI", "COMP", "NEO", "CBETH", "AIOZ", "EIGEN",
    "EGLD", "NFT", "ZK", "TURBO", "AXS", "XEC", "DEXE"
]))) 