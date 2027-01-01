# monTek by Lutarym

[Deutsch](README.md) | **English** | [Français](README.fr.md) | [Español](README.es.md) | [日本語](README.ja.md)

Home Assistant integration for the motorized monTEK TV ceiling mount. Controls the mount directly over the local network (Tuya protocol 3.5, TinyTuya), without the Tuya cloud.

## Installation

### With HACS

1. Open HACS, then the menu in the top right corner, then *Custom repositories*
2. Enter the URL `https://github.com/Lutarym/monTek-by-Lutarym`, category *Integration*
3. Search for *monTek by Lutarym* and install it
4. Restart Home Assistant

### Manually

Copy the folder `custom_components/montek_tv_mount` into your `config` directory, so that the path `config/custom_components/montek_tv_mount/manifest.json` exists. Then restart Home Assistant.

## Setup

1. Give the mount a fixed IP address in your router.
2. Settings > Devices & services > Add integration > **monTek by Lutarym**.
3. Enter the IP address, device ID and local key. To check them, only the status is read; the mount does not move.

[Find the device ID and local key](#find-the-device-id-and-local-key) explains where to get these two values. Home Assistant stores the key in its configuration, so it is also part of backups.

You can change the IP address and local key later with “Reconfigure”.

## Find the device ID and local key

Both are on the Tuya developer platform. Access is free and only needed once; after that, the integration works without the cloud. Tuya changes its menus from time to time, so some names may differ (as of January 2027).

### 1. Pair the mount in the app

The mount must be set up in the **Smart Life** or **Tuya Smart** app, with a real account and not as a guest.

### 2. Create a developer account and a project

1. Sign up at [iot.tuya.com](https://iot.tuya.com/). This is a separate account; your app login does not work here.
2. Choose *Cloud* > *Development* > **Create Cloud Project**.
3. Enter any name, and choose **Smart Home** for both *Industry* and *Development Method*.
4. For *Data Center*, choose the region of your app account. For the United Kingdom this is normally **Central Europe Data Center**, for the United States and Canada **Western America Data Center**. Tuya has a [list of all countries](https://github.com/tuya/tuya-home-assistant/blob/main/docs/regions_dataCenters.md).
5. Confirm the suggested API services. **IoT Core** must be included.

### 3. Link your app account

1. Open the *Devices* tab in the project, then **Link Tuya App Account** (or *Link App Account*) > **Add App Account**. A QR code appears.
2. In the app, open the scanner at the top right of the *Me* tab, scan the QR code and confirm.
3. If you are asked, choose *Automatic* and *Read Only Status*. That is enough to read the values.

### 4. Copy the device ID

The mount is now in the device list on the *Devices* tab, usually as “Motorized TV Solution”. The **Device ID** column holds the device ID.

### 5. Get the local key

1. Open *Cloud* > **API Explorer** and select the same data center as in the project at the top.
2. Under *Device Management*, choose **Query Device Details**.
3. Enter the device ID in `device_id` and press **Submit Request**.
4. In the response, the field **`local_key`** is under `result`:

```json
{
  "result": {
    "id": "YOUR_DEVICE_ID",
    "local_key": "YOUR_LOCAL_KEY"
  },
  "success": true
}
```

Copy the value without the quotation marks. It has exactly 16 characters and can contain special characters.

**Keep the local key secret.** Anyone who knows it and is on the same network can control the mount. Do not post it in screenshots, issues or forums.

### If something does not work

| Problem | Solution |
|---|---|
| No devices in the list | Usually the wrong data center. Add another one to the project, for example *Western Europe*, and link the app account again. |
| The QR code cannot be scanned | Reload the page. Turn off browser extensions for dark mode. |
| `No permissions` or subscription expired | The free trial of *IoT Core* is limited in time. Request **Extend Trial Period** under *Cloud* > *Cloud Services* > *IoT Core*. An integration that is already set up keeps working without the extension. |
| The integration later reports a wrong key | Pairing the mount again in the app creates a new local key. Repeat step 5 and enter the new key in Home Assistant. |

## Controls

| Button | DP | Value |
|---|---|---|
| Up | 101 | `move_up` |
| Down | 101 | `move_down` |
| Stop | 101 | `move_stop` |
| Default position | 101 | `move_default` |
| Center position | 103 | `recall_home` |
| Recall position 1–3 | 103 | `recall1`–`recall3` |
| Save position 1–3 | 103 | `mem1`–`mem3` |

**Note:** Whether “Default position” works may depend on the model. On a mount with the identifier `P:PLB-M07 T:2025.06`, the button did not cause any movement; all other buttons work there.

There are also two diagnostic sensors for fault 1 and fault 2 (DP 105).

**Using the memory:** Move the mount to the position you want, press “Stop”, then “Save position 1”. This overwrites the memory slot without asking. That is why the save buttons are under “Configuration” on the device page and not on the automatic dashboard.

## Behavior

- Starting, reloading and polling only read data. A command is only sent when you press a button.
- “Up” and “Down” keep moving until you press “Stop” or the mount stops by itself.
- Movement and save commands are sent exactly once. If the confirmation is missing, you get an error message instead of a second movement.
- “Stop” sends `move_stop`, never `cancel`, and is sent up to three times if it is not confirmed. The button stays usable even after a failed poll. Without a network connection it cannot stop the mount: keep the remote control at hand.
- The status is read every 30 seconds. If the mount cannot be reached, the other buttons are “unavailable” until it answers again.
- Position, end stops and movement are not shown, because the mount has not reported them so far.
