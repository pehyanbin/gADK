Building an AI agent that can fetch real-time data using the **Google Agent Development Kit (ADK)** is an excellent way to see how standard Python functions can be transformed into intelligent, autonomous tools. 

In this tutorial, we will build a **Real-Time Data Assistant**. We will equip the agent with the built-in `google_search` tool (to handle web searches and the latest news) and write custom Python tools for fetching live weather, stock prices, and currency exchange rates using free public APIs.

---

### Prerequisites
1. **Python 3.10+** installed on your machine.
2. A **Gemini API Key** (You can get a free one from Google AI Studio).

### Step 1: Set Up Your Environment
First, create a new directory for your project and set up a Python virtual environment to keep your dependencies isolated.

```bash
mkdir real_time_agent
cd real_time_agent
python -m venv .venv

# Activate the virtual environment
# On Mac/Linux:
source .venv/bin/activate
# On Windows:
# .venv\Scripts\activate

# Install Google ADK and the libraries we need for our custom tools
pip install google-adk yfinance requests
```

### Step 2: Scaffold the ADK Project
Google ADK includes a command-line interface (CLI) that makes it easy to scaffold a new project. 

Run the following command in your terminal:
```bash
adk create my_agent
cd my_agent
```
This will generate a basic project structure containing an `agent.py` file (where your logic goes) and an `.env` file (for your secrets).

### Step 3: Configure Your API Key
Open the newly created `.env` file and add your Google Gemini API key:
```env
GOOGLE_API_KEY="your_actual_api_key_here"
```

### Step 4: Write the Tools and Agent Logic
Open the `agent.py` file. We are going to replace the default code with our custom tools and agent definition. 

Google ADK treats any standard Python function with type hints and a docstring as a tool. We will use `requests` to call free APIs for weather and currency, `yfinance` for stocks, and ADK's native `google_search` tool for web and news.

Paste the following code into your `agent.py`:

```python
import requests
import yfinance as yf
from google.adk.agents import Agent
from google.adk.tools import google_search

# ==========================================
# 1. Define Custom Real-Time Tools
# ==========================================

def get_exchange_rate(currency_from: str = "USD", currency_to: str = "EUR") -> dict:
    """Retrieves the latest exchange rate between two currencies.
    Args:
        currency_from: Base currency (3-letter code, e.g., 'USD').
        currency_to: Target currency (3-letter code, e.g., 'EUR').
    """
    url = f"https://api.frankfurter.app/latest?from={currency_from}&to={currency_to}"
    response = requests.get(url)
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
    response = requests.get(url)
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

# Give the agent a strict persona and tell it how to use its tools
instruction = """
You are a highly capable real-time data assistant. 
You are equipped with tools to answer questions using live data:
1. 'google_search': Use this for general real-time web searches and fetching the latest news.
2. 'get_weather': Use this to get current weather conditions for a specific city.
3. 'get_stock_price': Use this to get live stock market prices.
4. 'get_exchange_rate': Use this to calculate currency conversion rates.

Always use the appropriate tool before answering a user's prompt. 
Summarize the tool's JSON output into a concise, natural, and friendly text response.
"""

# Instantiate the ADK Agent
root_agent = Agent(
    model='gemini-2.5-flash', # Or another supported model
    name='real_time_agent',
    description="An agent equipped with web, news, weather, stock, and currency tools.",
    instruction=instruction,
    tools=[google_search, get_weather, get_stock_price, get_exchange_rate]
)
```

### Step 5: Run and Test Your Agent Locally
One of the best features of Google ADK is its built-in local Developer UI. Instead of writing custom chat loops in your terminal, you can spin up a web server.

From the root of your `my_agent` directory, run:
```bash
adk web --port 8000
```

**How to interact with it:**
1. Open your browser and navigate to **http://localhost:8000**.
2. In the top-left dropdown, select your agent (`real_time_agent`).
3. Start chatting! 

Here are a few prompts you can try to see the tools in action:
* *"What is the latest news regarding AI models today?"* (Triggers the `google_search` tool)
* *"Should I wear a jacket in New York right now?"* (Triggers the `get_weather` tool)
* *"How is Apple's stock performing today?"* (Triggers the `get_stock_price` tool)
* *"If I have 500 USD, how many Japanese Yen will I get?"* (Triggers the `get_exchange_rate` tool)
* *"What is the current temperature in Seattle, and how much would 1 share of Microsoft cost me in Euros?"* (Triggers **three** tools sequentially: Weather, Stock, and Currency tools!)

### How it Works Under the Hood
When you ask the agent a question, the LLM evaluates your prompt against the descriptions of the provided tools. If it decides it needs external data, ADK pauses the LLM generation, securely executes your local Python function (e.g., `get_stock_price('AAPL')`), retrieves the JSON response, injects it back into the LLM's context window, and ultimately generates a fluent, natural language answer.