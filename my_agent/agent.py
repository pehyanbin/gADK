import requests
import yfinance as yf
from duckduckgo_search import DDGS  # <-- New Import
from google.adk.agents import Agent
# Removed: from google.adk.tools import google_search

# ==========================================
# 1. Define Custom Real-Time Tools
# ==========================================

def web_search(query: str) -> str:
    """Searches the web for real-time information, news, and general knowledge.
    Args:
        query: The specific search query to look up.
    """
    try:
        results = DDGS().text(query, max_results=3)
        return str(results)
    except Exception as e:
        return f"Error performing web search: {str(e)}"

def get_exchange_rate(currency_from: str = "USD", currency_to: str = "EUR") -> dict:
    """Retrieves the latest exchange rate between two currencies.
    Args:
        currency_from: Base currency (3-letter code, e.g., 'USD').
        currency_to: Target currency (3-letter code, e.g., 'EUR').
    """
    url = f"https://api.frankfurter.app/latest?from={currency_from}&to={currency_to}"
    response = requests.get(url, timeout=10)
    if response.status_code == 200:
        return response.json()
    return {"error": "Could not fetch exchange rate"}

def get_stock_price(ticker: str) -> dict:
    """Retrieves the real-time stock price for a given ticker symbol.
    Args:
        ticker: The stock ticker symbol (e.g., 'AAPL', 'GOOGL').
    """
    stock = yf.Ticker(ticker)
    info = stock.info
    price = info.get("currentPrice", info.get("regularMarketPrice"))
    if price:
        return {"ticker": ticker, "price": price, "currency": info.get("currency", "USD")}
    return {"error": f"Could not fetch price for ticker {ticker}"}

def get_weather(location: str) -> dict:
    """Retrieves the current weather conditions for a specific location.
    Args:
        location: The city name (e.g., 'London', 'Tokyo').
    """
    url = f"https://wttr.in/{location}?format=j1"
    response = requests.get(url, timeout=10)
    if response.status_code == 200:
        data = response.json()
        current = data['current_condition'][0]
        return {
            "location": location,
            "temperature_C": current['temp_C'],
            "temperature_F": current['temp_F'],
            "condition": current['weatherDesc'][0]['value']
        }
    return {"error": "Could not fetch weather data"}

# ==========================================
# 2. Define the Agent
# ==========================================

instruction = """
You are a highly capable real-time data assistant. 
You are equipped with tools to answer questions using live data:
1. 'web_search': Use this for general real-time web searches and fetching the latest news.
2. 'get_weather': Use this to get current weather conditions for a specific city.
3. 'get_stock_price': Use this to get live stock market prices.
4. 'get_exchange_rate': Use this to calculate currency conversion rates.

Always use the appropriate tool before answering a user's prompt. 
Summarize the tool's output into a concise, natural, and friendly text response.
"""

# Instantiate the ADK Agent
root_agent = Agent(
    model='gemini-2.5-flash', # Or gemini-3.0-flash if you have access
    name='real_time_agent',
    description="An agent equipped with web, news, weather, stock, and currency tools.",
    instruction=instruction,
    # Notice we replaced google_search with our custom web_search
    tools=[web_search, get_weather, get_stock_price, get_exchange_rate] 
)