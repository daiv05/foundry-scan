"""Input validation helpers shared by routers and the PocketBase client."""
from __future__ import annotations

import re
from typing import Any

RECORD_ID_RE = re.compile(r"^[A-Za-z0-9]{15}$")
COLLECTION_RE = re.compile(r"^[a-z_]{1,64}$")
SORT_RE = re.compile(r"^-?[a-z_]{1,32}$")
SCAN_FILTER_RE = re.compile(r'^scan="[A-Za-z0-9]{15}"$')
SUBREDDIT_RE = re.compile(r"^[A-Za-z0-9_]{1,50}$")
GEO_RE = re.compile(r"^[A-Za-z]{0,2}$")
TIMEFRAME_RE = re.compile(r"^[A-Za-z0-9 \-]{1,30}$")

TIME_FILTERS = frozenset({"hour", "day", "week", "month", "year", "all"})
SOURCES = frozenset({"reddit", "hackernews", "trends", "producthunt"})
OPPORTUNITY_STATUSES = frozenset({"new", "saved", "evaluating", "discarded", "building", "archived"})

MAX_PER_PAGE = 200
MAX_KEYWORDS = 20
MAX_KEYWORD_LEN = 80
MAX_SUBREDDITS = 30
MAX_RESPONSE_TEXT = 500_000

_INT_BOUNDS: dict[str, tuple[int, int]] = {
    "max_posts": (1, 100),
    "hn_max_per_feed": (1, 200),
    "hn_min_score": (0, 10_000),
    "hn_max_comments": (0, 50),
    "ph_first": (1, 50),
    "ph_months_back": (1, 36),
}


def is_record_id(value: str) -> bool:
    """Return True when *value* has the shape of a PocketBase record id."""
    return bool(RECORD_ID_RE.fullmatch(value))


def require_record_id(value: str) -> str:
    """Return *value* if it is a valid record id, otherwise raise ValueError."""
    if not is_record_id(value):
        raise ValueError("invalid record id")
    return value


def _keywords(value: Any, key: str) -> list[str]:
    if not isinstance(value, list) or len(value) > MAX_KEYWORDS:
        raise ValueError(f"{key} must be a list of at most {MAX_KEYWORDS} strings")
    out: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item.strip() or len(item) > MAX_KEYWORD_LEN:
            raise ValueError(f"{key} contains an invalid entry")
        out.append(item.strip())
    return out


def validate_scan_config(config: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalise the user-controlled keys of a scan config.

    Unknown keys are dropped. Raises ValueError on any invalid value.
    """
    clean: dict[str, Any] = {}

    if "sources" in config:
        sources = config["sources"]
        if not isinstance(sources, list) or not all(s in SOURCES for s in sources):
            raise ValueError("sources contains an unknown source")
        clean["sources"] = list(dict.fromkeys(sources))

    if "subreddits" in config:
        subs = config["subreddits"]
        if not isinstance(subs, list) or len(subs) > MAX_SUBREDDITS:
            raise ValueError("subreddits must be a short list of strings")
        normalised: list[str] = []
        for sub in subs:
            if not isinstance(sub, str):
                raise ValueError("invalid subreddit")
            name = sub.strip().removeprefix("r/").removeprefix("/r/")
            if not SUBREDDIT_RE.fullmatch(name):
                raise ValueError(f"invalid subreddit: {sub[:60]!r}")
            normalised.append(name)
        clean["subreddits"] = normalised

    if "time_filter" in config:
        if config["time_filter"] not in TIME_FILTERS:
            raise ValueError("invalid time_filter")
        clean["time_filter"] = config["time_filter"]

    for key in ("fetch_comments",):
        if key in config:
            if not isinstance(config[key], bool):
                raise ValueError(f"{key} must be a boolean")
            clean[key] = config[key]

    for key, (low, high) in _INT_BOUNDS.items():
        if key in config:
            value = config[key]
            if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
                raise ValueError(f"{key} must be an integer between {low} and {high}")
            clean[key] = value

    for key in ("trends_keywords", "ph_keywords"):
        if key in config:
            clean[key] = _keywords(config[key], key)

    if "trends_geo" in config:
        geo = config["trends_geo"]
        if not isinstance(geo, str) or not GEO_RE.fullmatch(geo):
            raise ValueError("invalid trends_geo")
        clean["trends_geo"] = geo

    if "trends_timeframe" in config:
        timeframe = config["trends_timeframe"]
        if not isinstance(timeframe, str) or not TIMEFRAME_RE.fullmatch(timeframe):
            raise ValueError("invalid trends_timeframe")
        clean["trends_timeframe"] = timeframe

    return clean
