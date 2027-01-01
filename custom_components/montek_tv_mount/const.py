"""Constants for the monTEK TV mount integration."""

from datetime import timedelta
from typing import Final

DOMAIN: Final = "montek_tv_mount"

CONF_LOCAL_KEY: Final = "local_key"

MANUFACTURER: Final = "monTEK"
DEFAULT_NAME: Final = "Motorized TV Solution"

PROTOCOL_VERSION: Final = 3.5
SOCKET_TIMEOUT: Final = 5
LOCAL_KEY_LENGTH: Final = 16
SCAN_INTERVAL: Final = timedelta(seconds=30)

# Data points, as published in the Tuya device model 000004ur2w.
DP_MOVE: Final = "101"
DP_MODEL: Final = "102"
DP_MEMORY: Final = "103"
DP_FAULT: Final = "105"

MOVE_UP: Final = "move_up"
MOVE_DOWN: Final = "move_down"
MOVE_DEFAULT: Final = "move_default"
# The data point also accepts "cancel", but that does not stop the motor.
MOVE_STOP: Final = "move_stop"

MEMORY_RECALL_HOME: Final = "recall_home"
