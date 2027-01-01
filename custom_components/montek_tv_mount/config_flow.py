"""Config flow for the monTEK TV mount."""

from collections.abc import Mapping
import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_DEVICE_ID, CONF_HOST
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .client import MountClient, MountConnectionError, MountKeyError, MountResponseError
from .const import CONF_LOCAL_KEY, DEFAULT_NAME, DOMAIN, LOCAL_KEY_LENGTH

_LOGGER = logging.getLogger(__name__)

_KEY_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))
_KEY_SCHEMA = vol.Schema({vol.Required(CONF_LOCAL_KEY): _KEY_SELECTOR})
_RECONFIGURE_SCHEMA = vol.Schema(
    {vol.Required(CONF_HOST): str, vol.Required(CONF_LOCAL_KEY): _KEY_SELECTOR}
)
_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOST): str,
        vol.Required(CONF_DEVICE_ID): str,
        vol.Required(CONF_LOCAL_KEY): _KEY_SELECTOR,
    }
)


class MountConfigFlow(ConfigFlow, domain=DOMAIN):
    """Ask for the connection data and check it by reading the status."""

    VERSION = 1

    async def _async_validate(self, data: Mapping[str, Any]) -> dict[str, str]:
        """Read the status once. Returns the form errors."""
        if len(data[CONF_LOCAL_KEY]) != LOCAL_KEY_LENGTH:
            return {CONF_LOCAL_KEY: "invalid_key_length"}
        client = MountClient(
            data[CONF_DEVICE_ID], data[CONF_HOST], data[CONF_LOCAL_KEY]
        )
        try:
            await client.async_get_status()
        except MountKeyError:
            return {"base": "invalid_auth"}
        except MountConnectionError:
            return {"base": "cannot_connect"}
        except MountResponseError:
            return {"base": "unexpected_response"}
        except Exception:
            _LOGGER.exception("Unexpected error while checking the connection")
            return {"base": "unknown"}
        return {}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Set up a mount."""
        errors: dict[str, str] = {}
        if user_input is not None:
            user_input = _strip(user_input)
            await self.async_set_unique_id(user_input[CONF_DEVICE_ID])
            self._abort_if_unique_id_configured()
            errors = await self._async_validate(user_input)
            if not errors:
                return self.async_create_entry(title=DEFAULT_NAME, data=user_input)
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                _USER_SCHEMA, _without_key(user_input)
            ),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Change the address or the local key."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            user_input = _strip(user_input)
            errors = await self._async_validate({**entry.data, **user_input})
            if not errors:
                return self.async_update_reload_and_abort(
                    entry, data_updates=user_input
                )
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                _RECONFIGURE_SCHEMA, _without_key(user_input or entry.data)
            ),
            errors=errors,
        )

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Handle a mount that no longer accepts the local key."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the new local key."""
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            user_input = _strip(user_input)
            errors = await self._async_validate({**entry.data, **user_input})
            if not errors:
                return self.async_update_reload_and_abort(
                    entry, data_updates=user_input
                )
        return self.async_show_form(
            step_id="reauth_confirm", data_schema=_KEY_SCHEMA, errors=errors
        )


def _strip(user_input: dict[str, Any]) -> dict[str, Any]:
    """Remove whitespace picked up by copy and paste."""
    return {key: value.strip() for key, value in user_input.items()}


def _without_key(data: Mapping[str, Any] | None) -> dict[str, Any]:
    """Return form values without the secret, so it is never sent back."""
    return {key: value for key, value in (data or {}).items() if key != CONF_LOCAL_KEY}
