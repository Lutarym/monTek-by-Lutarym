"""Status polling for the monTEK TV mount."""

import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import MountClient, MountError, MountKeyError
from .const import DOMAIN, SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)

type MountConfigEntry = ConfigEntry[MountCoordinator]


class MountCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Poll the data points. This only reads and never moves the mount."""

    config_entry: MountConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: MountConfigEntry, client: MountClient
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=SCAN_INTERVAL,
        )
        self.client = client

    async def _async_update_data(self) -> dict[str, Any]:
        """Read the data points."""
        try:
            dps = await self.client.async_get_status()
        except MountKeyError as err:
            # Ask for a new key, but keep polling: a busy mount fails the same
            # way, and then recovers by itself.
            self.config_entry.async_start_reauth(self.hass)
            raise UpdateFailed(
                translation_domain=DOMAIN, translation_key="invalid_key"
            ) from err
        except MountError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="update_failed",
                translation_placeholders={"error": str(err)},
            ) from err
        # A response can hold only some of the data points.
        return {**(self.data or {}), **dps}
