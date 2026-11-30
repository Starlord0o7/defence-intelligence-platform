"""Rule-based intelligence event categorisation.

Identifies intelligence domains:
- Military Activity
- Border Security
- Cyber Threats
- Public Safety
- Infrastructure
- Geopolitical Developments
- Natural Disaster & Weather
- Civil Unrest

Like analysis.py this uses keyword rules rather than an opaque black-box,
making every classification transparent and explainable with matched indicators.
"""
import re

CATEGORY_KEYWORDS = {
    "Weather": [
        "rain", "rainfall", "storm", "cyclone", "fog", "snowfall",
        "heatwave", "waterlogg", "weather", "monsoon", "wind"
    ],
    "Natural Disaster": [
        "flood", "earthquake", "landslide", "avalanche",
        "tsunami", "wildfire", "cloudburst", "drought"
    ],
    "Public Safety": [
        "advisory", "evacuat", "rescue", "emergency",
        "casualt", "injur", "residents", "relief", "shelter"
    ],
    "Infrastructure": [
        "road", "bridge", "power", "outage", "grid", "rail",
        "pipeline", "telecom", "airport", "port", "dam",
        "infrastructure", "transport"
    ],
    "Border Security": [
        "border", "infiltrat", "smuggl", "crossing",
        "patrol", "fence", "intrusion", "ceasefire", "checkpoint"
    ],
    "Military Activity": [
        "troop", "missile", "artillery", "shelling",
        "deploy", "mobiliz", "armoured", "drone",
        "exercise", "garrison", "military", "convoy", "airspace"
    ],
    "Cyber Threats": [
        "cyber", "malware", "ransomware", "phishing", "hack",
        "breach", "ddos", "network intrusion", "zero-day", "trojan", "spyware"
    ],
    "Geopolitical Developments": [
        "diplomatic", "treaty", "sanction", "summit", "embargo",
        "bilateral", "foreign ministry", "alliance", "geopolitical",
        "ambassador", "negotiation", "accord", "sovereignty"
    ],
    "Civil Unrest": [
        "protest", "riot", "curfew", "unrest", "clash",
        "demonstrat", "strike", "blockade"
    ],
}

DEFAULT_CATEGORY = "General"


def categorize(text: str) -> dict:
    """Return {"category", "scores", "matched_keywords", "explanation"}.

    Each distinct keyword counts once per category (word-start matching, so
    'troop' matches 'troops'). The highest score wins; ties go to the
    category listed first above. No match gives 'General'.
    """
    lowered = text.lower()
    scores, matched = {}, {}

    for category, words in CATEGORY_KEYWORDS.items():
        hits = [w for w in words if re.search(r"\b" + re.escape(w), lowered)]
        if hits:
            scores[category] = len(hits)
            matched[category] = hits

    if not scores:
        return {
            "category": DEFAULT_CATEGORY,
            "scores": {},
            "matched_keywords": [],
            "explanation": "No domain-specific indicators detected. Classified under default category 'General'."
        }

    best = max(scores, key=lambda c: (scores[c], -list(CATEGORY_KEYWORDS).index(c)))
    return {
        "category": best,
        "scores": scores,
        "matched_keywords": matched[best],
        "explanation": f"Classified as '{best}' based on {scores[best]} indicator(s): {', '.join(matched[best])}."
    }
