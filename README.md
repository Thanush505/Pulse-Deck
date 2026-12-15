# Pulse Deck

Turn an Android phone or tablet into a customizable control panel for a Windows PC. Build a dashboard in Studio, pair the phone, then use touch controls to run shortcuts, adjust app volume, or switch virtual desktops.

**Windows x64 · Android 9+ · Wi-Fi and USB**

[Windows repair ZIP (no EXE)](https://raw.githubusercontent.com/Thanush505/Pulse-Deck/refs/heads/downloads/v2.6.1/PulseDeck-2.6.1-Repair.zip) · [Windows installer](https://raw.githubusercontent.com/Thanush505/Pulse-Deck/refs/heads/downloads/v2.6.1/PulseDeck-2.6.1-Setup.exe) · [Android APK](https://raw.githubusercontent.com/Thanush505/Pulse-Deck/refs/heads/downloads/v2.6.1/PulseDeck-2.6.1.apk) · [Complete kit](https://raw.githubusercontent.com/Thanush505/Pulse-Deck/refs/heads/downloads/v2.6.1/PulseDeck-2.6.1-Kit.zip)

[Source ZIP](https://raw.githubusercontent.com/Thanush505/Pulse-Deck/refs/heads/downloads/v2.6.1/PulseDeck-2.6.1-Source.zip) · [Guide](https://raw.githubusercontent.com/Thanush505/Pulse-Deck/refs/heads/downloads/v2.6.1/PulseDeck-2.6.1-Guide.txt) · [Offline editor](https://raw.githubusercontent.com/Thanush505/Pulse-Deck/refs/heads/downloads/v2.6.1/PulseDeck-2.6.1-Offline.html) · [Command Desk](https://raw.githubusercontent.com/Thanush505/Pulse-Deck/refs/heads/downloads/v2.6.1/PulseDeck-2.6.1-Workspace.json) · [Signed manifest](https://raw.githubusercontent.com/Thanush505/Pulse-Deck/refs/heads/downloads/v2.6.1/PulseDeck-2.6.1-release.json) · [SHA-256 checksums](https://raw.githubusercontent.com/Thanush505/Pulse-Deck/refs/heads/downloads/v2.6.1/SHA256SUMS.txt) · [Release notes](https://github.com/Thanush505/Pulse-Deck/releases/tag/v2.6.1) · [Changelog](CHANGELOG.md)

## v2.6.1 · Panel Designer and in-place Windows updates

- Choose **Add PC app** to search installed apps, browse for an executable or shortcut, or paste its local path. Review the app before saving. Only phones with workspace permission can run these launchers.
- Try five palettes and four layouts in **Panel designer**. Customize individual tiles with gradients, outlines, accent bars and line icons.
- Page changes, Stage mode, panels and tile presses have smoother transitions. Studio respects system motion preferences. Android adds **Settings → Reduce motion**.
- Studio shows save and connection feedback. **Update & restart Windows app** verifies signed application files, keeps the existing launcher and backs up replaced files.

### Upgrade instructions

Save your dashboard and back up the PC database. Choose one Windows method.

1. **Studio shows IN-PLACE UPDATES** — use Check for Updates and confirm the restart.
2. **Original v2.5.2 or v2.6 installation** — quit Pulse Deck in the system tray. Extract the Repair ZIP and run Repair.cmd. Leave the inner update.zip intact. This requires the default installation folder and contains no EXE.
3. **New installation or earlier version** — use the Windows installer.

On Android, open the APK and choose Update. Keep your existing app data. The APK uses the same development certificate as v2.6. The Windows installer is unsigned. The signed manifest covers the installer, APK and application update archive.

133 Python tests passed. Browser tests covered layouts, save and reload, Stage preview and reduced motion. Simulated upgrades from 2.5.2 and 2.6 retained the original launcher. Physical Windows and Android installs remain untested.

![Panel Designer controls](docs/designer261.png)

![Lagoon dashboard with the Tall left layout](docs/dashboard261.png)

## Getting started with Smart tools

1. Request trusted pairing on Android. Compare IDs and approve in **Studio → Devices**. Use private Wi-Fi, USB tethering or Auto USB + Wi-Fi. Direct USB lacks HTTPS.
2. Open **Smart tools → Permissions** on the PC. Allow only the features this phone needs. Review old text and classic touchpad grants separately. Use **Emergency stop** in Studio or the tray to suspend input and automation.
3. Try **Workspaces → Coding**. Replace the targets with apps you use, expand a step to set its monitor, position or audio, then save. Choose **Assign tile → Save to PC**. Android Settings includes the same remote controls. Launch targets stay on the PC.
4. On Android, use **Pad** and **Keyboard** to move the pointer, drag, scroll and send shortcuts. Combined mode shows both. For text or emoji use Insert text. Windows security boundaries still apply.
5. Open **Pulse Icon Studio** in the inspector. Apply a variant or import an image, set a pressed or active state and save. Assigned images travel with your dashboard backup. Unassigned collections can be exported separately.

![Workspace editor in Studio demo mode](docs/workspace26.png)
![Pulse Icon Studio with generated variants](docs/icons26.png)

### Privacy and automatic locking

Clipboard capture starts off. History is encrypted for the current Windows user. Exclude sensitive apps before enabling it. Filtering is best effort. Android only reads the clipboard on request, and only explicitly shared items are listed. Transfers use plain text or reduced-size PNGs. Windows can retain HTML locally.

Proximity Lock requires a trusted phone and a separate lock grant. Start the Android connection monitor, then enable the BLE beacon for Bluetooth mode. Signal strength and network loss are approximate. Leave time for Wi-Fi and USB switching and test cancellation before relying on automatic locking. The PC never unlocks automatically.

![Clipboard sharing controls with sample text](docs/clips26.png)
![Proximity Lock timing and device selection](docs/lock26.png)

See the [installed guide](README.txt) for setup, restrictions and recovery and [validation report](docs/validation26.md) for test coverage.

## Dashboard sync in v2.5.1

1. Connect the phone and turn off **Auto** if you want it to follow Studio.
2. Open a page like **Media** and click **Save to PC**. Paired controllers receive the dashboard and open the selected page once, including in Android Stage mode. You can still swipe freely.
3. For continuous updates, enable **Live sync** in the Studio header. It publishes the current draft, then saves edits after a short pause and sends page changes. The switch starts off each session. Turn it off to keep further edits local.

A page request expires after one minute. If your phone was offline, save again after reconnecting. The phone shows live readings while Studio uses sample values.

## Interface refresh in v2.5

- **Windows** — Studio separates page tabs from editing tools and keeps Pair phone and Save to PC together. The widget library uses new line icons. The native control center gives Studio and pairing more room.
- **Android** — Separate Wi-Fi and USB cards guide pairing. The controller adds clearer touch feedback, wider spacing between page tabs, and a volume slider that matches your dashboard accent.

Your dashboard format, shortcuts, and connection options are unchanged.

![Pulse Deck Studio 2.5.2 showing the widget library, Command Desk dashboard and tile inspector with simulated readings](docs/studio.png)

## What you can do

- **Build a dashboard.** Start with a template or design up to eight pages with nine tiles each. Customize icons, colors, gestures, folders, sliders, and dials.
- **Automate repetitive work.** Combine actions, pauses, and conditional steps. Rehearse a workflow in Studio before sending keystrokes. Enable focus checks to stop when another app takes focus.
- **Control Windows.** Switch desktops, snap windows, run presentations, adjust per-app audio, and inspect recent CPU, RAM, GPU, and disk readings.
- **Organize your day.** Track tasks, run focus sessions, and see Studio alerts and overdue tasks on your phone.

## Try Studio without a phone

The demo runs locally with simulated PC controls and a temporary dashboard. From the repository root, use Python 3.12 in a virtual environment.

```sh
python -m pip install -r requirements.txt
python deck.py --demo
```

Open the **Studio link** printed in the terminal. Choose **Templates → Command Desk → Stage preview**. Export any layout you want to keep before stopping the demo with Ctrl+C.

## Connect a phone to Windows

For the packaged apps, install both downloads above, launch Pulse Deck on Windows, connect both devices to the same private Wi-Fi network and continue with step 3. To build from source, follow the [Android build instructions](BUILD.txt) and start at step 1.

1. Install 64-bit Python 3.12 with the Windows Python launcher. Clone or download this repository and extract it if needed.
2. Connect both devices to the same private Wi-Fi network. Run **Start.cmd** on Windows. The first run creates a virtual environment and installs dependencies.
3. Allow Pulse Deck through Windows Firewall on private networks only. In Studio, choose **Pair phone** and select the PC's Wi-Fi adapter.
4. In the Android app, choose **Scan QR code** and scan the QR on your PC. Keep the QR and pairing code private.
5. For automatic reconnection, request trusted pairing in Android settings. In **Studio → Devices**, compare the device IDs before approving.
6. Choose a template, review its actions, and select **Save to PC**. Export your existing dashboard before replacing it.

### Choose a connection

| Mode | Windows launcher | Setup |
| --- | --- | --- |
| Wi-Fi | [Start.cmd](Start.cmd) | Use the same private network and select the Wi-Fi adapter. |
| USB tethering | [Start.cmd](Start.cmd) | Connect a data cable, enable USB tethering, and select the tethering adapter. No USB debugging required. |
| Auto USB + Wi-Fi | [Auto.cmd](Auto.cmd) | Pair over Wi-Fi first. Use one authorized USB phone for automatic switching. |
| Direct USB | [USB.cmd](USB.cmd) | Uses an HTTP loopback bridge. Trusted HTTPS features are unavailable in this mode. |

Auto and Direct USB require [Android SDK Platform Tools](https://developer.android.com/tools/releases/platform-tools) with `adb` on PATH and USB debugging enabled on a trusted computer. Quit the running Pulse Deck tray app before changing launchers. If a command fails during a connection change, check the PC before repeating it.

## Update checks

For a Windows upgrade from v2.3, export your layout, quit Pulse Deck in the tray, back up the database, and uninstall the old version before installing v2.5.2. On Android, install the matching signed APK over the existing app to keep your data.

Both apps check the latest stable GitHub release at startup and roughly every six hours while active. Check on demand in **Studio → Check for Updates** or **Android → Settings → Check for Updates**. Studio can fetch the verified installer and APK. Android can save the verified APK directly. Open the downloaded package and approve installation on each device. Keep both on the same version.

See [Publishing updates](UPDATES.md) for the required asset names, manifest signature and release process. Local controls work without internet access.

## New in v2.3

- Keep up to 12 text clips in the Android clipboard panel, search them, and star favorites. Closing the panel clears the shelf.
- Pin active apps in the mixer and restore a previously muted level.
- Configure three floating toolbar shortcuts per PC under **Startup & connection**.
- Send one document from Android to Studio over a trusted HTTPS connection.

### Send a file

In **Studio → Devices**, choose **Allow file** for your phone. On Android, select **Settings → Send file to PC**. Choose a PDF, PNG, JPEG, or UTF-8 TXT file up to 2 MiB and confirm the destination. Select **Download file** in Studio, verify the saved copy, then select **Discard**.

![Studio file inbox showing a received document and download and discard controls](docs/inbox.png)

Permission expires after five minutes. A received file stays in memory for up to five minutes after receipt. Downloading leaves the pending copy in the inbox. SHA-256 verifies transfer integrity. Only open files you trust.

## Development

| Path | Purpose |
| --- | --- |
| [deck.py](deck.py) and [backend.py](backend.py) | Windows service, controller requests, and dashboard state |
| [studio.html](studio.html) and [studio.py](studio.py) | Local dashboard editor |
| [android/](android/) | Native Android controller and build script |
| [SDK.md](SDK.md) and [plugins/](plugins/) | Action pack format and examples |
| [BUILD.txt](BUILD.txt) | Windows packaging, Android signing, and offline editor build |
| [README.txt](README.txt) | Full user guide, upgrades, and troubleshooting |

Run the backend tests or generate the standalone offline editor after installing the Python dependencies.

```sh
python -m unittest -v
python make_offline.py PulseDeck-Offline.html
```

The offline editor can export layouts for Studio. Live controls require the Windows service. Windows data is stored under `%LOCALAPPDATA%\PulseDeck`. Quit the tray app before backing up `pulse.sqlite3`. Keep databases, signing keys, and passwords outside version control.

**Testing status** — Backend and update tests run with Python unittest. Physical Android and Windows pairing, USB handoff, and hardware controls still need real-device validation.
