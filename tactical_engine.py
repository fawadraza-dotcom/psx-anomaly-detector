import pandas as pd
import numpy as np
from dataclasses import dataclass
from typing import List, Dict, Optional

@dataclass
class AnomalySignal:
    symbol: str
    date: str
    score: float
    classification: str
    rationale: str
    summary: str
    metrics: Dict[str, float]

class AnomalyDetector:
    """Calculates various anomaly scores for a given stock's historical data."""
    
    @staticmethod
    def volume_spike_score(df: pd.DataFrame, window: int = 20) -> float:
        """Score based on volume compared to its moving average."""
        if len(df) < 2: return 0.0
        avg_vol = df['volume'].iloc[:-1].tail(window).mean()
        curr_vol = df['volume'].iloc[-1]
        if avg_vol == 0: return 0.0
        ratio = curr_vol / avg_vol
        return min(ratio / 3.0, 1.0) # Cap at 1.0, 3x volume is a strong signal

    @staticmethod
    def price_displacement_score(df: pd.DataFrame) -> float:
        """Score based on price % change."""
        if len(df) < 2: return 0.0
        prev_close = df['close'].iloc[-2]
        curr_close = df['close'].iloc[-1]
        change = abs((curr_close - prev_close) / prev_close)
        return min(change / 0.05, 1.0) # Cap at 1.0, 5% move is strong

    @staticmethod
    def range_expansion_score(df: pd.DataFrame, window: int = 20) -> float:
        """Score based on daily range vs average range."""
        if len(df) < 2: return 0.0
        ranges = df['high'] - df['low']
        avg_range = ranges.iloc[:-1].tail(window).mean()
        curr_range = ranges.iloc[-1]
        if avg_range == 0: return 0.0
        ratio = curr_range / avg_range
        return min(ratio / 2.0, 1.0) # Cap at 1.0, 2x range is strong

class TacticalEngine:
    """Aggregates anomaly scores and classifies trading signals."""
    
    def __init__(self, weights: Optional[Dict[str, float]] = None):
        self.weights = weights or {
            'volume': 0.4,
            'price': 0.4,
            'range': 0.2
        }

    def evaluate(self, df: pd.DataFrame, symbol: str) -> AnomalySignal:
        """Evaluates a single symbol for anomalies and basic technicals."""
        df = df.sort_values('date')
        
        # Core Anomaly Scores
        v_score = AnomalyDetector.volume_spike_score(df)
        p_score = AnomalyDetector.price_displacement_score(df)
        r_score = AnomalyDetector.range_expansion_score(df)
        
        # Technical Indicators
        df['ma20'] = df['close'].rolling(window=20).mean()
        df['ma50'] = df['close'].rolling(window=50).mean()
        
        curr_price = df['close'].iloc[-1]
        ma20 = df['ma20'].iloc[-1]
        ma50 = df['ma50'].iloc[-1]
        
        # Simple RSI calculation
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs.iloc[-1]))
        
        total_score = (
            v_score * self.weights['volume'] +
            p_score * self.weights['price'] +
            r_score * self.weights['range']
        ) * 100
        
        classification = "Ignore"
        if total_score > 70:
            classification = "High Conviction"
        elif total_score > 40:
            classification = "Watchlist"
        elif total_score > 20:
            classification = "Low Score"
            
        rationale = self._generate_rationale(v_score, p_score, r_score)
        summary = self._generate_detailed_summary(symbol, curr_price, ma20, ma50, rsi, total_score)
        
        return AnomalySignal(
            symbol=symbol,
            date=str(df['date'].iloc[-1]),
            score=round(total_score, 2),
            classification=classification,
            rationale=rationale,
            summary=summary,
            metrics={
                'Volume Spike': round(v_score, 2),
                'Price Displacement': round(p_score, 2),
                'Range Expansion': round(r_score, 2),
                'RSI': round(rsi, 2) if not pd.isna(rsi) else 50,
                'MA20': round(ma20, 2) if not pd.isna(ma20) else 0,
                'MA50': round(ma50, 2) if not pd.isna(ma50) else 0
            }
        )

    def _generate_detailed_summary(self, symbol, price, ma20, ma50, rsi, score) -> str:
        trend = "Bullish" if price > ma20 > ma50 else "Bearish" if price < ma20 < ma50 else "Neutral/Consolidating"
        strength = "Strong" if score > 60 else "Moderate" if score > 30 else "Weak"
        
        outlook = ""
        if rsi > 70: outlook = "Overbought - expect a potential pullback."
        elif rsi < 30: outlook = "Oversold - potential for a bounce."
        else: outlook = "Price is in a stable range."
        
        recommendation = "HOLD"
        if score > 50 and trend == "Bullish": recommendation = "BUY"
        elif score > 70: recommendation = "STRONG BUY (Speculative)"
        elif trend == "Bearish" and score < 20: recommendation = "SELL/AVOID"
        
        return f"Outlook: {trend} trend with {strength} anomaly conviction. {outlook} Recommended Action: {recommendation}."

    def _generate_rationale(self, v, p, r) -> str:
        reasons = []
        if v > 0.6: reasons.append("Significant volume surge")
        if p > 0.6: reasons.append("Sharp price movement")
        if r > 0.6: reasons.append("Abnormal range expansion")
        
        if not reasons:
            return "No significant anomalies detected."
        return " & ".join(reasons) + "."

def run_analysis(csv_path: str) -> List[AnomalySignal]:
    """Helper to run analysis on a CSV file."""
    df = pd.read_csv(csv_path)
    # Required columns: date, symbol, close, volume, high, low
    signals = []
    engine = TacticalEngine()
    
    for symbol in df['symbol'].unique():
        symbol_df = df[df['symbol'] == symbol]
        if len(symbol_df) >= 2:
            signal = engine.evaluate(symbol_df, symbol)
            signals.append(signal)
            
    return sorted(signals, key=lambda x: x.score, reverse=True)
