"""The monTEK TV mount integration."""

from homeassistant.const import CONF_DEVICE_ID, CONF_HOST, Platform
from homeassistant.core import HomeAssistant

from .client import MountClient
from .const import CONF_LOCAL_KEY
from .coordinator import MountConfigEntry, MountCoordinator

PLATFORMS = [Platform.BINARY_SENSOR, Platform.BUTTON]


async def async_setup_entry(hass: HomeAssistant, entry: MountConfigEntry) -> bool:
    """Set up the mount. Only reads the status, never sends a command."""
    client = MountClient(
        entry.data[CONF_DEVICE_ID], entry.data[CONF_HOST], entry.data[CONF_LOCAL_KEY]
    )
    coordinator = MountCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: MountConfigEntry) -> bool:
    """Unload the mount."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
