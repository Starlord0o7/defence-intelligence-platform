"""Named Entity Recognition (NER) for Defence Intelligence documents.

Extracts tactical entities directly from intelligence text:
- Locations, forward posts, sectors, and coordinates
- Military units, battalions, regiments, and taskforces
- Hardware, weapon systems, munitions, and surveillance assets
- Defence organizations and command authorities
"""
import re

# Strategic geographic locations, sectors, and terrain
_LOCATION_PATTERNS = [
    re.compile(r"\b(?:Sector|Post|Ridge|Base|Camp|Pass|Zone|Point|Hill)\s+[A-Z0-9\-]+", re.IGNORECASE),
    re.compile(r"\b(?:LOC|LAC|IB|Pangong|Ladakh|Siachen|Kashmir|Arunachal|Doklam|Demo\s+Region\s+[A-Z])\b", re.IGNORECASE),
    re.compile(r"\b\d{1,2}(?:\.\d+)?°?\s*[NS],?\s*\d{1,3}(?:\.\d+)?°?\s*[EW]\b"),  # Coordinates
    re.compile(r"\b(?:Northern|Southern|Eastern|Western|Central)\s+(?:Border|Sector|Command|Frontier)\b", re.IGNORECASE),
    re.compile(r"\b(?:Northern|Southern|Eastern|Western|Central)\s+(?:Mountain\s+Passes|Mountain\s+Pass|Passes|Valley)\b", re.IGNORECASE),
]

# Military formations, battalions, and commands
_UNIT_PATTERNS = [
    re.compile(r"\b(?:\d{1,3}(?:st|nd|rd|th)?\s+)?(?:Infantry|Armoured|Artillery|Air\s+Defence|Cavalry|Mechanized|Parachute|Special\s+Forces|Signals|Engineer)\s+(?:Regiment|Brigade|Battalion|Division|Corps|Squadron|Unit|Battery)\b", re.IGNORECASE),
    re.compile(r"\b(?:Border\s+Security\s+Force|BSF|Indian\s+Army|Air\s+Force|IAF|Navy|Coast\s+Guard|Cyber\s+Defence\s+Command|Quick\s+Reaction\s+Team|QRT)\b", re.IGNORECASE),
    re.compile(r"\bTaskforce\s+[A-Z][a-zA-Z0-9\-]*\b"),
]

# Weapons, platforms, drones, and missile systems
_HARDWARE_KEYWORDS = [
    "s-400", "brahmos", "prithvi", "agni", "pinaka", "rafale", "sukhoi", "su-30",
    "mig-29", "tejas", "mq-9", "reaper", "bayraktar", "heron", "drone", "uav",
    "t-90", "t-72", "bmp-2", "howitzer", "bofors", "k9 vajra", "missile launcher",
    "surface-to-air missile", "sam", "artillery", "radar station", "surveillance radar",
    "armoured vehicle", "anti-tank", "awacs", "satellite uplink"
]

# Intelligence and defence organizations
_ORG_KEYWORDS = [
    "ministry of defence", "mod", "joint intelligence taskforce", "unsc",
    "intelligence bureau", "raw", "border patrol agency", "headquarters",
    "crisis management group", "national security council"
]


def extract_entities(text: str) -> dict:
    """Extract structured defence and intelligence entities from text.

    Returns:
        {
            "locations": list[str],
            "military_units": list[str],
            "weapon_systems": list[str],
            "organizations": list[str],
            "total_entities": int
        }
    """
    locations = set()
    military_units = set()
    weapon_systems = set()
    organizations = set()

    # 1. Match Location patterns
    for pat in _LOCATION_PATTERNS:
        for m in pat.finditer(text):
            locations.add(m.group(0).strip())

    # 2. Match Military Unit patterns
    for pat in _UNIT_PATTERNS:
        for m in pat.finditer(text):
            military_units.add(m.group(0).strip())

    # 3. Match Hardware and Weapon systems (case-insensitive boundary match)
    for hw in _HARDWARE_KEYWORDS:
        if re.search(r"\b" + re.escape(hw) + r"\b", text, re.IGNORECASE):
            weapon_systems.add(hw.title())

    # 4. Match Defence Organizations
    for org in _ORG_KEYWORDS:
        if re.search(r"\b" + re.escape(org) + r"\b", text, re.IGNORECASE):
            organizations.add(org.title())

    # Sort for deterministic presentation
    loc_list = sorted(list(locations))
    unit_list = sorted(list(military_units))
    hw_list = sorted(list(weapon_systems))
    org_list = sorted(list(organizations))

    total = len(loc_list) + len(unit_list) + len(hw_list) + len(org_list)

    return {
        "locations": loc_list,
        "military_units": unit_list,
        "weapon_systems": hw_list,
        "organizations": org_list,
        "total_entities": total
    }
