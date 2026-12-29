"""The Strata integration: a local LLM server for Home Assistant."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT, CONF_SSL, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import StrataAuthError, StrataClient, StrataError
from .const import (
    CONF_API_KEY,
    CONF_HARDWARE_SCAN_INTERVAL,
    CONF_LIVE_SCAN_INTERVAL,
    CONF_SCAN_INTERVAL,
    DEFAULT_HARDWARE_SCAN_INTERVAL,
    DEFAULT_LIVE_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)
from .usage_totals import TokenTotals

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.CONVERSATION,
    Platform.SENSOR,
]


@dataclass
class StrataData:
    """Runtime data of one config entry."""

    client: StrataClient
    coordinator: StrataCoordinator


type StrataConfigEntry = ConfigEntry[StrataData]


class StrataCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Poll /v1/status and /metrics.

    A single poll fetches everything, but different sensor groups can be
    refreshed at different cadences: the coordinator polls at the fastest
    configured interval and only commits a group's values when its own interval
    has elapsed (gating). When all three intervals are equal (the default) no
    gating happens and every poll updates every sensor, preserving the original
    behaviour.
    """

    config_entry: StrataConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: StrataConfigEntry, client: StrataClient
    ) -> None:
        self._core_interval = max(
            1, int(entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL))
        )
        self._live_interval = max(
            1,
            int(entry.options.get(CONF_LIVE_SCAN_INTERVAL, DEFAULT_LIVE_SCAN_INTERVAL)),
        )
        self._hw_interval = max(
            1,
            int(
                entry.options.get(
                    CONF_HARDWARE_SCAN_INTERVAL, DEFAULT_HARDWARE_SCAN_INTERVAL
                )
            ),
        )
        # Gating only when the intervals actually differ.
        self._gating = not (
            self._core_interval == self._live_interval == self._hw_interval
        )
        self._last_core: float | None = None
        self._last_live: float | None = None
        self._last_hw: float | None = None
        self._core_status: dict[str, Any] = {}
        self._core_metrics: dict[str, Any] = {}
        self._live_metrics: dict[str, Any] | None = None
        self._hw_machine: Any = None
        self._hw_hardware: Any = None
        self._hw_hardware_static: Any = None
        self._last_raw_totals: dict[str, Any] | None = None

        poll_interval = min(self._core_interval, self._live_interval, self._hw_interval)
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=poll_interval),
        )
        self.client = client
        self.token_totals = TokenTotals(hass, entry.entry_id)

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            status = await self.client.status()
        except StrataAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except StrataError as err:
            raise UpdateFailed(f"Cannot reach Strata: {err}") from err
        try:
            metrics = await self.client.metrics()
        except StrataAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except StrataError:
            # /metrics is optional: older servers do not have it.
            metrics = {}

        # Token totals are accumulated on every poll, regardless of gating.
        totals = metrics.get("totals") if isinstance(metrics, dict) else None
        await self.token_totals.async_add(totals)
        self._last_raw_totals = totals if isinstance(totals, dict) else None

        now = time.monotonic()
        status = status if isinstance(status, dict) else {}
        metrics = metrics if isinstance(metrics, dict) else {}

        if (
            not self._gating
            or self._last_core is None
            or now - self._last_core >= self._core_interval
        ):
            self._core_status = {k: v for k, v in status.items() if k != "machine"}
            self._core_metrics = {}
            for key in (
                "totals",
                "requests",
                "requests_kept",
                "activity",
                "context",
                "last_timings",
                "engine",
                "conversation_cache",
                "time",
            ):
                if key in metrics:
                    self._core_metrics[key] = metrics[key]
            self._last_core = now

        if (
            not self._gating
            or self._last_live is None
            or now - self._last_live >= self._live_interval
        ):
            if "live" in metrics:
                self._live_metrics = metrics.get("live")
            self._last_live = now

        if (
            not self._gating
            or self._last_hw is None
            or now - self._last_hw >= self._hw_interval
        ):
            self._hw_machine = status.get("machine")
            if "hardware" in metrics:
                self._hw_hardware = metrics.get("hardware")
            if "hardware_static" in metrics:
                self._hw_hardware_static = metrics.get("hardware_static")
            self._last_hw = now

        committed_status = dict(self._core_status)
        if self._hw_machine is not None:
            committed_status["machine"] = self._hw_machine

        committed_metrics = dict(self._core_metrics)
        if self._live_metrics is not None:
            committed_metrics["live"] = self._live_metrics
        if self._hw_hardware is not None:
            committed_metrics["hardware"] = self._hw_hardware
        if self._hw_hardware_static is not None:
            committed_metrics["hardware_static"] = self._hw_hardware_static

        return {
            "status": committed_status,
            "metrics": committed_metrics,
            "token_totals": self.token_totals.values,
        }

    async def async_reset_token_totals(self) -> None:
        """Zero the accumulated token totals and refresh the sensors."""
        await self.token_totals.async_reset(self._last_raw_totals)
        await self.async_request_refresh()


async def async_setup_entry(hass: HomeAssistant, entry: StrataConfigEntry) -> bool:
    """Set up Strata from a config entry."""
    client = StrataClient(
        async_get_clientsession(hass),
        entry.data[CONF_HOST],
        entry.data[CONF_PORT],
        entry.data.get(CONF_API_KEY),
        entry.data.get(CONF_SSL, False),
    )
    coordinator = StrataCoordinator(hass, entry, client)
    try:
        await coordinator.async_config_entry_first_refresh()
    except ConfigEntryAuthFailed:
        raise
    except Exception as err:
        raise ConfigEntryNotReady(str(err)) from err

    entry.runtime_data = StrataData(client=client, coordinator=coordinator)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def _async_update_listener(hass: HomeAssistant, entry: StrataConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: StrataConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: StrataConfigEntry) -> None:
    """Remove the stored token totals when a config entry is deleted."""
    await TokenTotals(hass, entry.entry_id).async_remove()
