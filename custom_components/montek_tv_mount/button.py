"""Buttons that control the monTEK TV mount."""

from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .client import (
    MountConnectionError,
    MountError,
    MountRejectedError,
    MountUnconfirmedError,
)
from .const import (
    DOMAIN,
    DP_MEMORY,
    DP_MOVE,
    MEMORY_RECALL_HOME,
    MOVE_DEFAULT,
    MOVE_DOWN,
    MOVE_UP,
)
from .coordinator import MountConfigEntry
from .entity import MountEntity

# The client serialises commands itself.
PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class MountButtonDescription(ButtonEntityDescription):
    """A button that writes one value to one data point."""

    dp: str
    value: str


def _button(
    key: str, dp: str, value: str, category: EntityCategory | None = None
) -> MountButtonDescription:
    return MountButtonDescription(
        key=key, translation_key=key, dp=dp, value=value, entity_category=category
    )


BUTTONS = (
    _button("move_up", DP_MOVE, MOVE_UP),
    _button("move_down", DP_MOVE, MOVE_DOWN),
    _button("default_position", DP_MOVE, MOVE_DEFAULT),
    _button("center_position", DP_MEMORY, MEMORY_RECALL_HOME),
    *(_button(f"recall_position_{n}", DP_MEMORY, f"recall{n}") for n in (1, 2, 3)),
    # Saving overwrites a position. As configuration entities, these buttons
    # stay out of generated dashboards and area-wide actions.
    *(
        _button(f"save_position_{n}", DP_MEMORY, f"mem{n}", EntityCategory.CONFIG)
        for n in (1, 2, 3)
    ),
)
STOP = ButtonEntityDescription(key="stop", translation_key="stop")


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MountConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the buttons."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            MountStopButton(coordinator, STOP),
            *(MountButton(coordinator, description) for description in BUTTONS),
        ]
    )


def _as_home_assistant_error(err: MountError) -> HomeAssistantError:
    """Translate a client error into a message for the user."""
    if isinstance(err, MountUnconfirmedError):
        key = "command_unconfirmed"
    elif isinstance(err, MountRejectedError):
        key = "command_rejected"
    elif isinstance(err, MountConnectionError):
        key = "command_not_sent"
    else:
        key = "command_failed"
    return HomeAssistantError(
        translation_domain=DOMAIN,
        translation_key=key,
        translation_placeholders={"error": str(err)},
    )


class MountButton(MountEntity, ButtonEntity):
    """A button that starts a movement or saves a position."""

    entity_description: MountButtonDescription

    async def async_press(self) -> None:
        """Send the command once."""
        description = self.entity_description
        try:
            await self.coordinator.client.async_send(description.dp, description.value)
        except MountError as err:
            raise _as_home_assistant_error(err) from err


class MountStopButton(MountEntity, ButtonEntity):
    """The stop button."""

    @property
    def available(self) -> bool:
        """Stay usable after a failed poll, so that a stop can always be tried."""
        return True

    async def async_press(self) -> None:
        """Stop the motor."""
        try:
            await self.coordinator.client.async_stop()
        except MountError as err:
            raise _as_home_assistant_error(err) from err
