import logging
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

logger = logging.getLogger(__name__)
_analyzer = SentimentIntensityAnalyzer()


def analyze_sentiment(text: str) -> dict:
    """
    Classify text sentiment into Positive, Negative, or Neutral using VADER NLP.
    All outputs are explicitly labeled as AI estimates.
    """
    if not text or not text.strip():
        return {
            "label": "Neutral",
            "score": 0.0,
            "breakdown": {"pos": 0.0, "neu": 1.0, "neg": 0.0},
            "is_ai_estimate": True,
            "disclaimer": "AI estimate based on natural-language sentiment scoring.",
        }

    scores = _analyzer.polarity_scores(text)
    compound = scores["compound"]
    if compound >= 0.05:
        label = "Positive"
    elif compound <= -0.05:
        label = "Negative"
    else:
        label = "Neutral"

    return {
        "label": label,
        "score": round(compound, 4),
        "breakdown": {
            "pos": round(scores["pos"], 4),
            "neu": round(scores["neu"], 4),
            "neg": round(scores["neg"], 4),
        },
        "is_ai_estimate": True,
        "disclaimer": "AI estimate based on natural-language sentiment scoring.",
    }
