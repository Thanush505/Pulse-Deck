# Pulse Deck changelog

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
