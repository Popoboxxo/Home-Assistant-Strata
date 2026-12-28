"""Tests for the Strata config flow."""

from typing import Any

from homeassistant.const import CONF_HOST, CONF_PORT, CONF_SSL
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.strata.const import CONF_API_KEY, DOMAIN

STATUS = {
    "service": "strata",
    "model": "qwen",
    "loaded": True,
    "engine": "0.1.36",
    "uptime_s": 120,
    "context": {"native": 131072},
    "activity": {"requests": 7, "in_flight": 0},
    "last_timings": {"predicted_per_second": 55.5, "prompt_per_second": 1600.0},
    "machine": {
        "gpu": {
            "name": "RTX",
            "used_mib": 11000,
            "util_pct": 80,
            "temp_c": 61,
            "power_w": 200,
        },
        "ram": {"used_gib": 40.2, "total_gib": 64},
    },
}
METRICS = {"live": {"state": "idle", "queued": 0}}


def _mock_server(aioclient_mock, host: str, port: int = 8080) -> None:
    base = f"http://{host}:{port}"
    aioclient_mock.get(f"{base}/health", json={"service": "strata", "model": "qwen"})
    aioclient_mock.get(f"{base}/v1/status", json=STATUS)
    aioclient_mock.get(f"{base}/metrics", json=METRICS)


async def _setup_entry(
    hass: HomeAssistant, data: dict[str, Any], title: str = "Strata"
) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data=data, title=title)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _field(schema, name: str):
    """Return the schema value for a field name (Optional/Required wrappers)."""
    for key, value in schema.items():
        if getattr(key, "schema", key) == name:
            return value
    raise AssertionError(f"Field {name!r} not found in schema")


async def test_reconfigure_changes_host_and_keeps_stored_key(
    hass: HomeAssistant, aioclient_mock
) -> None:
    _mock_server(aioclient_mock, "10.0.0.5")
    _mock_server(aioclient_mock, "10.0.0.6")
    entry = await _setup_entry(
        hass, {CONF_HOST: "10.0.0.5", CONF_PORT: 8080, CONF_API_KEY: "secret"}
    )

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "reconfigure", "entry_id": entry.entry_id}
    )
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "reconfigure"
    # The API key field on the form must be a masked password field.
    assert (
        _field(result["data_schema"].schema, CONF_API_KEY).config["type"] == "password"
    )

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_HOST: "10.0.0.6", CONF_PORT: 8080}
    )
    await hass.async_block_till_done()

    assert result["type"] == FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert entry.data[CONF_HOST] == "10.0.0.6"
    assert entry.data[CONF_PORT] == 8080
    assert entry.data[CONF_API_KEY] == "secret"  # empty field keeps the stored key
    assert entry.data.get(CONF_SSL, False) is False


async def test_reconfigure_sets_a_new_key(hass: HomeAssistant, aioclient_mock) -> None:
    _mock_server(aioclient_mock, "10.0.0.5")
    _mock_server(aioclient_mock, "10.0.0.7")
    entry = await _setup_entry(
        hass, {CONF_HOST: "10.0.0.5", CONF_PORT: 8080, CONF_API_KEY: "old"}
    )

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "reconfigure", "entry_id": entry.entry_id}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_HOST: "10.0.0.7", CONF_PORT: 8080, CONF_API_KEY: "new"},
    )
    await hass.async_block_till_done()

    assert result["type"] == FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert entry.data[CONF_HOST] == "10.0.0.7"
    assert entry.data[CONF_API_KEY] == "new"


async def test_reconfigure_rejects_duplicate_server(
    hass: HomeAssistant, aioclient_mock
) -> None:
    _mock_server(aioclient_mock, "10.0.0.5")
    _mock_server(aioclient_mock, "10.0.0.8")
    await _setup_entry(hass, {CONF_HOST: "10.0.0.5", CONF_PORT: 8080}, title="First")
    second = await _setup_entry(
        hass, {CONF_HOST: "10.0.0.8", CONF_PORT: 8080}, title="Second"
    )

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "reconfigure", "entry_id": second.entry_id}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_HOST: "10.0.0.5", CONF_PORT: 8080}
    )

    assert result["type"] == FlowResultType.ABORT
    assert result["reason"] == "already_configured"
    assert second.data[CONF_HOST] == "10.0.0.8"


async def test_user_form_uses_password_selector(hass: HomeAssistant) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "user"}
    )
    assert result["type"] == FlowResultType.FORM
    assert (
        _field(result["data_schema"].schema, CONF_API_KEY).config["type"] == "password"
    )
