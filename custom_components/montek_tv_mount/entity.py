"""Base entity for the monTEK TV mount."""

from homeassistant.const import CONF_DEVICE_ID
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DEFAULT_NAME, DOMAIN, DP_MODEL, MANUFACTURER
from .coordinator import MountCoordinator


class MountEntity(CoordinatorEntity[MountCoordinator]):
    """An entity of the mount."""

    _attr_has_entity_name = True

    def __init__(
        self, coordinator: MountCoordinator, description: EntityDescription
    ) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)
        self.entity_description = description
        device_id = coordinator.config_entry.data[CONF_DEVICE_ID]
        self._attr_unique_id = f"{device_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            manufacturer=MANUFACTURER,
            model=coordinator.data.get(DP_MODEL),
            name=DEFAULT_NAME,
        )
