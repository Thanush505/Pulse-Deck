# Publishing updates for Pulse Deck

Windows Studio and Android 2.4+ check the [latest stable GitHub release](https://github.com/Thanush505/Pulse-Deck/releases/latest). A push to main, a tag alone, a draft or a prerelease does not trigger an update. Both apps work offline between checks.

## Preparing a release

1. Choose a numeric version such as `2.5` or `2.5.1`. Update the version strings in desk.py, backend.py, studio.py, studio.html, make_offline.py, deck.py, center.py, windows.nsi and the Android manifest, Main.java, Settings.java and ReleaseCheck.java. Increase the integer Android versionCode.
2. Run the tests. Build both packages as described in [BUILD.txt](BUILD.txt). Use the original Android signing certificate and package ID to preserve the installed app and pairing. Keep the Windows install directory and uninstall registry key stable.
3. Name the packages exactly `PulseDeck-2.5-Setup.exe` and `PulseDeck-2.5.apk`, replacing 2.5 throughout with your release number. Finish all package signing before hashing. Keep the installer under 200 MB and APK under 32 MB.
4. From the source root, run the following with your original P-256 release key outside the repository and an output folder containing both files.

```sh
python tools/sign_release.py --key /private/release.pem --folder /path/to/release
```

5. Check both files against the generated manifest in Studio. Create a draft in Thanush505/Pulse-Deck, tag it `v2.5` and attach both packages and `PulseDeck-2.5-release.json`. Publish as the latest stable release only after testing. Do not replace published assets in place. Use a higher version for corrections.
   Starting with 2.5.2, if any attachment is missing, publish the entire signed trio at the root of the same repository's `downloads/v2.5.2` branch (replace the version for each release). Publish that branch before marking the GitHub release latest. A bad signature or hash always stops verification. Versions through 2.5.1 require a manual upgrade when attachments are missing.
6. On a previous updater-enabled build, choose **Check for Updates** in Studio and **Check for updates** on Android. Confirm the new version, download both packages, and verify pairing and dashboard persistence after user-approved installation.

## Trust and recovery

The manifest signature is ECDSA P-256 with SHA-256 in raw 64-byte format. It authenticates the version and SHA-256 digests of both packages. The Windows installer still needs a separate Authenticode certificate for Windows publisher identity. The APK needs its normal Android signature.

Keep secure backups of the original APK keystore, its password, and the independent manifest signing key. They are excluded from the source and release files. Changing the release key requires a manual trust migration. For a fork, configure your repository and replace the public key in desk.py, studio.html and android/ReleaseCheck.java before distributing the first build.

Automatic checks run on launch and roughly every six hours while Windows is running or Android is in the foreground. A network or verification failure does not stop local controls. If a check fails, retry from the update screen. No background service or unrestricted Android installation permission is required.

## Windows in-place updates

The repaired Windows Studio uses a signed application archive. Build the Windows
bundle first. Add `--bundle /path/to/bundle` to the sign_release.py command
and publish the generated `PulseDeck-<version>-Windows.zip` alongside the signed
manifest, installer and APK at the same location. If attaching GitHub release
assets, attach all four. A missing in-place package disables the Windows button.
The Windows app never falls back to downloading a setup program in the browser.

This package updates the app files behind the existing PulseDeck.exe launcher.
It requires the existing compatible embedded Python 3.12 runtime. Test changes
to dependencies, native libraries and the launcher separately. The archive
includes the Bluetooth bindings added in 2.6. Review the packaging list when
adding dependencies. Use the full installer if changing the runtime or launcher.

Save all drafts and close other editors before installing. The PC verifies the
manifest and ZIP, then the helper waits for Pulse Deck to exit. It backs up
replaced files in a PulseBackup- folder beside the installation, restores them
on write failure and reopens Pulse Deck in the same connection mode. Dashboard
and pairing data live separately. Backups can be removed after checking the app.
A failed restart can be recovered by reopening Pulse Deck from the Start menu.
