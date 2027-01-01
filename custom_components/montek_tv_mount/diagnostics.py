"""Diagnostics for the monTEK TV mount."""

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_DEVICE_ID, CONF_HOST
from homeassistant.core import HomeAssistant

from .const import CONF_LOCAL_KEY
from .coordinator import MountConfigEntry

TO_REDACT = {CONF_DEVICE_ID, CONF_HOST, CONF_LOCAL_KEY}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: MountConfigEntry
) -> dict[str, Any]:
    """Return the raw data points and the redacted configuration."""
    coordinator = entry.runtime_data
    return {
        "config": async_redact_data(dict(entry.data), TO_REDACT),
        "last_update_success": coordinator.last_update_success,
        "data_points": coordinator.data,
    }
