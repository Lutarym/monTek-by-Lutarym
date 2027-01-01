"""Local Tuya 3.5 client for the monTEK TV mount.

Every operation opens its own connection. Operations are serialised, because
the mount is not expected to serve several local connections at once.
"""

import asyncio
from collections.abc import Callable
from typing import Any

import tinytuya
from tinytuya.core import command_types, error_helper

from .const import (
    DP_MEMORY,
    DP_MOVE,
    LOCAL_KEY_LENGTH,
    MOVE_STOP,
    PROTOCOL_VERSION,
    SOCKET_TIMEOUT,
)

STATUS_ATTEMPTS = 2
STOP_ATTEMPTS = 3
RETRY_DELAY = 0.5

_CONTROL_COMMANDS = (command_types.CONTROL, command_types.CONTROL_NEW)


class MountError(Exception):
    """Base class for errors while talking to the mount."""


class MountConnectionError(MountError):
    """The mount could not be reached. A command was not sent."""


class MountKeyError(MountConnectionError):
    """The mount did not complete the encrypted handshake.

    This is what a wrong local key looks like, but a mount that is busy with
    another connection can look the same.
    """


class MountUnconfirmedError(MountError):
    """A command was sent, but the mount did not confirm it."""


class MountRejectedError(MountError):
    """The mount answered, but refused the command."""


class MountResponseError(MountError):
    """The mount answered the status query without usable data."""


class MountClient:
    """Talk to one mount over the local network."""

    def __init__(self, device_id: str, host: str, local_key: str) -> None:
        """Store the connection data. Does not open a connection."""
        self._device_id = device_id
        self._host = host
        self._local_key = local_key
        self._lock = asyncio.Lock()

    async def async_get_status(self) -> dict[str, Any]:
        """Return the data points the mount reports."""
        for attempt in range(1, STATUS_ATTEMPTS + 1):
            try:
                # The lock is released between attempts, so that a waiting
                # stop command goes first.
                return await self._async_run(self._get_status)
            except MountError:
                if attempt == STATUS_ATTEMPTS:
                    raise
            await asyncio.sleep(RETRY_DELAY)
        raise AssertionError("unreachable")

    async def async_send(self, dp: str, value: str) -> None:
        """Send a command exactly once.

        A lost confirmation must not trigger a second movement, so this never
        retries.
        """
        await self._async_run(self._send, dp, value)

    async def async_stop(self) -> None:
        """Stop the motor. Retried, because repeating a stop is harmless."""
        async with self._lock:
            for attempt in range(1, STOP_ATTEMPTS + 1):
                try:
                    await asyncio.to_thread(self._send, DP_MOVE, MOVE_STOP)
                except MountError:
                    if attempt == STOP_ATTEMPTS:
                        raise
                else:
                    return

    async def _async_run[**P, R](
        self, func: Callable[P, R], *args: P.args, **kwargs: P.kwargs
    ) -> R:
        async with self._lock:
            return await asyncio.to_thread(func, *args, **kwargs)

    def _connect(self, *, wait_for_data: bool) -> tinytuya.Device:
        """Create a TinyTuya device. It connects on first use."""
        if len(self._local_key) != LOCAL_KEY_LENGTH:
            raise MountKeyError("The local key must have 16 characters")
        device = tinytuya.Device(
            self._device_id,
            address=self._host,
            local_key=self._local_key,
            version=PROTOCOL_VERSION,
            connection_timeout=SOCKET_TIMEOUT,
            connection_retry_limit=1,
            connection_retry_delay=0,
            send_retry_limit=0,
        )
        # Without this, TinyTuya keeps listening for a full timeout after the
        # mount has already acknowledged a command.
        device.set_retry(wait_for_data)
        return device

    def _get_status(self) -> dict[str, Any]:
        device = self._connect(wait_for_data=True)
        try:
            result = device.status()
        finally:
            device.close()

        if isinstance(result, dict) and "Err" in result:
            _raise_for_connection(result)
            raise MountResponseError(result["Error"])
        dps = result.get("dps") if isinstance(result, dict) else None
        if not isinstance(dps, dict) or not {DP_MOVE, DP_MEMORY} & dps.keys():
            raise MountResponseError("The status does not contain the expected data")
        return dps

    def _send(self, dp: str, value: str) -> None:
        device = self._connect(wait_for_data=False)
        try:
            result = device.set_value(dp, value)
        finally:
            device.close()

        # The handshake messages are recorded in raw_sent too, so look at the
        # command to see whether ours went out.
        sent = device.raw_sent
        if sent is None or sent.cmd not in _CONTROL_COMMANDS:
            if isinstance(result, dict) and "Err" in result:
                _raise_for_connection(result)
            raise MountConnectionError("The command could not be sent")
        if device.cmd_retcode:
            raise MountRejectedError(f"Return code {device.cmd_retcode}")
        if not device.raw_recv:
            raise MountUnconfirmedError("No confirmation received")


def _raise_for_connection(result: dict[str, Any]) -> None:
    """Raise if a TinyTuya error result means the mount was not reached."""
    code = int(result["Err"])
    if code == error_helper.ERR_KEY_OR_VER:
        raise MountKeyError(result["Error"])
    if code in (
        error_helper.ERR_CONNECT,
        error_helper.ERR_OFFLINE,
        error_helper.ERR_TIMEOUT,
    ):
        raise MountConnectionError(result["Error"])
