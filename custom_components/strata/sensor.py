"""Sensors for Strata."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
    UnitOfInformation,
    UnitOfPower,
    UnitOfTemperature,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import StrataConfigEntry
from .entity import StrataEntity


def _machine(data: dict[str, Any], section: str, key: str) -> Any:
    section_data = (data.get("status") or {}).get("machine") or {}
    if not isinstance(section_data, dict):
        return None
    group = section_data.get(section)
    if not isinstance(group, dict):
        return None
    return group.get(key)


def _live(data: dict[str, Any], key: str) -> Any:
    if not isinstance(data, dict):
        return None
    metrics = data.get("metrics") or {}
    if not isinstance(metrics, dict):
        return None
    live = metrics.get("live") or {}
    if not isinstance(live, dict):
        return None
    return live.get(key)


def _last_request(data: dict[str, Any], key: str) -> Any:
    """Read a field of the most recent request (metrics first, status fallback)."""
    if not isinstance(data, dict):
        return None
    metrics = data.get("metrics") or {}
    requests = metrics.get("requests") or []
    lr = requests[0] if (requests and isinstance(requests[0], dict)) else None
    if lr is not None:
        if key == "duration_s":
            prompt_ms = lr.get("prompt_ms")
            decode_ms = lr.get("decode_ms")
            if prompt_ms is not None or decode_ms is not None:
                return round(((prompt_ms or 0) + (decode_ms or 0)) / 1000.0, 3)
            return lr.get("duration_s")
        if key == "expert_hit_rate":
            value = lr.get("hit_rate")
            return round(value * 100, 1) if isinstance(value, (int, float)) else None
        value = lr.get(key)
        if value is not None:
            return value

    status = data.get("status") or {}
    last_timings = status.get("last_timings") or {}
    nemochonk = (status.get("nemochonk") or {}).get("last_request") or {}
    if key == "prompt_tokens":
        prompt_n = last_timings.get("prompt_n")
        cache_n = last_timings.get("cache_n")
        if prompt_n is not None or cache_n is not None:
            return (prompt_n or 0) + (cache_n or 0)
    if key == "output_tokens":
        return last_timings.get("predicted_n")
    if key == "reused":
        return last_timings.get("cache_n")
    if key == "duration_s":
        prompt_ms = last_timings.get("prompt_ms")
        predicted_ms = last_timings.get("predicted_ms")
        if prompt_ms is not None or predicted_ms is not None:
            return round(((prompt_ms or 0) + (predicted_ms or 0)) / 1000.0, 3)
    if key == "expert_hit_rate":
        value = nemochonk.get("expert_hit_rate")
        return round(value * 100, 1) if isinstance(value, (int, float)) else None
    return None


@dataclass(frozen=True, kw_only=True)
class StrataSensorDescription(SensorEntityDescription):
    value_fn: Callable[[dict[str, Any]], Any]
    enabled_default: bool = True


SENSORS: tuple[StrataSensorDescription, ...] = (
    StrataSensorDescription(
        key="state",
        translation_key="state",
        device_class=SensorDeviceClass.ENUM,
        options=["unloaded", "idle", "reading", "generating"],
        value_fn=lambda d: (
            _live(d, "state") or ("idle" if d["status"].get("loaded") else "unloaded")
        ),
    ),
    StrataSensorDescription(
        key="model",
        translation_key="model",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d["status"].get("model"),
    ),
    StrataSensorDescription(
        key="tokens_per_second",
        translation_key="tokens_per_second",
        native_unit_of_measurement="tok/s",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: (
            _live(d, "tok_s")
            or ((d["status"].get("last_timings") or {}).get("predicted_per_second"))
        ),
    ),
    StrataSensorDescription(
        key="prompt_tokens_per_second",
        translation_key="prompt_tokens_per_second",
        native_unit_of_measurement="tok/s",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: (d["status"].get("last_timings") or {}).get(
            "prompt_per_second"
        ),
    ),
    StrataSensorDescription(
        key="requests",
        translation_key="requests",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda d: (d["status"].get("activity") or {}).get("requests"),
    ),
    StrataSensorDescription(
        key="queued",
        translation_key="queued",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _live(d, "queued"),
    ),
    StrataSensorDescription(
        key="context",
        translation_key="context",
        entity_category=EntityCategory.DIAGNOSTIC,
        native_unit_of_measurement="tokens",
        value_fn=lambda d: (d["status"].get("context") or {}).get("native"),
    ),
    StrataSensorDescription(
        key="uptime",
        translation_key="uptime",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d["status"].get("uptime_s"),
    ),
    StrataSensorDescription(
        key="gpu_utilization",
        translation_key="gpu_utilization",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _machine(d, "gpu", "util_pct"),
    ),
    StrataSensorDescription(
        key="gpu_temperature",
        translation_key="gpu_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _machine(d, "gpu", "temp_c"),
    ),
    StrataSensorDescription(
        key="gpu_power",
        translation_key="gpu_power",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _machine(d, "gpu", "power_w"),
    ),
    StrataSensorDescription(
        key="vram_used",
        translation_key="vram_used",
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.MEBIBYTES,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _machine(d, "gpu", "used_mib"),
    ),
    StrataSensorDescription(
        key="ram_used",
        translation_key="ram_used",
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.GIBIBYTES,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _machine(d, "ram", "used_gib"),
    ),
    StrataSensorDescription(
        key="total_input_tokens",
        translation_key="total_input_tokens",
        native_unit_of_measurement="tokens",
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon="mdi:import",
        value_fn=lambda d: (d.get("token_totals") or {}).get("input"),
    ),
    StrataSensorDescription(
        key="total_output_tokens",
        translation_key="total_output_tokens",
        native_unit_of_measurement="tokens",
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon="mdi:export",
        value_fn=lambda d: (d.get("token_totals") or {}).get("output"),
    ),
    StrataSensorDescription(
        key="total_cache_tokens",
        translation_key="total_cache_tokens",
        native_unit_of_measurement="tokens",
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon="mdi:cached",
        value_fn=lambda d: (d.get("token_totals") or {}).get("cache"),
    ),
    # --- Last request ---
    StrataSensorDescription(
        key="last_request_input_tokens",
        translation_key="last_request_input_tokens",
        native_unit_of_measurement="tokens",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: _last_request(d, "prompt_tokens"),
    ),
    StrataSensorDescription(
        key="last_request_output_tokens",
        translation_key="last_request_output_tokens",
        native_unit_of_measurement="tokens",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: _last_request(d, "output_tokens"),
    ),
    StrataSensorDescription(
        key="last_request_cache_tokens",
        translation_key="last_request_cache_tokens",
        native_unit_of_measurement="tokens",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: _last_request(d, "reused"),
    ),
    StrataSensorDescription(
        key="last_request_duration",
        translation_key="last_request_duration",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: _last_request(d, "duration_s"),
    ),
    StrataSensorDescription(
        key="last_request_expert_hit_rate",
        translation_key="last_request_expert_hit_rate",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: _last_request(d, "expert_hit_rate"),
    ),
    # --- Live progress (disabled by default) ---
    StrataSensorDescription(
        key="live_prompt_read",
        translation_key="live_prompt_read",
        native_unit_of_measurement="tokens",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        enabled_default=False,
        value_fn=lambda d: _live(d, "prompt_read"),
    ),
    StrataSensorDescription(
        key="live_prompt_total",
        translation_key="live_prompt_total",
        native_unit_of_measurement="tokens",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        enabled_default=False,
        value_fn=lambda d: _live(d, "prompt_total"),
    ),
    StrataSensorDescription(
        key="live_generated",
        translation_key="live_generated",
        native_unit_of_measurement="tokens",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        enabled_default=False,
        value_fn=lambda d: _live(d, "generated"),
    ),
    StrataSensorDescription(
        key="live_phase",
        translation_key="live_phase",
        entity_category=EntityCategory.DIAGNOSTIC,
        enabled_default=False,
        value_fn=lambda d: _live(d, "phase"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: StrataConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities(StrataSensor(entry, desc) for desc in SENSORS)


class StrataSensor(StrataEntity, SensorEntity):
    entity_description: StrataSensorDescription

    def __init__(
        self, entry: StrataConfigEntry, description: StrataSensorDescription
    ) -> None:
        super().__init__(entry, description.key)
        self.entity_description = description
        self._attr_entity_registry_enabled_default = description.enabled_default

    @property
    def native_value(self) -> Any:
        data = self.coordinator.data
        if not data:
            return None
        return self.entity_description.value_fn(data)
