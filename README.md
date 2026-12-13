# Pulse Deck

Turn an Android phone or tablet into a customizable control panel for a Windows PC. Build a dashboard in Studio, pair the phone, then use touch controls to run shortcuts, adjust app volume, or switch virtual desktops.

**v2.5.2** · Windows x64 · Android 9+ · Wi-Fi and USB

[Windows installer](https://raw.githubusercontent.com/Thanush505/Pulse-Deck/4b7c4c1d713649193f5646feca724e28b0946d68/PulseDeck-2.5.2-Setup.exe) · [Android APK](https://raw.githubusercontent.com/Thanush505/Pulse-Deck/4b7c4c1d713649193f5646feca724e28b0946d68/PulseDeck-2.5.2.apk) · [Complete kit](https://raw.githubusercontent.com/Thanush505/Pulse-Deck/4b7c4c1d713649193f5646feca724e28b0946d68/PulseDeck-2.5.2-Kit.zip) · [Release notes](https://github.com/Thanush505/Pulse-Deck/releases/tag/v2.5.2) · [Changelog](CHANGELOG.md)

**Upgrading from v2.5 or v2.5.1? Install this release manually once.** Export your Studio draft and quit Pulse Deck from the Windows tray. Run the installer over your existing installation. Open the APK on Android and choose Update. Keep your app data. Earlier versions only detect attached release files, and this release uses the GitHub downloads branch.

## New in v2.5.2

- **Windows and Android updates** — Check for Updates displays installed and latest versions, release notes, progress and retry options. Both clients prefer attached packages and use the matching downloads branch if attachments are incomplete. The signed manifest and SHA-256 checks are required for either source.
- **Media page** — Now Playing caches artwork with an application-owned Android view tag. A failed widget can no longer send the whole dashboard back to pairing. Temporary connection retries keep the current page. Revoked or expired untrusted sessions still require pairing.
- **Windows icon** — The launcher, shortcuts, installer, uninstaller, native control center, tray and Studio favicon use the same waveform as Android.

110 Python tests passed. Upgrade checks covered v2.5 and v2.5.1 databases and simulated version detection. Tests covered eight pages with Live sync in a paired browser, Studio Stage previews, Java update verification, and direct and TLS polling on loopback. Physical Windows and Android installs, native Stage rendering, Wi-Fi and USB handoff remain untested. The Windows installer is unsigned. The APK uses the same development signing certificate as v2.5 and v2.5.1.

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
