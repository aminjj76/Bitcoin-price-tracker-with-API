"""
Bitcoin API Client - Simple Version
This file shows how to connect to an API and get Bitcoin price data.

What this teaches you:
1. How to make HTTP requests to websites
2. How to handle API responses
3. How to work with JSON data
4. How to handle errors gracefully

Perfect for beginners learning about APIs!
"""

import requests
import json
from datetime import datetime


class BitcoinAPIClient:
    """
    This class talks to the CoinGecko website to get Bitcoin prices.
    Think of it like a messenger that goes to the website and brings back data.
    """
    
    def __init__(self):
        """
        Set up our API client when we create it.
        This is like preparing our messenger for the journey.
        """
        # The website address where we get Bitcoin data
        self.base_url = "https://api.coingecko.com/api/v3"
        
        # Create a session (like a reusable connection)
        self.session = requests.Session()
        
        # Tell the website who we are (this is polite!)
        self.session.headers.update({
            'User-Agent': 'Bitcoin-Price-Tracker/1.0'
        })
    
    def get_current_price(self, currency="usd"):
        """
        Get the current Bitcoin price in the currency you want.
        
        currency: What money type you want (usd, irr, eur, etc.)
        returns: A dictionary with price data, or None if there's an error
        """
        try:
            # Step 1: Build the website address we want to visit
            url = f"{self.base_url}/simple/price"
            
            # Step 2: Tell the website what we want
            params = {
                'ids': 'bitcoin',  # We want Bitcoin data
                'vs_currencies': currency,  # In this currency
                'include_24hr_change': 'true',  # Also give us 24-hour change
                'include_24hr_vol': 'true',  # And 24-hour volume
                'include_market_cap': 'true'  # And market cap
            }
            
            # Step 3: Make the request to the website
            # We wait up to 10 seconds for a response
            response = self.session.get(url, params=params, timeout=10)
            
            # Step 4: Check if the request was successful
            response.raise_for_status()
            
            # Step 5: Convert the response to Python data
            data = response.json()
            
            # Step 6: Check if we got Bitcoin data back
            if 'bitcoin' in data:
                # Step 7: Return the data in a nice format
                return {
                    'price': data['bitcoin'].get(currency, 0),  # Current price
                    'change_24h': data['bitcoin'].get(f'{currency}_24h_change', 0),  # 24h change
                    'volume_24h': data['bitcoin'].get(f'{currency}_24h_vol', 0),  # 24h volume
                    'market_cap': data['bitcoin'].get(f'{currency}_market_cap', 0),  # Market cap
                    'timestamp': datetime.now().isoformat()  # When we got this data
                }
            
            # If we didn't get Bitcoin data, return None
            return None
            
        except requests.RequestException as e:
            # If there's a problem with the internet connection
            print(f"Network error: {e}")
            return None
        except Exception as e:
            # If there's any other unexpected problem
            print(f"Unexpected error: {e}")
            return None
    
    def get_percentage_changes(self, currency="usd"):
        """
        Get how much Bitcoin price changed over different time periods.
        
        currency: What money type you want
        returns: A dictionary with percentage changes, or None if there's an error
        """
        try:
            # Step 1: Build the website address for historical data
            url = f"{self.base_url}/coins/bitcoin/market_chart"
            
            # Step 2: We need to get 1 year of data to calculate all changes
            params = {
                'vs_currency': currency,
                'days': 365,  # Get 1 year of data
                'interval': 'daily'  # Get daily data points
            }
            
            # Step 3: Make the request
            response = self.session.get(url, params=params, timeout=15)
            response.raise_for_status()
            
            # Step 4: Convert response to Python data
            data = response.json()
            prices = data.get('prices', [])
            
            # Step 5: Check if we got any data
            if not prices:
                return None
            
            # Step 6: Get the current price (most recent)
            current_price = prices[-1][1]
            
            # Step 7: Calculate percentage changes for different periods
            changes = {}
            
            # Define the time periods we want (in days)
            periods = {
                '1_week': 7,
                '1_month': 30,
                '2_months': 60,
                '3_months': 90,
                '6_months': 180,
                '1_year': 365
            }
            
            # Step 8: Calculate change for each period
            for period_name, days in periods.items():
                if len(prices) >= days:
                    # Get the price from 'days' ago
                    old_price = prices[-days][1]
                    
                    # Calculate percentage change
                    # Formula: ((new_price - old_price) / old_price) * 100
                    change_percent = ((current_price - old_price) / old_price) * 100
                    changes[period_name] = round(change_percent, 2)
                else:
                    # If we don't have enough data, set to 0
                    changes[period_name] = 0
            
            return changes
            
        except requests.RequestException as e:
            print(f"Network error getting percentage changes: {e}")
            return None
        except Exception as e:
            print(f"Unexpected error getting percentage changes: {e}")
            return None
    
    def get_historical_data(self, currency="usd", days=30):
        """
        Get historical Bitcoin price data (prices from the past).
        
        currency: What money type you want
        days: How many days of data you want
        returns: A list of price data, or None if there's an error
        """
        try:
            # Step 1: Build the website address
            url = f"{self.base_url}/coins/bitcoin/market_chart"
            
            # Step 2: Tell the website what we want
            params = {
                'vs_currency': currency,
                'days': days,
                'interval': 'daily' if days > 90 else 'hourly'  # Use daily for long periods
            }
            
            # Step 3: Make the request
            response = self.session.get(url, params=params, timeout=15)
            response.raise_for_status()
            
            # Step 4: Convert response to Python data
            data = response.json()
            historical_data = []
            
            # Step 5: Convert each price point to our format
            for price_point in data.get('prices', []):
                timestamp, price = price_point
                historical_data.append({
                    'timestamp': datetime.fromtimestamp(timestamp / 1000),  # Convert to readable date
                    'price': price
                })
            
            return historical_data
            
        except requests.RequestException as e:
            print(f"Network error getting historical data: {e}")
            return None
        except Exception as e:
            print(f"Unexpected error getting historical data: {e}")
            return None
    
    def get_supported_currencies(self):
        """
        Get a list of all the money types we can get Bitcoin prices in.
        
        returns: A list of currency codes
        """
        return ['usd', 'irr', 'eur', 'gbp', 'jpy', 'cad', 'aud', 'chf', 'cny']
    
    def test_connection(self):
        """
        Test if we can connect to the CoinGecko website.
        
        returns: True if connection works, False if it doesn't
        """
        try:
            # Try to connect to the website's ping endpoint
            response = self.session.get(f"{self.base_url}/ping", timeout=5)
            return response.status_code == 200
        except:
            return False 