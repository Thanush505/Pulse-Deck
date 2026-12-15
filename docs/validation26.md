# Pulse Deck 2.6 validation

## Automated checks on Linux

- 128 Python tests passed with `python -m unittest`. Coverage includes HTTPS enforcement, command replay rejection, permission revocation, rate limits, drag cleanup, key combinations, clipboard privacy, workspace cancellation, simulated monitor geometry, lock grace and BLE smoothing, and malformed icon packs.
- A v2.5.2 test database with Command Desk and a trusted device opened with identical snapshot fields and no new control grants. A local smoke test completed 500 demo ticks and state reads in 0.13 seconds. This excludes network and hardware latency.
- Chromium exercised the Studio editor, workspace save/run/cancel/capture/restore, icon variants and states, clipboard pin/share, emergency stop, dashboard backup, offline import and pairing. Live Sync and Stage previews covered all eight pages, including the fourth media page. PC actions and readings were simulated.
- Java assertions covered gesture arithmetic, sliders, dials, retry rules and release checks. The Android Link client polled eight-page demo data over direct and pinned TLS loopback using a JVM clock stub. Simulated GitHub responses tested attached and branch packages with a signed manifest and altered APK rejection.
- The NSIS package passed 7-Zip integrity testing. Android apksigner verified the APK and its signing certificate matched 2.5.2. Version code increased from 27 to 28. Studio verified the new installer and APK and rejected the older APK against the 2.6 manifest.

## Hardware checks still needed

1. Back up a real 2.5.2 installation, upgrade both apps in place and check encrypted history, paired devices, settings, dashboards and custom macros.
2. Exercise all pages on phones and tablets in both orientations, including animated state icons. Interrupt Wi-Fi and Auto USB during a drag, then reconnect. Confirm no held inputs or replayed actions.
3. Verify real window positioning and volume across multiple monitors, Store apps and alternate DPI settings. Check native touch latency and resource use over time.
4. Verify Windows DPAPI and clipboard formats, Android URI sharing, excluded apps and sensitive-content filters with synthetic data.
5. Check Bluetooth permissions, foreground notifications, radio loss and recovery, grace periods, cancellation and Windows locking on supported devices. Keep a normal sign-in method available.

No physical Windows or Android testing was performed. Automatic locking is a convenience feature. Use Windows' own lock and sign-in protections.
