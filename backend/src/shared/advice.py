"""Choose protective actions from the vetted list in data/advice.json.

Nothing here (or in the LLM step) may add advice that is not in that file.
"""

import json
from functools import lru_cache
from pathlib import Path

from shared.risk import level_rank

ADVICE_PATH = Path(__file__).resolve().parent / "data" / "advice.json"
LANGS = ("mr", "hi", "en")
MIN_ACTIONS = 2
MAX_ACTIONS = 4


@lru_cache(maxsize=1)
def load_actions():
    return json.loads(ADVICE_PATH.read_text(encoding="utf-8"))["actions"]


def candidates(level, actions=None):
    """Vetted actions allowed at `level`, most important first."""
    if level is None:
        return []
    actions = load_actions() if actions is None else actions
    allowed = [
        a for a in actions
        if a.get("vetted") is True and level_rank(a["min_level"]) <= level_rank(level)
    ]
    # Lower priority number first; on a tie, the action specific to a higher level first.
    return sorted(allowed, key=lambda a: (a["priority"], -level_rank(a["min_level"]), a["id"]))


def default_pick(level, actions=None):
    """The top MAX_ACTIONS candidates: used when the LLM is unavailable or misbehaves."""
    return candidates(level, actions)[:MAX_ACTIONS]


def validate_choice(chosen_ids, level, actions=None):
    """Accept an LLM's chosen action ids only if they are all allowed and 2-4 long.

    Returns the matching action dicts in the order given, or None if invalid.
    """
    allowed = {a["id"]: a for a in candidates(level, actions)}
    if not isinstance(chosen_ids, list):
        return None
    if not MIN_ACTIONS <= len(chosen_ids) <= MAX_ACTIONS:
        return None
    if len(set(chosen_ids)) != len(chosen_ids):
        return None
    if any(cid not in allowed for cid in chosen_ids):
        return None
    return [allowed[cid] for cid in chosen_ids]


def text(action, lang):
    """An action's wording in `lang`, falling back to English."""
    return action.get(lang) or action["en"]
