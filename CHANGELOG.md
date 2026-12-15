# Pulse Deck changelog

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

## v2.6 · Smart Productivity & Remote Control

- Launch a saved workspace from a dashboard tile. Combine local apps, URLs and files, arrange windows across monitors, set audio levels and switch pages.
- Enable encrypted clipboard history on Windows. Pin, categorize, edit and explicitly share entries with approved phones.
- Use the Android touchpad for dragging, scrolling and configurable gestures. Combine it with the virtual keyboard for Windows shortcuts, function keys or Unicode text.
- Configure optional Proximity Lock using Bluetooth LE or a network monitor. Adjust the grace period and countdown, or pause from the tray.
- Customize icons in Pulse Icon Studio with locally extracted artwork, generated styles, imported images, animated GIFs and button states.
- Grant each new remote capability separately. The Windows tray and Studio have an emergency stop for input and automation.

Upgrade both apps together. From v2.5.2 use **Check for Updates**. Back up drafts and the PC database first. The signed release manifest covers the installer and APK. The Windows installer has no Authenticode signature. Android uses the existing development signing certificate.

Automated tests cover the backend, browser dashboards, Java transport and release checks. Windows input, Bluetooth, native Android rendering and physical network switching still need hardware validation.

## v2.5.2

- **Windows and Android updates** — Check for Updates displays installed and latest versions, release notes, progress and retry options. Both clients prefer attached packages and use the matching downloads branch if attachments are incomplete. The signed manifest and SHA-256 checks are required for either source.
- **Media page** — Now Playing caches artwork with an application-owned Android view tag. A failed widget can no longer send the whole dashboard back to pairing. Temporary connection retries keep the current page. Revoked or expired untrusted sessions still require pairing.
- **Windows icon** — The launcher, shortcuts, installer, uninstaller, native control center, tray and Studio favicon use the same waveform as Android.

**Upgrading from v2.5 or v2.5.1? Install this release manually once.** Export your Studio draft and quit Pulse Deck from the Windows tray. Run the installer over your existing installation. Open the APK on Android and choose Update. Keep your app data. Earlier versions only detect attached release files, and this release uses the GitHub downloads branch.

## v2.5.1

Studio sends the selected page on save and offers optional Live sync.

## v2.5

Refreshed Studio, Windows control center and Android pairing.
