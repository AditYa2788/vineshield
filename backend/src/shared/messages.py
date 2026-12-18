"""Template alert text in Marathi, Hindi and English.

Used as-is until the Bedrock step is added, and afterwards as the fallback
whenever Bedrock is unavailable. Wording matches frontend/src/lib/i18n.js.
"""

from datetime import date, timedelta

LEVEL_NAMES = {
    "mr": {"watch": "सावधान", "warning": "इशारा", "severe": "गंभीर धोका"},
    "hi": {"watch": "सावधान", "warning": "चेतावनी", "severe": "गंभीर खतरा"},
    "en": {"watch": "Watch", "warning": "Warning", "severe": "Severe"},
}

NIGHT_WORDS = {
    "mr": {"tonight": "आज रात्री", "tomorrow": "उद्या रात्री"},
    "hi": {"tonight": "आज रात", "tomorrow": "कल रात"},
    "en": {"tonight": "tonight", "tomorrow": "tomorrow night"},
}

TEMPLATES = {
    "mr": "{place}: {night} तापमान {temp}°C पर्यंत खाली जाण्याची शक्यता आहे ({level}). "
          "द्राक्षबागेसाठी खालील उपाय करा.",
    "hi": "{place}: {night} तापमान {temp}°C तक गिरने की संभावना है ({level})। "
          "अंगूर के बाग के लिए नीचे दिए उपाय करें।",
    "en": "{place}: the temperature may drop to {temp}°C {night} ({level}). "
          "Take these steps for your vineyard.",
}


def format_temp(temp_c):
    """3.0 -> "3", 6.4 -> "6.4"."""
    rounded = round(float(temp_c), 1)
    return str(int(rounded)) if rounded == int(rounded) else f"{rounded:.1f}"


def night_phrase(night_of: str, today: date, lang):
    words = NIGHT_WORDS.get(lang, NIGHT_WORDS["en"])
    if night_of == today.isoformat():
        return words["tonight"]
    if night_of == (today + timedelta(days=1)).isoformat():
        return words["tomorrow"]
    return night_of


def alert_message(place, night, temp_c, level, lang):
    lang = lang if lang in TEMPLATES else "en"
    return TEMPLATES[lang].format(
        place=place,
        night=night,
        temp=format_temp(temp_c),
        level=LEVEL_NAMES[lang][level],
    )
