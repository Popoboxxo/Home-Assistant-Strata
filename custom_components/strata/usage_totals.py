"""Persistent token totals for Strata."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .const import DOMAIN

STORAGE_VERSION = 1

# Field names in the "totals" object of Strata's /metrics response.
_FIELDS: dict[str, str] = {
    "input": "prompt_tokens",
    "output": "output_tokens",
    "cache": "reused",
}


def _int(value: Any) -> int:
    """Return value as an int, or 0 when it is missing or not a number."""
    return int(value) if isinstance(value, int | float) else 0


class TokenTotals:
    """Aggregate Strata's running token counters and persist the sums.

    Strata reports totals since its own start (``/metrics`` -> ``totals``), and
    those counters start at zero again after a server restart. This class keeps
    the accumulated sums in Home Assistant's storage, so they survive Home
    Assistant restarts as well as Strata restarts.
    """

    def __init__(self, hass: HomeAssistant, entry_id: str) -> None:
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}.{entry_id}.token_totals"
        )
        self._loaded = False
        self._values: dict[str, int] = dict.fromkeys(_FIELDS, 0)
        self._last: dict[str, Any] | None = None

    @property
    def values(self) -> dict[str, int] | None:
        """The accumulated totals, or None until the server reported some."""
        if self._last is None:
            return None
        return dict(self._values)

    async def async_load(self) -> None:
        """Load the stored totals once."""
        if self._loaded:
            return
        stored = await self._store.async_load()
        if isinstance(stored, dict):
            for key in _FIELDS:
                self._values[key] = _int(stored.get(key))
            last = stored.get("last")
            if isinstance(last, dict):
                self._last = last
        self._loaded = True

    async def async_add(self, totals: dict[str, Any] | None) -> None:
        """Add what the server counted since the previous call."""
        await self.async_load()
        if not isinstance(totals, dict):
            return

        current = {key: _int(totals.get(field)) for key, field in _FIELDS.items()}
        since = totals.get("since")
        last = self._last
        if last is None:
            # First contact: start with what the server has counted so far.
            delta = current
        elif since != last.get("since") or any(
            current[key] < _int(last.get(key)) for key in _FIELDS
        ):
            # The server restarted; its own counters start again at zero.
            delta = current
        else:
            delta = {key: current[key] - _int(last.get(key)) for key in _FIELDS}

        changed = last is None or since != last.get("since")
        for key, value in delta.items():
            if value > 0:
                self._values[key] += value
                changed = True
        self._last = {"since": since, **current}
        if changed:
            await self._store.async_save({"last": self._last, **self._values})

    async def async_reset(self, totals: dict[str, Any] | None = None) -> None:
        """Zero the sums and keep counting on from the server's current values."""
        await self.async_load()
        for key in _FIELDS:
            self._values[key] = 0
        if isinstance(totals, dict):
            self._last = {
                "since": totals.get("since"),
                **{key: _int(totals.get(field)) for key, field in _FIELDS.items()},
            }
        else:
            # No fresh totals available: forget the last baseline so the next
            # poll is treated as first contact instead of re-adding stale values.
            self._last = None
        await self._store.async_save({"last": self._last, **self._values})

    async def async_remove(self) -> None:
        """Delete the stored totals."""
        await self._store.async_remove()
