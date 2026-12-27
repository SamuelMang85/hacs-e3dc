"""Tests for persisting the powermeter energy guard across restarts."""

from __future__ import annotations

from custom_components.e3dc_rscp.const import DOMAIN
from custom_components.e3dc_rscp.coordinator import ENERGY_GUARD_STORAGE_VERSION


def _storage_key(config_entry) -> str:
    return f"{DOMAIN}.energy_guard.{config_entry.entry_id}"


async def test_load_passes_stored_counters_to_proxy(
    coordinator, config_entry, hass_storage
) -> None:
    """Stored counters are handed to the proxy before the first refresh."""
    hass_storage[_storage_key(config_entry)] = {
        "version": ENERGY_GUARD_STORAGE_VERSION,
        "minor_version": 1,
        "key": _storage_key(config_entry),
        "data": {"counters": {"additional-consumption-4-energy-l1": 123.0}},
    }
    await coordinator.async_load_energy_guard()
    coordinator.proxy.load_energy_counters.assert_called_once_with(
        {"additional-consumption-4-energy-l1": 123.0}
    )


async def test_load_without_stored_data_does_nothing(coordinator) -> None:
    """A first start without stored counters leaves the proxy untouched."""
    await coordinator.async_load_energy_guard()
    coordinator.proxy.load_energy_counters.assert_not_called()


async def test_load_ignores_malformed_data(
    coordinator, config_entry, hass_storage
) -> None:
    """Malformed storage content is ignored."""
    hass_storage[_storage_key(config_entry)] = {
        "version": ENERGY_GUARD_STORAGE_VERSION,
        "minor_version": 1,
        "key": _storage_key(config_entry),
        "data": {"counters": ["not", "a", "dict"]},
    }
    await coordinator.async_load_energy_guard()
    coordinator.proxy.load_energy_counters.assert_not_called()


async def test_save_writes_current_counters(
    coordinator, config_entry, hass_storage
) -> None:
    """Saving stores the proxy's current counters."""
    coordinator.proxy.energy_counters.return_value = {
        "additional-consumption-4-energy-l1": 456.0
    }
    await coordinator.async_save_energy_guard()
    assert hass_storage[_storage_key(config_entry)]["data"] == {
        "counters": {"additional-consumption-4-energy-l1": 456.0}
    }
