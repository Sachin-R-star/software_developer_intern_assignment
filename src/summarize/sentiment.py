import re
from typing import Dict, Any, List, Tuple


class FinancialSentimentAnalyzer:
    """
    Bonus: Analyzes management tone and financial sentiment in corporate earnings calls.
    Uses Loughran-McDonald & Wall Street financial domain lexicons.
    """

    BULLISH_WORDS = [
        "robust", "strong", "accelerating", "acceleration", "growth",
        "outperformance", "expansion", "record", "optimistic", "tailwinds",
        "momentum", "healthy", "traction", "gain", "upside", "resilient",
        "improving", "exceeded", "beating", "confident", "disciplined",
        "operating leverage", "margin expansion", "deal wins", "pipeline",
    ]

    CAUTIOUS_WORDS = [
        "headwinds", "slowdown", "softness", "uncertainty", "cautious",
        "challenging", "pressure", "volatility", "compression", "deferral",
        "delay", "subdued", "drag", "macroeconomic", "inflationary",
        "geopolitical", "decline", "contraction", "sluggish", "prudent",
        "muted", "downside", "margin contraction",
    ]

    @classmethod
    def analyze_tone(cls, text: str) -> Dict[str, Any]:
        """
        Calculates sentiment polarity (-1.0 to +1.0) and assigns an analyst tone.
        """
        text_lower = text.lower()

        bullish_matches = []
        for word in cls.BULLISH_WORDS:
            count = len(re.findall(r"\b" + re.escape(word) + r"\b", text_lower))
            if count > 0:
                bullish_matches.append((word, count))

        cautious_matches = []
        for word in cls.CAUTIOUS_WORDS:
            count = len(re.findall(r"\b" + re.escape(word) + r"\b", text_lower))
            if count > 0:
                cautious_matches.append((word, count))

        total_bullish = sum(c for _, c in bullish_matches)
        total_cautious = sum(c for _, c in cautious_matches)
        total_signals = total_bullish + total_cautious

        if total_signals == 0:
            score = 0.0
            tone = "Neutral"
        else:
            score = (total_bullish - total_cautious) / total_signals

        # Map score to analyst tone
        if score >= 0.40:
            tone = "Bullish"
        elif score >= 0.15:
            tone = "Moderately Bullish / Optimistic"
        elif score <= -0.30:
            tone = "Bearish / Stressed"
        elif score <= -0.10:
            tone = "Cautious / Prudent"
        else:
            tone = "Neutral / Balanced"

        return {
            "tone": tone,
            "sentiment_score": round(score, 3),
            "bullish_signals_count": total_bullish,
            "cautious_signals_count": total_cautious,
            "top_bullish_cues": [w for w, _ in sorted(bullish_matches, key=lambda x: x[1], reverse=True)[:5]],
            "top_cautious_cues": [w for w, _ in sorted(cautious_matches, key=lambda x: x[1], reverse=True)[:5]],
        }
