"""Tests for the last-request and live-progress sensors."""

from __future__ import annotations

from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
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
    "activity": {"requests": 7, "in_flight": 2},
    "last_timings": {
        "prompt_n": 100,
        "cache_n": 50,
        "predicted_n": 30,
        "prompt_ms": 1000.0,
        "predicted_ms": 2000.0,
        "predicted_per_second": 15.0,
        "prompt_per_second": 100.0,
        "predicted_per_token_ms": 66.7,
        "prompt_per_token_ms": 10.0,
        "at": 1,
    },
    "machine": {
        "gpu": {
            "name": "RTX",
            "used_mib": 11000,
            "util_pct": 80,
            "temp_c": 61,
            "power_w": 200,
            "total_mib": 16000,
        },
        "ram": {"used_gib": 40.2, "total_gib": 64},
    },
    "nemochonk": {
        "last_request": {
            "expert_hit_rate": 0.75,
            "expert_hits": 100,
            "expert_lookups": 200,
        }
    },
}
METRICS = {
    "live": {
        "state": "idle",
        "queued": 0,
        "prompt_read": 500,
        "prompt_total": 1000,
        "generated": 42,
        "phase": "reading the prompt",
        "elapsed_s": 3.5,
    },
    "requests": [
        {
            "prompt_tokens": 150,
            "reused": 50,
            "output_tokens": 30,
            "prompt_ms": 1000.0,
            "decode_ms": 2000.0,
            "duration_s": 3.2,
            "hit_rate": 0.75,
            "id": "r1",
            "finish": "stop",
        }
    ],
}

LAST_INPUT = "sensor.strata_10_0_0_5_last_request_input_tokens"
LAST_OUTPUT = "sensor.strata_10_0_0_5_last_request_output_tokens"
LAST_CACHE = "sensor.strata_10_0_0_5_last_request_cache_tokens"
LAST_DURATION = "sensor.strata_10_0_0_5_last_request_duration"
LAST_HIT = "sensor.strata_10_0_0_5_last_request_expert_hit_rate"
LIVE_READ = "sensor.strata_10_0_0_5_live_prompt_read"
LIVE_TOTAL = "sensor.strata_10_0_0_5_live_prompt_total"
LIVE_GEN = "sensor.strata_10_0_0_5_live_generated_tokens"
LIVE_PHASE = "sensor.strata_10_0_0_5_live_phase"


def _mock(aioclient_mock):
    aioclient_mock.get(f"{BASE}/v1/status", json=STATUS)
    aioclient_mock.get(f"{BASE}/metrics", json=METRICS)


async def _setup(hass: HomeAssistant, aioclient_mock):
    _mock(aioclient_mock)
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_HOST: "10.0.0.5", CONF_PORT: 8080},
        title="Strata (10.0.0.5)",
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_last_request_sensors(hass: HomeAssistant, aioclient_mock) -> None:
    await _setup(hass, aioclient_mock)
    assert hass.states.get(LAST_INPUT).state == "150"
    assert hass.states.get(LAST_OUTPUT).state == "30"
    assert hass.states.get(LAST_CACHE).state == "50"
    assert hass.states.get(LAST_DURATION).state == "3.0"
    assert hass.states.get(LAST_HIT).state == "75.0"


async def test_live_progress_disabled_by_default(
    hass: HomeAssistant, aioclient_mock
) -> None:
    await _setup(hass, aioclient_mock)
    # Disabled by default: not in the state machine until enabled.
    assert hass.states.get(LIVE_READ) is None
    assert hass.states.get(LIVE_TOTAL) is None
    assert hass.states.get(LIVE_GEN) is None
    assert hass.states.get(LIVE_PHASE) is None

    registry = er.async_get(hass)
    for entity_id in (LIVE_READ, LIVE_TOTAL, LIVE_GEN, LIVE_PHASE):
        entry = registry.async_get(entity_id)
        assert entry is not None
        assert entry.disabled_by == "integration"
        registry.async_update_entity(entity_id, disabled_by=None)
    await hass.async_block_till_done()

    # Enable the platform entities by reloading the entry.
    entries = hass.config_entries.async_entries(DOMAIN)
    assert await hass.config_entries.async_reload(entries[0].entry_id)
    await hass.async_block_till_done()

    assert hass.states.get(LIVE_READ).state == "500"
    assert hass.states.get(LIVE_TOTAL).state == "1000"
    assert hass.states.get(LIVE_GEN).state == "42"
    assert hass.states.get(LIVE_PHASE).state == "reading the prompt"


async def test_last_request_fallback_to_status(
    hass: HomeAssistant, aioclient_mock
) -> None:
    """An older server without a requests list falls back to /v1/status."""
    status = {**STATUS}
    metrics = {"live": {"state": "idle", "queued": 0}}  # no "requests"
    aioclient_mock.get(f"{BASE}/v1/status", json=status)
    aioclient_mock.get(f"{BASE}/metrics", json=metrics)
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_HOST: "10.0.0.5", CONF_PORT: 8080},
        title="Strata (10.0.0.5)",
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert hass.states.get(LAST_INPUT).state == "150"  # 100 + 50
    assert hass.states.get(LAST_OUTPUT).state == "30"
    assert hass.states.get(LAST_CACHE).state == "50"
    assert hass.states.get(LAST_DURATION).state == "3.0"  # (1000+2000)/1000
    assert hass.states.get(LAST_HIT).state == "75.0"
