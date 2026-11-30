"""Transparent and explainable threat risk assessment for intelligence documents.

Builds on the foundational thresholds in analysis.py:
- Expanded intelligence threat indicators (military, cyber, sabotage, CBRN)
- Robust negation detection: prevents false alarms for "no casualties", "attack ruled out", "false alarm"
- Calming & mitigating context: routine exercises, drills, scheduled maintenance
- Capped repeat bonus to avoid artificial score inflation
- 100% explainable reasoning based strictly on documented evidence
"""
import re

try:  # reuse team's existing thresholds and core definitions
    from analysis import (
        CALMING_KEYWORDS as BASE_CALMING_KEYWORDS,
        HIGH_THRESHOLD,
        MEDIUM_THRESHOLD,
        RISK_KEYWORDS as BASE_RISK_KEYWORDS,
        score_to_priority,
    )
except ImportError:
    BASE_RISK_KEYWORDS = {
        "attack": 30, "troop": 30, "missile": 30, "border": 20,
        "flood": 20, "heavy": 20, "advisory": 10
    }
    BASE_CALMING_KEYWORDS = {"normal": -20, "routine": -20, "stable": -20}
    HIGH_THRESHOLD, MEDIUM_THRESHOLD = 60, 30

    def score_to_priority(score: int) -> str:
        if score >= HIGH_THRESHOLD:
            return "High"
        return "Medium" if score >= MEDIUM_THRESHOLD else "Low"

EXTRA_RISK_KEYWORDS = {
    "shelling": 30, "ambush": 30, "hostage": 30, "skirmish": 30,
    "intrusion": 30, "ransomware": 30, "cyberattack": 30,
    "sabotage": 30, "bioterror": 35, "radiation": 35,
    "earthquake": 20, "landslide": 20, "cyclone": 20, "drone": 20,
    "mobiliz": 20, "blockade": 20, "curfew": 20, "smuggl": 20, "clash": 20,
    "protest": 10, "suspicious": 10,
}

EXTRA_CALMING_KEYWORDS = {
    "drill": -20,
    "exercise": -20,
    "training": -20,
    "simulated": -25,
    "peaceful": -20,
    "controlled": -15,
    "scheduled": -15,
    "de-escalat": -25,
    "all-clear": -30,
}

ALL_RISK_KEYWORDS = {**EXTRA_RISK_KEYWORDS, **BASE_RISK_KEYWORDS}
ALL_CALMING_KEYWORDS = {**EXTRA_CALMING_KEYWORDS, **BASE_CALMING_KEYWORDS}

# Negation words appearing immediately before a keyword
PRE_NEGATIONS = {
    "no", "not", "without", "nil", "zero", "none", "neither", "nor",
    "never", "absence", "denied", "prevented", "unlikely", "false"
}
NEGATION_WINDOW = 4

# Phrasal negations appearing immediately after a keyword (e.g. "attack was ruled out")
POST_NEGATION_PATTERNS = [
    re.compile(r"\b(was|were|is|are|been)\s+(ruled\s+out|dismissed|refuted|unfounded)\b", re.IGNORECASE),
    re.compile(r"\b(proved\s+to\s+be|confirmed\s+as)\s+a\s+false\s+alarm\b", re.IGNORECASE),
]

REPEAT_BONUS = 5             # points per additional mention of same keyword
REPEAT_BONUS_CAP = 10        # ceiling per keyword


def _is_negated(text: str, start: int, end: int) -> bool:
    """Check if keyword occurrence is negated by preceding or succeeding words."""
    # 1. Preceding window check (e.g. "no attack", "without casualties")
    before_text = text[max(0, start - 80):start]
    words_before = re.findall(r"[a-z']+", before_text)
    if any(w in PRE_NEGATIONS for w in words_before[-NEGATION_WINDOW:]):
        return True

    # 2. Succeeding phrase check (e.g. "attack was ruled out")
    after_text = text[end:min(len(text), end + 60)]
    for pattern in POST_NEGATION_PATTERNS:
        if pattern.search(after_text):
            return True

    return False


def score_text(text: str) -> dict:
    """Evaluate threat indicators, negations, and calming context.

    Returns a transparent, bounded risk score (0-100) and human-auditable reasoning.
    """
    lowered = text.lower()
    total, matched, negated, calming = 0, [], [], []

    # Assess threat indicators
    for word, points in ALL_RISK_KEYWORDS.items():
        live = 0
        for m in re.finditer(r"\b" + re.escape(word), lowered):
            if _is_negated(lowered, m.start(), m.end()):
                if word not in negated:
                    negated.append(word)
            else:
                live += 1

        if live:
            matched.append(word)
            repeat_points = min(REPEAT_BONUS_CAP, REPEAT_BONUS * (live - 1))
            total += points + repeat_points

    # Assess calming / mitigating context
    for word, points in ALL_CALMING_KEYWORDS.items():
        if re.search(r"\b" + re.escape(word), lowered):
            calming.append(word)
            total += points

    # Clamp final score between 0 and 100
    score = max(0, min(100, total))
    priority = score_to_priority(score)

    # Build clear, transparent justification
    reasons = []
    if matched:
        reasons.append(f"Threat indicators (+): {', '.join(matched)}")
    if calming:
        reasons.append(f"Mitigating context (-): {', '.join(calming)}")
    if negated:
        reasons.append(f"Negated / False alarms ignored: {', '.join(negated)}")

    if not reasons:
        reasoning = "Score 0/100 (Low) — No threat indicators identified in document evidence."
    else:
        reasoning = f"Score {score}/100 ({priority} Priority) — " + "; ".join(reasons) + "."

    return {
        "risk_score": score,
        "priority": priority,
        "matched_keywords": matched + calming,
        "negated_keywords": negated,
        "reasoning": reasoning,
    }
