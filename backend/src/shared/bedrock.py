"""Alert wording by Claude on Amazon Bedrock, kept on a short leash.

The model gets the risk data and the vetted actions allowed at this level, and
returns JSON: a short message (risk only, no advice) and 2-4 action ids. The
ids are checked with advice.validate_choice and the message with simple rules;
the action *text* the farmer sees always comes from advice.json, never from
the model. Anything unexpected (Bedrock blocked, slow, malformed reply) and
the caller falls back to the template text and the default picks.
"""

import json
import logging
import os
import re

from shared import advice
from shared.messages import LEVEL_NAMES, format_temp

log = logging.getLogger(__name__)

LANG_NAMES = {"mr": "Marathi", "hi": "Hindi", "en": "English"}
MAX_MESSAGE_CHARS = 400

SYSTEM = (
    "You write short cold-wave alerts for grape farmers near Nashik, India. "
    "You never give farming advice of your own: protective steps are chosen only "
    "from the list you are given, by id. Reply with JSON only."
)

_client = None


def model_id():
    return os.environ.get("BEDROCK_MODEL_ID", "")


def get_client():
    global _client
    if _client is None:
        import boto3
        from botocore.config import Config
        _client = boto3.client(
            "bedrock-runtime",
            config=Config(connect_timeout=3, read_timeout=12, retries={"max_attempts": 1}),
        )
    return _client


def build_prompt(place, night_words, temp_c, level, lang, options):
    lines = [f'- {a["id"]}: {a["en"]}' for a in options]
    return (
        f"Farmer's place: {place}\n"
        f"Night: {night_words}\n"
        f"Lowest expected temperature: {format_temp(temp_c)} °C\n"
        f"Risk level: {level} ({LEVEL_NAMES[lang][level]})\n\n"
        f"Allowed protective steps (choose 2 to 4, most useful first, by id):\n"
        + "\n".join(lines)
        + "\n\n"
        f"Write the message in simple {LANG_NAMES[lang]} that a farmer reads on a phone: "
        f"one or two sentences, at most {MAX_MESSAGE_CHARS // 2} characters. "
        "Say the place, the night, the temperature and the risk level. "
        "Do not include any advice or steps in the message; they are shown separately.\n\n"
        'Reply exactly as: {"message": "...", "action_ids": ["id", ...]}'
    )


def parse_reply(text):
    """Pull the JSON object out of the model's reply."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def check_message(message, temp_c):
    """Basic sanity: present, short, and states the right temperature."""
    if not isinstance(message, str):
        return None
    message = message.strip()
    if not message or len(message) > MAX_MESSAGE_CHARS:
        return None
    # The temperature may come back in Devanagari digits.
    normalised = message.translate(str.maketrans("०१२३४५६७८९", "0123456789"))
    if format_temp(temp_c) not in normalised:
        return None
    return message


def compose(place, night_words, temp_c, level, lang, client=None):
    """(message, [action dicts]) written by the model, or None to use the fallback."""
    model = model_id()
    if not model:
        return None
    options = advice.candidates(level)
    try:
        client = client or get_client()
        resp = client.converse(
            modelId=model,
            system=[{"text": SYSTEM}],
            messages=[{"role": "user", "content": [
                {"text": build_prompt(place, night_words, temp_c, level, lang, options)}]}],
            inferenceConfig={"maxTokens": 400, "temperature": 0.3},
        )
        text = "".join(part.get("text", "") for part in resp["output"]["message"]["content"])
    except Exception as err:  # blocked account, throttling, timeout...
        log.warning("bedrock unavailable, using template: %s", err)
        return None

    data = parse_reply(text)
    if data is None:
        log.warning("bedrock reply was not JSON, using template")
        return None
    actions = advice.validate_choice(data.get("action_ids"), level)
    message = check_message(data.get("message"), temp_c)
    if actions is None or message is None:
        log.warning("bedrock reply failed checks, using template")
        return None
    return message, actions
