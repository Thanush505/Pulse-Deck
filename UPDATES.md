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
