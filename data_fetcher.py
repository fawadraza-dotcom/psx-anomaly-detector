import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

class DataFetcher:
    """Fetches PSX data via Yahoo Finance using the .KA (Karachi) suffix."""
    
    @staticmethod
    def get_symbol_data(symbol: str, days: int = 60) -> pd.DataFrame:
        """
        Fetches historical data for a symbol and returns a formatted DataFrame.
        """
        # Ensure the suffix is added for PSX symbols
        ticker_symbol = symbol.upper()
        if not ticker_symbol.endswith('.KA'):
            ticker_symbol += '.KA'
            
        try:
            ticker = yf.Ticker(ticker_symbol)
            # Use '1mo' or '3mo' for enough data
            df = ticker.history(period='3mo')
            
            if df is None or df.empty:
                raise ValueError(f"No active trading data found for {ticker_symbol}. It might be delisted or inactive.")
            
            # Reset index to get Date as a column
            df = df.reset_index()
            
            # Standardize column names for TacticalEngine
            df.columns = [c.lower() for c in df.columns]
            
            # Map Yahoo Finance names to our internal names if needed
            # yfinance: date, open, high, low, close, volume, dividends, stock splits
            df['symbol'] = symbol.upper()
            
            # Ensure we have at least 2 days of data
            if len(df) < 2:
                raise ValueError(f"Insufficient data points for {ticker_symbol} to run analysis.")
                
            return df[['date', 'symbol', 'close', 'volume', 'high', 'low']]
            
        except Exception as e:
            print(f"Error fetching data for {ticker_symbol}: {str(e)}")
            raise

if __name__ == "__main__":
    # Test fetcher
    try:
        data = DataFetcher.get_symbol_data("LUCK")
        print(data.head())
    except Exception as e:
        print("Test failed:", e)
