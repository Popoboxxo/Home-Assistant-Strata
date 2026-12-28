"""Tests for the accumulated token totals and the reset button."""

from __future__ import annotations

from homeassistant.const import ATTR_ENTITY_ID, CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.strata.const import DOMAIN

BASE = "http://10.0.0.5:8080"
STATUS = {
    "service": "strata",
    "model": "qwen",
    "loaded": True,
    "engine": "0.1.36",
    "uptime_s": 120,
    "context": {"native": 131072},
    "activity": {"requests": 7, "in_flight": 0},
    "machine": {"gpu": {}, "ram": {}},
}

INPUT = "sensor.strata_10_0_0_5_total_input_tokens"
OUTPUT = "sensor.strata_10_0_0_5_total_output_tokens"
CACHE = "sensor.strata_10_0_0_5_total_cache_tokens"
RESET = "button.strata_10_0_0_5_reset_token_totals"


def _totals(since: float, prompt: int, reused: int, output: int) -> dict:
    return {
        "since": since,
        "requests": 1,
        "prompt_tokens": prompt,
        "reused": reused,
        "output_tokens": output,
    }


def _mock_metrics(aioclient_mock, totals: dict | None) -> None:
    # First matching mock wins, so drop the previous responses before updating.
    aioclient_mock.clear_requests()
    metrics: dict = {"live": {"state": "idle"}}
    if totals is not None:
        metrics["totals"] = totals
    aioclient_mock.get(f"{BASE}/v1/status", json=STATUS)
    aioclient_mock.get(f"{BASE}/metrics", json=metrics)


async def _setup(hass: HomeAssistant, aioclient_mock, totals: dict | None):
    _mock_metrics(aioclient_mock, totals)
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_HOST: "10.0.0.5", CONF_PORT: 8080},
        title="Strata (10.0.0.5)",
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def _poll(hass: HomeAssistant, entry) -> None:
    await entry.runtime_data.coordinator.async_refresh()
    await hass.async_block_till_done()


async def test_token_totals_accumulate_and_reset(
    hass: HomeAssistant, aioclient_mock
) -> None:
    entry = await _setup(
        hass, aioclient_mock, _totals(100.0, prompt=1000, reused=400, output=100)
    )
    assert hass.states.get(INPUT).state == "1000"
    assert hass.states.get(OUTPUT).state == "100"
    assert hass.states.get(CACHE).state == "400"
    assert hass.states.get(INPUT).attributes["unit_of_measurement"] == "tokens"
    assert hass.states.get(INPUT).attributes["state_class"] == "total_increasing"

    # The server keeps counting: the differences are added.
    _mock_metrics(aioclient_mock, _totals(100.0, prompt=1300, reused=650, output=180))
    await _poll(hass, entry)
    assert hass.states.get(INPUT).state == "1300"
    assert hass.states.get(OUTPUT).state == "180"
    assert hass.states.get(CACHE).state == "650"

    # Strata restarted: "since" changes and its counters start again at zero.
    _mock_metrics(aioclient_mock, _totals(200.0, prompt=50, reused=10, output=5))
    await _poll(hass, entry)
    assert hass.states.get(INPUT).state == "1350"
    assert hass.states.get(OUTPUT).state == "185"
    assert hass.states.get(CACHE).state == "660"

    # The reset button zeroes the accumulated totals.
    await hass.services.async_call(
        "button", "press", {ATTR_ENTITY_ID: RESET}, blocking=True
    )
    await hass.async_block_till_done()
    await _poll(hass, entry)
    assert hass.states.get(INPUT).state == "0"
    assert hass.states.get(OUTPUT).state == "0"
    assert hass.states.get(CACHE).state == "0"

    # Polling the same server totals again does not count them twice.
    await _poll(hass, entry)
    assert hass.states.get(INPUT).state == "0"

    # New work after the reset is counted from zero again.
    _mock_metrics(aioclient_mock, _totals(200.0, prompt=60, reused=15, output=8))
    await _poll(hass, entry)
    assert hass.states.get(INPUT).state == "10"
    assert hass.states.get(OUTPUT).state == "3"
    assert hass.states.get(CACHE).state == "5"

    # The sums survive a reload of the config entry.
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(INPUT).state == "10"
    assert hass.states.get(OUTPUT).state == "3"
    assert hass.states.get(CACHE).state == "5"


async def test_token_totals_without_server_totals(
    hass: HomeAssistant, aioclient_mock
) -> None:
    """An older server without a totals object leaves the sums unknown."""
    await _setup(hass, aioclient_mock, None)
    assert hass.states.get(INPUT).state == "unknown"
    assert hass.states.get(OUTPUT).state == "unknown"
    assert hass.states.get(CACHE).state == "unknown"
