"""Tests for staggered (per-group) refresh intervals."""

from __future__ import annotations

from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.strata.const import (
    CONF_HARDWARE_SCAN_INTERVAL,
    CONF_LIVE_SCAN_INTERVAL,
    CONF_SCAN_INTERVAL,
    DOMAIN,
)

BASE = "http://10.0.0.5:8080"
STATUS = {
    "service": "strata",
    "model": "qwen",
    "loaded": True,
    "engine": "0.1.36",
    "uptime_s": 120,
    "context": {"native": 131072},
    "activity": {"requests": 7, "in_flight": 0},
    "last_timings": {"prompt_n": 100, "cache_n": 0, "predicted_n": 30, "at": 1},
    "machine": {
        "gpu": {"used_mib": 1, "util_pct": 1, "temp_c": 1, "power_w": 1},
        "ram": {"used_gib": 1},
    },
}
METRICS = {
    "live": {
        "state": "idle",
        "queued": 0,
        "prompt_read": 10,
        "prompt_total": 100,
        "generated": 5,
        "phase": "reading the prompt",
    },
    "requests": [
        {
            "prompt_tokens": 100,
            "reused": 0,
            "output_tokens": 30,
            "prompt_ms": 10.0,
            "decode_ms": 20.0,
            "duration_s": 0.03,
            "hit_rate": 0.5,
        }
    ],
}


async def _poll(hass, entry):
    await entry.runtime_data.coordinator.async_refresh()
    await hass.async_block_till_done()


async def test_staggered_intervals(
    hass: HomeAssistant, aioclient_mock, freezer
) -> None:
    aioclient_mock.get(f"{BASE}/v1/status", json=STATUS)
    aioclient_mock.get(f"{BASE}/metrics", json=METRICS)

    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_HOST: "10.0.0.5", CONF_PORT: 8080},
        title="Strata (10.0.0.5)",
        options={
            CONF_SCAN_INTERVAL: 10,
            CONF_LIVE_SCAN_INTERVAL: 10,
            CONF_HARDWARE_SCAN_INTERVAL: 1,
        },
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    temp = "sensor.strata_10_0_0_5_gpu_temperature"
    last = "sensor.strata_10_0_0_5_last_request_input_tokens"
    assert hass.states.get(temp).state == "1"
    assert hass.states.get(last).state == "100"

    # Advance time past the hardware interval but not past the core interval.
    freezer.tick(2)

    new_status = {
        **STATUS,
        "machine": {
            "gpu": {"used_mib": 1, "util_pct": 1, "temp_c": 99, "power_w": 1},
            "ram": {"used_gib": 1},
        },
    }
    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{BASE}/v1/status", json=new_status)
    aioclient_mock.get(
        f"{BASE}/metrics",
        json={
            **METRICS,
            "requests": [
                {
                    "prompt_tokens": 200,
                    "reused": 0,
                    "output_tokens": 30,
                    "prompt_ms": 10.0,
                    "decode_ms": 20.0,
                    "duration_s": 0.03,
                    "hit_rate": 0.5,
                }
            ],
        },
    )
    await _poll(hass, entry)

    # Hardware committed (interval 1 s elapsed).
    assert hass.states.get(temp).state == "99"
    # Core (last request) NOT committed (10 s not elapsed) -> stale value.
    assert hass.states.get(last).state == "100"
