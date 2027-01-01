"""Fault sensors of the monTEK TV mount."""

from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import DP_FAULT
from .coordinator import MountConfigEntry
from .entity import MountEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class MountFaultDescription(BinarySensorEntityDescription):
    """A fault, reported as one bit of the fault data point."""

    bit: int


FAULTS = tuple(
    MountFaultDescription(
        key=f"fault_{number}",
        translation_key=f"fault_{number}",
        device_class=BinarySensorDeviceClass.PROBLEM,
        entity_category=EntityCategory.DIAGNOSTIC,
        bit=number - 1,
    )
    for number in (1, 2)
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MountConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the fault sensors."""
    async_add_entities(
        MountFaultSensor(entry.runtime_data, description) for description in FAULTS
    )


class MountFaultSensor(MountEntity, BinarySensorEntity):
    """A fault reported by the mount."""

    entity_description: MountFaultDescription

    @property
    def is_on(self) -> bool | None:
        """Return whether the fault is active, or None if it is not reported."""
        faults = self.coordinator.data.get(DP_FAULT)
        if not isinstance(faults, int):
            return None
        return bool(faults >> self.entity_description.bit & 1)
