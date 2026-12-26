import asyncio
import json
import aiohttp
from typing import Dict, List, Optional, Any
from datetime import datetime
from utils.logger import setup_logger

class GrokClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.x.ai/v1/chat/completions"
        self.logger = setup_logger(self.__class__.__name__)
        self.logger.info("✅ تم تهيئة Grok client بنجاح")

    async def get_completion(self, prompt: str, json_mode: bool = False) -> Optional[Dict]:
        """
        Sends a prompt to the Grok API and returns the parsed JSON response.
        """
        self.logger.info(f"Sending prompt to Grok API... (JSON mode: {json_mode})")
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

        system_content = "You are a professional cryptocurrency analyst. Provide concise, data-driven insights."
        if json_mode:
            system_content += " You must return responses in JSON format only."

        data = {
            "messages": [
                {"role": "system", "content": system_content},
                {"role": "user", "content": prompt}
            ],
            "model": "grok-4-0709",
            "temperature": 0.5,
        }
        if json_mode:
            data["response_format"] = {"type": "json_object"}

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(self.base_url, headers=headers, json=data, timeout=90) as response:
                    if response.status == 200:
                        result = await response.json()
                        content = result['choices'][0]['message']['content']

                        if json_mode:
                            # In JSON mode, the content should already be a valid JSON string
                            return json.loads(content)
                        else:
                            # For text mode, we can wrap it in a dictionary
                            return {"text_response": content}
                    else:
                        error_text = await response.text()
                        self.logger.error(f"Grok API request failed with status {response.status}: {error_text}")
                        return None
        except Exception as e:
            self.logger.error(f"An exception occurred while calling Grok API: {e}")
            return None

    async def analyze_market(self, symbols: List[str]) -> Optional[List[Dict[str, Any]]]:
        """تحليل السوق باستخدام Grok AI"""
        try:
            self.logger.info("🔍 بدء تحليل السوق باستخدام Grok...")

            # الحصول على أفضل 50 عملة من Binance
            from core.binance_client import BinanceClient
            binance = BinanceClient()

            top_50_data = await binance.get_top_50_symbols()

            # جمع بيانات الأسعار التفصيلية لكل عملة
            market_data_detailed = []
            for coin in top_50_data[:50]:
                price_history = await binance.get_price_history(coin['symbol'])
                market_data_detailed.append({
                    'symbol': coin['symbol'],
                    'current_price': coin['price'],
                    'change_24h': coin['change_24h'],
                    'volume_24h': coin['volume_24h'],
                    **price_history
                })

            # تحضير البيانات للتحليل
            market_summary = "\n".join([
                f"- {d['symbol']}: Price ${d['current_price']:.8f}, "
                f"24h Change: {d['change_24h']:.2f}%, "
                f"Volume: ${d['volume_24h']:,.0f}, "
                f"24h High/Low: ${d.get('high_24h', 0):.8f}/${d.get('low_24h', 0):.8f}"
                for d in market_data_detailed
            ])

            prompt = f"""Conduct an exhaustive, professional, and real-time analysis of the cryptocurrency market exclusively on the Binance exchange platform. Your objective is to meticulously identify cryptocurrencies that, at this precise moment in time (as of the exact second of analysis), have demonstrably ceased their downward trend and are on the verge of initiating an upward trajectory. These selections must be ideally suited for immediate entry via a spot grid bot strategy, with the potential to yield a profit margin of 1% to 2% within a timeframe of one to three hours from now. All recommended cryptocurrencies must be verifiably listed and actively tradable on Binance, with no exceptions.

Current timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC

Here are the TOP 50 cryptocurrencies by volume on Binance with their current data:
{market_summary}

To ensure the highest standards of rigor and reliability, perform an in-depth, multi-layered research process encompassing all 50 cryptocurrencies listed above. Base your evaluation on:
1. Technical indicators (RSI, MACD, Bollinger Bands, Fibonacci retracements, volume profile)
2. Price action patterns (hammer candlesticks, bullish divergences, support level bounces)
3. Volume analysis (increasing buy volume, accumulation patterns)
4. Market microstructure (order book depth, bid-ask spread)
5. Correlation analysis with BTC and overall market sentiment

Your analytical process must be methodical:
- Begin with a broad scan of all 50 assets
- Filter those showing reversal signals
- Focus on moderate volatility suitable for grid bots
- Ensure high liquidity (minimum $10M daily volume)
- Confirm reversal on multiple timeframes (1m, 5m, 15m)

Select the TOP 3 cryptocurrencies that best fit the criteria. For each cryptocurrency, provide:

1. **Hyper-precise current price** (8 decimal places for small coins, 2 for BTC)
2. **3-hour price projections:**
   - Maximum high (with probability percentage)
   - Minimum low (with support level analysis)
3. **1-hour price projections:**
   - Maximum high (with resistance levels)
   - Minimum low (with risk assessment)
4. **Historical verification (all values triple-checked):**
   - Past 1h: highest/lowest
   - Past 2h: highest/lowest
   - Past 3h: highest/lowest
   - Past 24h: highest/lowest
5. **Optimized Grid Bot Configuration:**
   - Upper price limit (based on 3h projection)
   - Lower price limit (based on support levels)
   - Number of grids: 10 (for better capital efficiency with 200 USDT)
   - Investment amount: 200 USDT
   - Profit per grid: 0.15%
   - Stop loss: -0.7% from entry
   - Take profit: +0.4% total profit

Return ONLY a JSON response in this exact format:
{{
  "analysis_timestamp": "{datetime.now().isoformat()}",
  "market_overview": "Brief 2-sentence market condition summary",
  "recommendations": [
    {{
      "rank": 1,
      "symbol": "SYMBOLUSDT",
      "current_price": 0.00000000,
      "confidence_level": 85,
      "price_metrics": {{
        "high_3h": 0.00,
        "low_3h": 0.00,
        "high_1h": 0.00,
        "low_1h": 0.00,
        "past_high_1h": 0.00,
        "past_low_1h": 0.00,
        "past_high_2h": 0.00,
        "past_low_2h": 0.00,
        "past_high_3h": 0.00,
        "past_low_3h": 0.00,
        "past_high_24h": 0.00,
        "past_low_24h": 0.00
      }},
      "grid_bot_config": {{
        "upper_limit": 0.00,
        "lower_limit": 0.00,
        "grid_count": 10,
        "investment_amount": 200,
        "profit_per_grid": 0.15,
        "stop_loss": 0.00,
        "take_profit": 0.00
      }},
      "analysis_reasoning": "Detailed 3-sentence explanation"
    }}
  ]
}}"""

            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            }

            data = {
                "messages": [
                    {
                        "role": "system",
                        "content": "أنت محلل عملات رقمية محترف متخصص في تحليل السوق وتحديد فرص التداول المربحة. قم بإرجاع النتائج بصيغة JSON فقط."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "model": "grok-4-0709",
                "stream": False,
                "temperature": 0.7
            }

            # محاولة الاتصال مع إعادة المحاولة
            for attempt in range(3):
                try:
                    async with aiohttp.ClientSession() as session:
                        async with session.post(self.base_url, headers=headers, json=data) as response:
                            if response.status == 200:
                                result = await response.json()

                                # استخراج المحتوى من الرد
                                content = result['choices'][0]['message']['content']

                                # محاولة تحليل JSON من المحتوى
                                try:
                                    # تنظيف المحتوى من أي نص إضافي
                                    if '```json' in content:
                                        content = content.split('```json')[1].split('```')[0].strip()
                                    elif '```' in content:
                                        content = content.split('```')[1].split('```')[0].strip()

                                    analysis = json.loads(content)

                                    if 'recommendations' in analysis and len(analysis['recommendations']) > 0:
                                        self.logger.info(f"✅ تم الحصول على {len(analysis['recommendations'])} توصيات من Grok")
                                        return analysis['recommendations']
                                    else:
                                        self.logger.warning("⚠️ لم يتم الحصول على توصيات من Grok")
                                        return None

                                except json.JSONDecodeError as e:
                                    self.logger.error(f"❌ خطأ في تحليل JSON: {str(e)}")
                                    self.logger.debug(f"المحتوى: {content[:500]}...")
                                    return None

                            else:
                                error_text = await response.text()
                                self.logger.warning(f"⚠️ محاولة {attempt + 1}/3 فشلت: {response.status} {error_text}")

                except Exception as e:
                    self.logger.warning(f"⚠️ محاولة {attempt + 1}/3 فشلت: {str(e)}")

                if attempt < 2:
                    await asyncio.sleep(2)

            self.logger.error("❌ فشلت جميع المحاولات")
            return None

        except Exception as e:
            self.logger.error(f"❌ خطأ في تحليل السوق: {str(e)}")
            return None 