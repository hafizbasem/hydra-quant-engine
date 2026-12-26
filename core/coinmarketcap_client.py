import aiohttp
from typing import List, Dict, Optional

class CoinMarketCapClient:
    """
    Client for interacting with the CoinMarketCap API.
    """
    def __init__(self, api_key: str):
        self._api_key = api_key
        self._base_url = "https://pro-api.coinmarketcap.com/v1/cryptocurrency/"
        self._headers = {
            'Accepts': 'application/json',
            'X-CMC_PRO_API_KEY': self._api_key,
        }

    async def get_latest_listings(self, limit: int = 100) -> Optional[Dict]:
        """
        Fetches the latest listings from CoinMarketCap.
        """
        url = self._base_url + "listings/latest"
        parameters = {
            'start': '1',
            'limit': str(limit),
            'convert': 'USD'
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self._headers, params=parameters) as response:
                    response.raise_for_status()  # Raise HTTPError for bad responses (4xx or 5xx)
                    return await response.json()
        except aiohttp.ClientError as e:
            print(f"Error fetching data from CoinMarketCap: {e}")
            return None 