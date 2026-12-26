import asyncio
from typing import Dict, List, AsyncGenerator

from core.grok_client import GrokClient
from core.coinmarketcap_client import CoinMarketCapClient
from config import config, TARGET_COINS

class GrokAnalyzer:
    """
    Orchestrates real-time cryptocurrency analysis using Grok AI and CoinMarketCap data.
    """

    def __init__(self, cmc_client: CoinMarketCapClient):
        self.grok_client = GrokClient(api_key=config.xai_api_key.get_secret_value())
        self.cmc_client = cmc_client

    async def _analyze_single_coin(self, coin_data: Dict) -> Dict:
        """
        Performs analysis on a single coin by querying the Grok API.
        """
        symbol = coin_data.get('symbol')
        price = coin_data.get('price')
        
        prompt = f"""
        Analyze the cryptocurrency {symbol} (current price: ${price}). Provide your response as a JSON object with the following keys: "symbol", "analysis", "prediction_3h", "news".

        - "symbol": "{symbol}"
        - "analysis": A brief technical and fundamental summary. What is the current trend based on its 1h and 24h price changes?
        - "prediction_3h": Your price prediction for the next 3 hours with a primary reason.
        - "news": A summary of any recent significant news for {symbol}.
        """
        
        response = await self.grok_client.get_completion(prompt, json_mode=True)
        
        if response and isinstance(response, dict):
            return response
            
        # Fallback in case of API error or malformed response
        return {
            "symbol": symbol,
            "analysis": "Analysis from Grok is currently unavailable.",
            "prediction_3h": "Prediction unavailable.",
            "news": "News unavailable."
        }

    async def _rank_analyses(self, all_analyses: List[Dict]) -> List[Dict]:
        """
        Uses Grok to rank the analyses and provide top 3 recommendations.
        """
        prompt_summary = "\n".join([f"- {a['symbol']}: {a.get('analysis', 'N/A')} {a.get('prediction_3h', 'N/A')}" for a in all_analyses])

        prompt = f"""
        Given the following cryptocurrency analyses, select the TOP 3 most likely to rise in price in the next 3 hours. Return a JSON object with a single key "recommendations", which is a list of objects. Each object must have "symbol", "confidence" (a percentage), and "reason".

        Analyses:
        {prompt_summary}
        """
        
        response = await self.grok_client.get_completion(prompt, json_mode=True)

        if response and "recommendations" in response and isinstance(response["recommendations"], list):
            return response

        # Fallback in case of API error
        return {"recommendations": []}


    async def start_analysis(self, num_coins: int) -> AsyncGenerator[Dict, None]:
        """
        Runs the full, step-by-step analysis process and yields progress updates.
        """
        yield {"step": "1/5", "message": f"Identifying top {num_coins} coins from your list based on CoinMarketCap data..."}
        
        listings = await self.cmc_client.get_latest_listings(limit=num_coins * 2) # Fetch more to ensure we find ours
        
        # Filter against the user's master list
        target_coins_set = set(TARGET_COINS)
        
        if not listings or 'data' not in listings:
            yield {"step": "Error", "message": "Could not fetch data from CoinMarketCap."}
            return

        all_cmc_coins = listings['data']
        
        coins_to_analyze_data = [
            coin for coin in all_cmc_coins if coin.get('symbol') in target_coins_set
        ][:num_coins]
        
        if not coins_to_analyze_data:
            yield {"step": "Error", "message": "Could not find any of your target coins in the top CoinMarketCap listings."}
            return

        coin_names = [c['symbol'] for c in coins_to_analyze_data]
        yield {"step": "2/5", "message": f"Selected coins for analysis: {', '.join(coin_names)}"}
        
        all_analyses = []
        batch_size = 5 # Smaller batch size for potentially longer analysis per coin
        num_batches = (len(coins_to_analyze_data) + batch_size - 1) // batch_size

        for i in range(num_batches):
            batch_data = coins_to_analyze_data[i*batch_size : (i+1)*batch_size]
            batch_names = [c['symbol'] for c in batch_data]
            yield {"step": f"3/5 (Batch {i+1}/{num_batches})", "message": f"Analyzing batch: {', '.join(batch_names)}"}
            
            # Run analysis for the batch in parallel
            tasks = [self._analyze_single_coin(coin_data) for coin_data in batch_data]
            batch_results = await asyncio.gather(*tasks)
            all_analyses.extend(batch_results)
            
            yield {"step": f"3/5 (Batch {i+1}/{num_batches})", "message": f"Analysis complete for batch {i+1}."}

        yield {"step": "4/5", "message": "All coins analyzed. Asking Grok to rank the results and provide top recommendations..."}
        
        final_ranking = await self._rank_analyses(all_analyses)

        yield {"step": "5/5", "message": "Analysis complete! Top recommendations are ready."}
        yield {"recommendations": final_ranking.get("recommendations", [])} 