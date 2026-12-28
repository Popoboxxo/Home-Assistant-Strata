"""Translation files must stay in sync with strings.json."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "custom_components" / "strata"
STRINGS = ROOT / "strings.json"
TRANSLATIONS = ROOT / "translations"


def _leaf_keys(data, prefix: str = "") -> set[str]:
    """Return all leaf paths in a nested translation dictionary."""
    if not isinstance(data, dict):
        return {prefix}
    keys: set[str] = set()
    for key, value in data.items():
        keys |= _leaf_keys(value, f"{prefix}.{key}" if prefix else key)
    return keys


def test_english_translation_matches_strings() -> None:
    strings = json.loads(STRINGS.read_text(encoding="utf-8"))
    english = json.loads((TRANSLATIONS / "en.json").read_text(encoding="utf-8"))
    assert english == strings


def test_translations_have_same_keys_as_strings() -> None:
    strings = json.loads(STRINGS.read_text(encoding="utf-8"))
    expected = _leaf_keys(strings)
    for path in TRANSLATIONS.glob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        assert _leaf_keys(data) == expected, (
            f"{path.name} keys differ from strings.json"
        )


def test_german_translation_covers_reconfigure() -> None:
    german = json.loads((TRANSLATIONS / "de.json").read_text(encoding="utf-8"))
    step = german["config"]["step"]["reconfigure"]
    assert step["title"]
    assert {"host", "port", "api_key", "ssl"} <= set(step["data"])
    assert german["config"]["abort"]["reconfigure_successful"]
