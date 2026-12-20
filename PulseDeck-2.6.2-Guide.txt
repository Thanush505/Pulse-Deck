PULSE DECK 2.6.2    |    WINDOWS x64 + ANDROID 9 OR NEWER

UPDATE AND RESTART

Save your dashboard. Back up %LOCALAPPDATA%\PulseDeck\pulse.sqlite3 after
quitting Pulse Deck in the Windows tray. Keep your phone's existing app data.
This preview is distributed directly. Use the repair ZIP for an in-place update.
For a standard 2.5.2, 2.6 or 2.6.1 install, extract the Repair ZIP, leave update.zip
intact and run Repair.cmd with Pulse closed. This preserves the launcher.
For a fresh install or an older version, use PulseDeck-2.6.2-Setup.exe.
Use only one Windows method. Install PulseDeck-2.6.2.apk on Android.
The Windows installer is unsigned. Android uses the original development
certificate. The signed manifest covers the installer, APK and update.zip.

Choose Add PC app on a selected tile, review the app and press Add to tile.
Use Panel designer to preview palettes, layouts and line icons. Save to PC.
Grant workspace access only to trusted phones. It allows running every saved
workspace. Android Settings includes Reduce motion. Studio follows the system
motion preference. These are optional and do not change the polling rate.

Pair on a private network or use USB tethering or Auto USB + Wi-Fi.
Request trust on Android, compare IDs and approve in Studio > Devices.
In Smart tools > Permissions allow only the controls this phone needs.
New access starts off. Direct USB lacks the required HTTPS connection.
Use the tray or Studio emergency stop to suspend remote input and automation.
Resume in Permissions. Revoke individual permissions there or remove trust
under Devices. Review classic touchpad and text grants separately.

Workspaces
Choose a template, then edit its launch targets and arguments on the PC.
Use full local paths, HTTP(S) links or an app from the list. Arguments are
a JSON array of strings for an executable. Save only trusted commands.
A permitted phone may launch any saved workspace. Set the process name for
URL or folder placement and audio, such as chrome.exe or explorer.exe.
Use -1 to leave audio unchanged. Launch together skips delays. Capture
windows saves current positions. Restore matches open windows by process
and order. Apps that create multiple windows or elevated windows may resist
placement. Cancellation stops pending steps and leaves opened apps running.
Use Assign tile then Save to PC. Workspace definitions stay on this PC.

Clipboard
Opt in under Smart tools > Clipboard. Exclude sensitive process names and
apply privacy settings. Pause by clearing Capture new copies and applying.
Filters cannot recognize every secret, browser password field or image.
Stored history uses Windows DPAPI for the current user. Pins survive expiry.
Share only the entries you intend to show all clipboard-approved phones.
Android reads the phone clipboard on request in the foreground. It can send
text or a small image and see up to ten shared entries. Images are resized
to 240 pixels on the long edge. Windows can retain HTML alongside text.
Transfers use plain text or PNG. Paste into a focused PC app uses Ctrl+V
and requires keyboard permission. Never use remote input for credentials.

Touchpad and keyboard
Open Pad or Keyboard on the Android toolbar or use Settings > Smart tools.
Tap once or twice, tap two fingers for right click or slide two fingers
to scroll. Toggle Drag and slide to move a selection, then lift to drop.
Options adjusts speed and gestures. A missed drag heartbeat releases the
button after about two seconds of PC worker time. Modifiers stay selected
on the phone until toggled or the layout is changed. Each key sends a
complete chord. For custom keys use spaces between shortcuts, e.g. Ctrl+C
Alt+Tab Win+E. Insert text uses Unicode in the focused Windows application.
Secure desktops, login prompts and elevated apps may reject input.

Proximity Lock
Grant lock permission, choose the trusted phone and set signal, grace and
countdown. Start the Android connection monitor. For BLE enable Bluetooth,
start the beacon, approve requested permissions and tap Start again.
Keep the foreground service running. BLE needs a supported advertiser
and Windows scanner. Signal strength is approximate and can be spoofed.
Network mode waits for missed contact before the grace and countdown.
A sleeping phone, radio interference or a network change can cause a lock.
Allow extra switching time. Pause before stopping the beacon or changing
networks. Cancel via the tray or Proximity Lock to pause for five minutes.
Monitoring must first observe the trusted phone. Windows handles sign-in.
Pulse never unlocks the PC. Test with a generous delay before relying on it.

Pulse Icon Studio
Select a tile and open Pulse Icon Studio. Choose a local app or category,
adjust the palette, badge and size and select a state. Apply and save.
Generated designs use initials where original artwork is unavailable.
Use an imported animated GIF for animation. Export custom collections as
JSON. Dashboard exports include assigned images and states, not clipboard
history, permissions, launch paths or unassigned collections. Use the same
PC database to retain these features. Keep backups private.

DASHBOARD SYNC IN 2.5.1

Select a page and click Save to PC to publish the dashboard and show
that page on paired controllers. Leave Auto off to follow Studio.
Live sync is optional for this Studio session. Turn it on to publish
the current draft, then send edits after a short pause. It also sends
page switches. All connected controllers can receive these changes.
Turning it off keeps subsequent edits local until you save again.
The last eight saved revisions are available in dashboard recovery.
Page requests expire after a minute. If the phone was offline, save
again once connected. Live values can differ from Studio samples.

NEW IN 2.5   |   INTERFACE REFRESH

Studio separates page navigation, editing tools and the tile inspector.
On Android, choose the Wi-Fi card for QR pairing or the USB card for
a direct cable connection. Your saved dashboard format is unchanged.

Upgrade both devices together. Export your dashboard and quit Pulse
from the Windows tray. Back up %LOCALAPPDATA%\PulseDeck\pulse.sqlite3.
Install over 2.4, 2.5, 2.5.1 or 2.5.2 on Windows and Android. If upgrading from Windows 2.3,
uninstall that version first. Keep your Android app data.

UPDATE CHECKS   |   INTRODUCED IN 2.4

Windows checks GitHub on launch and about every six hours while running.
In Studio use Check for Updates. Windows can download
both verified packages. Quit Pulse from the tray before running Setup.
On Android use Check for updates from the pairing screen or Settings.
The phone checks independently when opened and about every six hours
while in the foreground. Pick a new file in Downloads, wait for the
verification message, then open it in Files to approve installation.
After both devices are on the same version, reopen and reconnect.
A lost internet connection does not prevent local dashboard controls.

The updater contacts api.github.com and github.com for the latest stable
Thanush505/Pulse-Deck release and follows HTTPS downloads to GitHub
asset hosts. Requests identify the installed version. No pairing details
or dashboard contents are sent. Drafts and prereleases are skipped.
A signed manifest must match the release version and list both files.
Failed verification stops the update. Keep the current version and try
again later. No program is installed or launched without user action.

FEATURES FROM 2.3

SEND A FILE TO YOUR PC
Use trusted pairing over HTTPS on private Wi-Fi, USB tethering or Auto
USB + Wi-Fi. Direct USB in HTTP mode cannot accept files. In Windows
Studio open Devices and select Allow file beside the intended trusted
phone. On Android open Settings > Send file to PC. Choose a document
and confirm the destination. Studio accepts one file within five minutes.
After receipt, select Download file in Devices and check your browser's
downloads. Select Discard to release the inbox. Downloading does not
delete the pending copy. The PC clears it five minutes after receipt,
on session loss or when you stop input and sharing. A new transfer
requires fresh approval. A failed send is never replayed automatically.

Supported files are nonempty UTF-8 TXT, PDF, PNG and JPEG up to 2 MiB.
The name is simplified and prefixed with Pulse-. SHA-256 checks transfer
integrity. File type checks do not guarantee safety. Only open files
you trust. No file is opened automatically. In demo mode use sample data.

KEEP AND REUSE TEXT
On Android, open Settings > Keyboard & clipboard while paired over
trusted HTTPS. Paste or type into the field, then tap Keep. Search up
to 12 clips, star favorites, tap one to recall it or remove it with ×.
Phone copy writes the current field to the Android clipboard. The
shelf lasts until you close this panel. Clear clips empties the shelf,
leaving the current field and system clipboard unchanged. Allow text in
Studio separately for PC typing and clipboard operations. Pulse does
not monitor Android clipboard history. Avoid keeping sensitive text.

NOTIFICATIONS AND AUDIO
Open Notification center in Android settings for the five latest Studio
alerts and overdue Pulse tasks. Tap a message to toggle its read status.
Read status is local to the current connection. The center does not read
other apps' notifications. Use the Alerts widget for an unread count.
Open App mixer and choose Pin first to move an active app to the top
when you next open the mixer. Pins are per PC. Mute / restore sets the
app level to zero or recalls the last level you muted this session.
A level must be set before it can be restored.

CUSTOMIZE THE FLOATING TOOLBAR
Open Settings > Startup & connection. Select three shortcuts from left
to right and enable Show floating controls. Try Clips, File and Mix.
Tap the Pulse logo to toggle the bar. Settings are saved for each PC.
The included workspace retains Command Desk. Upgrading does not require
restoring a workspace or replacing your existing dashboard.

FEATURES FROM 2.2

Export your existing dashboard before trying Templates > Command Desk.
This six-page example groups Windows virtual desktops, window snapping,
CPU, RAM and a master dial on Work. Studio shows sample data. Select a
performance tile in Stage preview to cycle through sample current,
average and peak readings. Use Save to PC to publish the dashboard.

On Android, tap CPU, RAM, GPU or Disk, or the status line below the deck.
Choose a metric in Performance history. Drag on the chart to freeze and
inspect a sample, then resume live readings. Values cover the last 36
dashboard samples, not a fixed time interval. Missing values are excluded
from the average and peak. History resets when you return to pairing.

In Android connection settings choose Rotation & gestures. Assign two
fingers up to Performance and two fingers down to Virtual desktops.
All four directions can also open the radial menu or toggle floating
controls. Swipe with both fingers on the tile grid, away from sliders and
dials. Gesture assignments are local to this phone and shared across PCs.

Virtual desktops is also available in connection settings. Use Task view
to see desktops on the PC. Previous, Next and New send Windows shortcuts.
Close desktop asks for confirmation inside this panel. Existing tiles and
workflows bound directly to Close desktop still send immediately.

To keep a custom icon, select a tile with a symbol or uploaded image.
Use Browse icons, name it and click Save tile icon. Select Saved to search,
reuse or remove icons. The PC library allows 48 names and 3 MB of encoded
image data. Applied icons travel with exported layouts. Unused library
entries stay on the PC. The offline editor uses separate browser storage
which may be unavailable or temporary. Export a layout to keep changes.

Build a theme now includes Lagoon, row and diagonal color patterns and
optional shared corner sizes. The scope applies to tile colors and corners.
Background and accent are still global.

FEATURES FROM 2.1

Get started with the seven-page Workspace.json from release 2.1.
Export your current dashboard before using Restore. The example extends
Flow with two automatic pages, Explorer and Notepad. Review the draft,
then choose Save to PC. To add either panel to your existing dashboard,
use + Explorer or + Notepad in Studio. Each needs a free page slot.
Both packs check the foreground process. Explorer includes desktop and
taskbar windows as well as folders, so make sure a folder has focus.

To try the sample, select the last tile on Notepad, choose Build workflow,
then select Copy entire note from Saved macros. Rehearse workflow shows
what would happen without sending commands. Start with notepad.exe.
Set Switch to to chrome.exe after step 2. The focus check should stop
Copy following the 250 ms pause. Back to builder returns to your draft.
Running this workflow on a PC selects all text in the active Notepad
document and replaces the clipboard contents. Use a sample document.

For your own workflows, set a required app such as notepad.exe. Enable
Check the app before each action, apply to a tile and save to PC. If
another app is active before the workflow starts, the configured fallback
can run once. A change detected during the sequence stops later actions.
Without the checkbox, the app condition is checked at each pass as before.
The check uses process names. It cannot distinguish two documents in the
same app or stop a focus change between checking and sending a shortcut.
Earlier actions cannot be undone automatically. Review any schedules after
editing a workflow because the stored workflow signature changes.

Rehearsal illustrates branches, passes, configured pauses, the initial
fallback and installed app pack checks. It does not drive real windows,
validate every action or predict execution time. Always review before
saving. Press Ctrl+Shift+P and search for rehearse to open the builder.

On Android, choose Startup & connection and enable Follow automatic page
rules on startup for this PC. Stage mode and connection details show
why Auto selected the page. Ordered rules take priority over app mappings.
Tap a page to switch back to manual navigation.

FEATURES FROM 2.0

Try Flow in Studio > Templates. Preview its five pages with Stage preview.
The Work page groups focus, tasks and calendar above everyday shortcuts,
a radial menu and a master dial. Export your current dashboard before
saving a replacement. The 2.1 workspace extends Flow.

Press Ctrl+Shift+P or choose Commands in the Studio dashboard. Search
for a page or command, then use the arrow keys and Enter. Escape closes
the palette. Ctrl+K still finds tiles. The Windows tray control center
also opens this guide.

On Android, pair over HTTPS and approve the device in Studio > Devices.
Open connection settings and choose New page or Edit tiles. Tap a tile
to change its action or widget, label, icon, color, corners and animation.
New pages have nine tiles and there is room for eight pages in total.
Save to PC publishes the draft. Replacing a tile clears its old image,
gestures and folder or audio routing. Use Studio for advanced routing.
If the PC dashboard changed while editing, refresh and reapply your edits.

Use Startup & connection to set a first page, Stage mode and floating
controls for this PC. The floating bar stays inside Pulse Deck. Drag
its handle to move it. Find, Mute and Wheel are available from the bar.
In Auto USB + Wi-Fi, select Prefer Wi-Fi to use the network first.
The app checks for the preferred connection during safe reads. A failed
action is never replayed automatically. Check the PC before repeating it.

FEATURES FROM 1.9

QUICK START
Update both apps. Export a copy of your current dashboard first. To
keep your existing pages, use Ready-made pages > Meetings or import
PulseDeck-1.9-Meetings.json with Import page. To try the full example,
use Restore with PulseDeck-1.9-Workspace.json. It replaces the draft
and fills all eight page slots. Review it and choose Save to PC.
The separate Meetings page uses your own dashboard's radial menu.

MEETINGS AND APP PANELS
Meetings has two rows of shortcuts, one for Teams and one for Zoom.
Click inside your active meeting window on Windows before using mic,
camera or hand. The PC checks the foreground process before sending
a shortcut. The app cannot tell which meeting is active or confirm
your live mic, video or hand state. Check those indicators in the
meeting app. The bottom row offers Countdown, Radial and PC volume.
This release uses Windows desktop shortcuts. Web meetings, changed
key bindings and alternative application versions can behave differently.

App panels adds Excel, PowerPoint, Browser tabs and Code Pro. For these
new packs the active process must match, including inside a workflow.
Browser tabs accepts Edge, Chrome and Firefox. Its automatic page rule
defaults to Edge. Add other executable names under PC tools. Code Pro
uses code.exe and replaces the Coding auto rule if you approve it.
The separate Desktops page includes Task view, create, previous and
next desktop and window snapping. Save before using desktop shortcuts.

WORKFLOWS, MENUS AND PROFILES
In Routines pick a shortcut sequence for the selected tile. Review the
steps in the confirmation window. Apply the draft to publish it. Use
Build workflow to change the sequence. Save and browse sends Ctrl+S
then opens Files. It cannot confirm a save or complete a Save As dialog.
Radial shortcuts assigns six actions or macros clockwise, starting at
the top. Add a Radial tile or use the one on Meetings. Full exports
include the wheel. A single page import keeps the destination wheel.
Studio > Profiles stores up to eight named drafts locally. Load draft
replaces unsaved work. Review and Save to PC to publish a profile.
Export each profile separately when moving PCs. Profiles do not store
device trust, scheduled jobs, PC audio settings or Android preferences.

CONNECTION AND BATTERY
Studio > Control center suggests a next step based on USB bridge status,
local addresses, recent controller activity and pending requests.
Android Settings > Adaptive refresh defaults on. While unplugged at
20 percent battery or below, or during Android power saver, the main
dashboard refreshes every five seconds and reduces motion. The usual
interval is 1.8 seconds. Manual Battery saver takes precedence. Button
commands still send on demand.

FEATURES FROM 1.8

WINDOWS CONTROL CENTER
Double-click the Pulse tray icon or choose Control center from its menu.
This native window shows the service mode, open sessions and USB bridge
status. Use Open Studio for the full editor. The pairing details contain
a private code. Stop input and sharing clears the keyboard, touchpad
and preview grants. Normal paired buttons and macros remain available.
To disconnect a device, open Studio > Devices. Quit Pulse to stop service.

SETUP AND CONNECTION HEALTH
On a new installation Studio opens a three-step setup guide. Reopen it
with Control center in the Studio header. Pair, choose a layout, then
approve the phone if you want trusted access. A matching code is still
required for new devices. The status panel refreshes every four seconds.
Active means a session reported activity within 15 seconds. Studio
response time measures the local editor connection, not phone latency.
Android Settings shows controller timing. A saved PC on the discovery
list offers Reconnect when both its address and fingerprint match.
Tap the retry status to retry immediately or bring the app back into
view. If the PC certificate changes, verify and pair again.

ANDROID LAYOUT EDITOR
Open your desired page, then Settings > Arrange current page. This needs
a trusted HTTPS session over Wi-Fi, tethering or Auto USB + Wi-Fi.
Hold and drag or tap two tiles to exchange their positions and sizes.
Reset cancels draft swaps. Save to PC publishes the arrangement to every
controller. Editing does not trigger tile actions. The PC rejects a stale
draft if another controller saved first. Reopen Arrange after refresh.
If the connection drops during save, check the current page before retrying.

PRESETS, IMAGES AND MIGRATION
Templates > Everyday loads Work, Writing, Productivity, Media and Coding.
Use Save to PC after reviewing it. Appearance > Images shows the current
dashboard's wallpaper, tile images, usage and storage. Removing a file
clears all its uses in the draft. Export a copy before replacing artwork.
Backups opens your draft export and the last eight PC save points.
Export a previous revision directly, or load one as a draft. For a new
PC, restore the exported JSON in Studio, review it and save. Copy custom
plugin files separately and pair again. This transfers dashboard content
only. It excludes trust, schedules, audio profiles and Android preferences.
The offline editor can edit and transfer drafts. Local revision history
and hardware controls require the installed Windows companion.

AUDIO
Studio > Audio & startup lists active playback sessions. Move a slider
and choose Set level, or use the immediate five-point adjustment buttons.
Silence sets the app level to zero. Restore uses the previous slider
value until you refresh or close the mixer. Changes affect matching app
sessions. Save a named profile to recall your levels later.

FEATURES FROM 1.7

KEEP YOUR CURRENT DASHBOARD
Use Export in Windows Studio to save your dashboard first. Select
Import page and choose PulseDeck-1.8-Coding.json. Review the list of
actions, then Save to PC. This adds one page and leaves app rules alone.
To set up automatic switching instead, choose App panels > + Coding
and enable Auto on Android. This replaces any existing code.exe rule.
The shortcuts assume standard Windows VS Code key bindings. Focus VS
Code before use. The full Workspace JSON uses Restore and replaces the
draft with Work, Writing, Productivity, Media and Coding.

Export page shares tile labels, actions, app audio channel names and
referenced tile images. It excludes wallpaper, routing rules, timers
and connections. Review images and labels before sharing. Pages with
folder links, custom shortcuts or user macros need full Export instead.
A destination PC needs matching local plugin actions if used. Import
needs a free slot among eight pages. Only open files you trust. A
checksum detects accidental edits and cannot prove who made a file.

ANDROID PRODUCTIVITY TOOLS
Open Settings for Apps, Timer and Stats. Add them to the quick bar
through Navigation shortcuts. Apps shows ten supported Windows programs
and uses Windows icons when available. A program in a nonstandard
location may still be brought forward if it already has an open window.
Stats shows available memory and disk transfer rates along with CPU,
GPU and network readings. Wait for two samples for rates.

Enable the touchpad under PC tools, then turn on Precision in Pad for
quarter-speed movement. Screens moves the active window across displays,
snaps it to either side, maximizes or restores it. Restore on a normal
window can minimize it. These commands use standard Windows shortcuts.

In Keyboard tap 123 to compose numbers. Hold a key other than backspace
to assign up to four digits or supported symbols. Keep stores up to six
draft clips in that panel. Tap a clip to recall it, or x to remove it.
Clear empties the edit field. Closing the panel discards saved clips.
Text transfer requires trusted HTTPS pairing and Allow text on the PC.
Review your draft and active PC window before sending.

SHARED COUNTDOWN
Use Timer or add a Countdown tile in Studio. Enter 1 to 86400 seconds.
Start replaces the current PC countdown for all paired controllers.
Pause, resume or reset it independently of Pomodoro. The display follows
the dashboard refresh interval. Completion is visual only. Quitting the
PC service clears the timer.

RELEASE NOTICES
While visible, installed Studio checks %USERPROFILE%\Downloads at launch
and every five minutes for PulseDeck-*-release.json files. A valid newer
signed manifest highlights Check for Updates. Use it to verify the matching
package before installing. Online checks for signed stable GitHub releases
are configured. Android also reports mismatched PC and phone versions.

FEATURES FROM 1.6

GET STARTED
Update both apps. In Windows Studio, back up the current layout using
Export. Under Ready-made pages add Productivity or Media, choose Glass
under Appearance, then Save to PC. Each new page uses one of eight page
slots. The downloadable sample contains both plus Work and Writing.
Restoring it replaces your draft. To keep custom pages use the add
buttons instead. Format 16 supports older exports back to format 5.

STAGE AND TOUCH CONTROLS
Tap Stage on the Android dashboard. Rotate to landscape for more width.
The compact bar shows page and route. Use arrows or horizontal swipes.
Exit or Android Back restores the prior controls. Stage keeps the screen
awake. Extra-tall layouts can scroll. The glass effect uses transparent
gradients and outlines. Battery saver disables tile press animation.

In Studio choose Stage preview. Drag the dial or vertical fader to try
a simulated volume. This preview cannot trigger PC actions. On Android
Master dial and Fader adjust the same Windows output on finger release.
Start low. A tap near the top of the fader sets high volume. App audio
retains its own playback-session dial. Tap Mixer for application levels.
Media Previous and Next require Spotify for Windows. Play / pause uses
the Windows media key. Enable microphone metering in PC tools if desired.

Drag tile corners or enter grid dimensions to resize. Choose an icon
from Studio or reuse a tile image via My images in the icon picker.
The image library reflects images assigned in the current dashboard.
Keep original files if removing all references to a custom image.

Auto USB + Wi-Fi uses the existing trusted connection. Only dashboard,
image and ping reads automatically try the alternate route. The phone
backs off after connection failures. If a command is interrupted check
the PC before tapping again. Direct USB remains a separate mode.

FEATURES FROM 1.5

Select a tile in Studio and choose Build workflow. Enter a name. Use
+ If active app, choose an executable like chrome.exe and set Then and
Else to actions. Each decision samples the foreground app at that step.
Both paths continue to the following step. An unrecognized app takes
the Else path. Choose actions that are appropriate in other windows.
Drag actions, decisions and pauses to reorder. Apply to tile, then
Save to PC. Offline, export the dashboard and restore it in Studio.

The example workspace includes Smart search. In Chrome it focuses the
address bar. In other apps it sends Find. After 250 ms it sends Select
all. Focus the intended app first. Weekly schedules pause after edits
to either path or its shortcut bindings. Review and recreate the job.
The source ZIP includes SDK.md and a Python builder for JSON packs.

Add Overdue to count unfinished tasks past their PC deadline. Tap the
tile to view Tasks. Disk graphs the percentage used on the PC user's
home drive. Network shows aggregate receive and send rates in KiB/s
after two samples. These widgets target the native Android controller.
Set custom display names in Tile settings. Build a theme previews tile
colors. Choose Current page to limit tile recoloring. Background and
accent apply globally. Format 15 uses the same digest as format 14.

Android Settings now shows dashboard response count, average and peak
request time, and retry count since connecting. This includes PC work.
In Auto mode enable return to Work for unmatched apps if desired.
Explicit app mappings and active automation rules take precedence.
Tablet tile height scales with window height and text is larger.

FEATURES FROM 1.4

PRESENTER
On Android tap Present. Focus the slide show on Windows. Start uses F5,
from current uses Shift+F5, previous and next use the arrow keys, blank
uses B and end uses Esc. These shortcuts affect the foreground window.
For preview, use a trusted HTTPS connection over Wi-Fi, tethering or
Auto USB + Wi-Fi. In PC Studio > Devices select Share screen for that
phone and choose the presentation window in the browser. Keep Studio
open. Only that session receives the latest image, up to 960 x 540,
without sound. Sharing expires after five minutes. Stop sooner with the
browser sharing control or the Pulse Deck tray menu. A hidden Studio
tab may slow image updates. The Direct USB HTTP bridge lacks preview.

AUDIO AND STARTUP
In Studio > Audio & startup choose the default Windows playback output.
The communications default is left alone. Apps with a fixed output may
ignore the change. With your apps playing, save a named volume profile.
Apply it manually to restore available sessions. Up to 16 profiles are
stored locally on the PC. Choose Off, Wi-Fi or Auto USB + Wi-Fi for
launch at Windows sign-in. Turn this off before removing the app.

ANDROID PERSONALIZATION
In Settings > Rotation & gestures choose an existing page for portrait
and landscape. These per-PC choices override automatic selection when
connecting or rotating. Update them after renaming pages. Assign a
two-finger swipe left or right on the grid to a page change, a tool or
Off. Animated GIF backgrounds allow 36 frames and 12 million cumulative
pixels. Battery saver suppresses animation.

OFFLINE EDITING AND BACKUPS
Download the standalone Offline.html file and open it in desktop Chrome
or Edge. Restore an exported layout or start with the examples. Export
before closing the tab to keep changes. In connected PC Studio, export
your existing layout first, then Restore the new JSON, review and save.
Only import files you trust. Format 14 checks a SHA-256 digest of design
and layouts to detect accidental edits. It cannot verify the author.
Earlier backups lack this check. Layout exports exclude audio profiles,
device permissions, phone preferences and Windows startup settings.

INSTALLATION
The Windows installer is unsigned. The Android package is development
signed with the same key as 2.3. Keep Android app data during upgrades.
Install both builds. Test on your own PC before relying on input actions.

KEYBOARD AND CLIPBOARD
Use approved trusted pairing over HTTPS on a private network, tethering
or Auto USB + Wi-Fi. The separate Direct USB HTTP bridge does not support
text transfer. In Studio > Devices find your trusted Android session.
Choose Allow text and compare its device ID before confirming. Only one
session can have this permission. It expires in ten minutes, on session
replacement or on PC service restart. Use Stop text to end access early.

On Android choose Keyboard. Focus a normal editable field on Windows,
enter one line on the phone, then use Type in active PC window. Type
sends Unicode input without touching the PC clipboard. Windows may block
input into elevated windows. Check the active window before each send.
Copy to PC clipboard replaces the current Windows clipboard with plain
text. It accepts line breaks. For the reverse direction paste into the
Studio Devices text box and choose Send to phone. Tap Receive shared
text from Studio on Android to put it on the Android clipboard. Each
message is available once and a new message replaces a pending one.
These are explicit transfers. Pulse does not watch clipboard contents.
Use up to 900 characters and 1800 UTF-8 bytes. Avoid private information.
Clearing the permission does not clear either operating system clipboard.

ANDROID CONTROLS
Settings > Navigation shortcuts lets you choose four positions from
Search, Keyboard, Pad, Screens, Mixer, PCs and Focus. Focus toggles the
timer immediately. Search locates a tile on its page without running it.
In Studio use Find or Ctrl+K outside a text field to select a tile.
In Pad slide two fingers vertically to scroll. For a drag, position the
cursor, enable Drag on release, then swipe with one finger and lift.
The PC presses, moves and releases the left button as a single operation.
The swipe sets a relative displacement with a 500-unit limit per axis.
Disable drag mode to move normally. Touchpad permission remains separate.

APPS AND WORKSPACES
In Studio select a tile and choose Apps & workspaces. Pick a single app
for a launcher or choose two to five in order and name the workspace.
Save to PC. A workspace is an editable macro with 250 ms between apps.
It focuses existing windows or opens supported programs. It stops if an
app fails. Actual launch time and foreground behavior depend on Windows.
The catalog has ten known programs. Pulse checks standard installation
paths and uses an embedded icon if available. Missing icons use initials.
The Workspace example has a Desk setup tile for Notes and Calculator.
Review imported actions and automatic pages before publishing.

The Windows tray has quick actions for mute, play/pause, focus and
turning off text and touchpad permission. Android now reuses unchanged
layouts and action lists between updates to reduce network traffic.

CONTROLLER
Android now shows the current page above the dashboard and groups audio
controls in one panel. Master and app dials animate when levels change.
Settings > Full screen hides the system bars and keeps the display awake.
Use the gear to turn it off, or press Back. This is an immersive display
mode. It does not lock the device or prevent switching apps. Use Battery
saver for slower refresh and reduced motion. Animated images pause when
the activity leaves the foreground.

Choose Folder in Studio, choose a destination, then use Tap gestures to
assign optional double-tap and long-press actions or macros. Tap to enter
a page. A folder can lead to another folder. Back follows the last 24
visits. Selecting a page directly resets the path. A folder targeting its
own page stays put. The Aurora example links Work to Writing to VS Code.
Double-tap the Writing folder on Work for Copy. The example includes
automatic page rules and app panels. Export your current layout first.

DISPLAYS
Tap Screens in Android or add a Displays widget in Studio for either
controller. Left and Right send Windows+Shift+Arrow to move the active
window to an adjacent display. Projection opens the Windows+P menu.
Release the brightness slider to set 10 to 100 percent on compatible
active Windows WMI panels. It starts at 60 as a suggested value and does
not read current brightness. Most external monitors do not expose this
interface. Brightness is applied to supported panels together.

ICONS AND THEMES
In Custom icon select a static SVG up to 256 KB with a viewBox or size.
Studio converts supported shapes, paths and gradients to a transparent
192 px PNG. Convert text to paths and remove scripts, style attributes,
external resources, animations and embedded images first. Original SVG
source is not stored. Appearance > Build theme sets the backdrop, accent
and three repeating tile colors. Adjust individual tiles after applying
a theme. Save to PC or Export to preserve the colors in the dashboard.

WEEKLY MACROS
Create and save a workflow first. In Studio choose Schedules, review the
saved steps, select local time and days, and confirm Add schedule.
Schedules are PC-local, take effect immediately and persist across app
restarts. Refresh for the last outcome. Remove a schedule to stop it.
Up to 24 entries are allowed. Each macro can have one entry per clock
time with multiple days. Pulse checks every five seconds while running.
A job runs at most once per local date during its scheduled minute.
It can run immediately when added within that minute. Missed minutes
are skipped. Check the foreground app guard before scheduling shortcuts.
Avoid sensitive actions or tasks that need unattended guaranteed delivery.
A changed or missing workflow pauses matching jobs. Restoring the same
workflow and shortcut definitions makes them eligible again. Review
schedules before restoring a dashboard. Jobs are excluded from layout
exports and included in a full database backup. Demo jobs are simulated.

Use the Windows and Android builds together. Back up your PC database
before upgrading. Keep your Android app data to preserve trusted pairing.

STUDIO
Choose from 17 built-in widgets. Drag a widget from the library onto a
tile or select the tile and click a widget. The library is bundled offline.
Changing the widget type resets the custom display name and preserves
the tile's underlying action and gestures. Review these before saving.

App panels adds a page for Chrome, Word, Discord or VS Code. Each includes
nine actions and an automatic mapping to the app. Check that the mapping
is right for your PC. The page replaces any previous mapping for the same
executable when saved. These actions act on the foreground application.
App panels and widgets do not download code.

Automation lets you add up to 16 rules for page selection. Rules use local
PC time, the running focus or break timer, processor and memory usage,
low PC battery or AC power. The first matching rule wins. App mappings
come next, followed by Work when rules exist. Time ranges include the
start and exclude the end. Overnight ranges are supported. Choose Save
to PC and turn on Auto in the controller. A manual page change stops Auto.
These rules only select pages. They never launch programs or send keys.

MIC LEVEL
Enable the meter in PC tools to share a number from the default Windows
multimedia recording endpoint with all paired controllers until disabled
or Pulse quits. The meter is off by default. No audio is recorded or sent.
Studio checks about every 220 ms while the panel is visible. The Mic level
widget updates with dashboard refreshes. Unavailable indicates that the
meter is disabled or the device does not expose a reading. Demo readings
are simulated. Switching recording devices can take a few seconds.

ANDROID
In Settings choose Switch PC or tap connection status. Choose Pair another
PC to start a new connection. Request trusted pairing and approve the
matching device ID in each PC's Studio. Switching ends the current session
and stops its background monitor. The app remembers the last chosen PC.
Edit a saved PC to give it a name or forget it. Forgetting is local only.
Revoke unwanted devices on each PC. A single Android Keystore identity
is shared across the saved PCs. Previous trusted pairings are imported
on first use. A saved entry may still need approval on the PC.
If a trusted PC is temporarily offline the app retries initial state
reads with backoff before returning to pairing. Recheck the network
and certificate if it cannot connect. Actions are never replayed.

Open Quick Settings, edit tiles and add Pulse PCs to launch the PC picker.
In the gear menu, choose a button sound or select a short local audio file
up to 512 KB. A short WAV or MP3 under one second is recommended. Android
SoundPool format and decoded length limits apply. Audio is copied to the
app's private storage. Choose Off to silence feedback. System sound
settings may suppress it.

ORBIT AND GESTURES
The Windows installer is unsigned. The APK is development-signed.
Hardware integration still needs testing on Windows and Android.

In Studio, export your current dashboard. Open Templates and choose Orbit.
Review the example before saving. The Now playing tile shares the current
Windows media session's track, artist and available cover with every paired
controller. Remove that tile from all pages if you prefer to keep playback
private. Media is read locally about every five seconds. Available covers
must be PNG or JPEG, up to 2 MB and 8 megapixels. A tap sends the Windows
play/pause media key. Apps without Windows media support may show no track.

Orbit's Copy tile sends Copy on tap, Paste on double tap and Select all on
long press. Hold fires once. A tile with double tap enabled waits briefly
before sending a single tap. Use Tile settings > Tap gestures to change
these actions. Adjust Corner radius for one tile and All tile gaps for
the whole dashboard. Use Radial to open six common editing actions.
In Android Mixer, drag a slider or tap a per-app preset. Silent sets
the level to zero. Pick a higher level to restore audio.

Use PC tools > Send a Studio alert to share a short message with all
paired controllers. Add an Alerts tile to see the last five messages.
They stay in memory until cleared or Pulse quits. Keep private content
out of messages. Pulse does not read Windows Notification Center.

The Android first-run guide leads to the QR scanner or other connection
options. Long press the Android home screen, open Widgets and add Pulse
Deck. Work and Writing open the selected page. Pairing is still required.
The widget sends no desktop commands from the home screen.

PC TOOLS
In Studio, open PC tools beneath the dashboard. Match a Windows executable
such as code.exe to any page. Save to PC and turn on Auto on the controller.
These mappings override pack defaults. Remove a rule to use the default.
Swipe horizontally across Android action tiles to cycle pages and leave
Auto mode. Knobs keep their own drag gestures. Tile heights adapt to tablet
and landscape screens. Under the gear menu, Battery saver changes normal
foreground refresh from 1.8 to 5 seconds. Commands still send immediately.

Enable the touchpad in PC tools only if you trust all paired controllers.
This takes effect immediately until disabled or the PC service quits.
Tap Pad on Android. Slide to move, tap to click, use Left or Right for
clicks and the arrows to scroll. Elevated apps may ignore input. Use the Action picker
for Task view, Previous desktop, Next desktop, New desktop or Close desktop.
Closing a desktop moves its windows to another desktop.

To build a key sequence, open Record shortcut, capture one chord and choose
Append to workflow. Repeat, then name the workflow, drag steps to reorder
and choose Apply to tile. Save to PC. Each distinct captured chord uses
one saved shortcut slot. Example for VS Code: Ctrl+K followed by Ctrl+S.
Check the active application before sending keyboard commands.

PC tools plots up to 60 recent CPU, RAM and supported GPU readings while
the panel is open. Dashboard recovery keeps the previous eight saved
revisions locally, including images, shortcut definitions and app rules.
Load draft restores a revision into the editor. Review and Save to PC to
publish it. Recovery does not include planner entries, credentials or
external plugin files. Keep a separate backup before upgrading.

PAIRING AND CONNECTIONS
For a first install see INSTALL below. Pair on Wi-Fi first. To remember
this PC, open the Android gear menu and tap Request trusted pairing.
In Studio > Devices compare the 16-character device fingerprint with
the phone and approve within two minutes. Approve only your own devices.
Android keeps its private key in Android Keystore and remembers multiple PCs.
Reopen the app to reconnect automatically. After an address or certificate
change, forget the saved PC and pair again. Disconnect ends a session.
Revoke in Devices to remove future access. Refresh the pairing code after
disconnecting a device by opening Pair phone again.

The gear menu shows connection diagnostics and lets you change touch
feedback. Monitor in background checks connectivity every 15 seconds
with a visible notification. Allow notifications when prompted.
Stop monitoring in the notification or gear menu. Android power management
may suspend the service.

AUTO USB + WI-FI   |   Auto.cmd
Quit the regular tray app and launch Auto USB + Wi-Fi. Follow the ADB
setup under DIRECT USB, but stay in Auto mode and pair over Wi-Fi.
Use one authorized USB phone. This mode keeps the private network listener
open and uses the same pinned HTTPS certificate over the USB bridge.
The Android app checks periodically for the preferred link and can use
the other link on a failed status read. If a command fails during a switch, check
the PC before tapping again. The app does not retry actions. Without ADB,
use Wi-Fi or USB tethering. Only enable debugging on a trusted computer.

STUDIO 2.6.2
Export your current dashboard before trying one of five templates.
Review the draft and use Save to PC. Search the icon library by name
or category when editing a tile. Symbol appearance depends on device fonts.
Check for Updates accepts a signed release JSON and a downloaded installer
or APK. Keep the original filename. Verification runs locally. It checks
the signature and package hash. The local verifier does not download
or install updates. Install verified packages manually.
Restore Studio-Pro.json to try a light dashboard. Export your current
layout first. Studio accepts backups from 0.5 through 2.6.2. New backups
include shortcuts and the list of enabled packs. Review imported actions
before saving. Use Save to PC to publish edits.

Move tiles on the 12-column canvas. Drag the lower right corner to resize
or enter X, Y, width and height. Each page has nine tiles. Dropping onto
a matching rectangle swaps tiles. Other overlaps push tiles down. Use
Undo move for the last placement or Reset positions to return to 3 by 3.
The canvas supports 96 vertical units. Light and dark presets replace
colors on all pages. Remove any wallpaper to see the background color.

For an App audio tile, start playing audio on the PC. Refresh active apps
and pick an exact Windows session name. Drag around the ring to adjust.
The level is applied on release. A dash means the session is unavailable.
Studio shows illustrative percentages. Android shows phone battery and
TLS or USB status. Browser battery availability depends on the browser.
The Battery tile shows PC battery when Windows provides a reading.

In Record shortcut, give a unique name and click the capture field. Press
one combination, then Assign shortcut. The field listens only while focused.
Reserved OS/browser combinations may not reach it. Use Action packs for
the bundled, offline catalog. Unassign all references before removing an
action. There is no remote marketplace or executable plugin download.
In Workflow builder select an app guard and an optional fallback action.
The fallback runs once only if the initial app check fails. Preview the
steps and apply the workflow to a tile. Duplicate steps with +.

Discord desktop must be in front. Mute and deafen send Ctrl+Shift+M and
Ctrl+Shift+D. Quick switcher sends Ctrl+K. Check your Discord shortcuts.
App controls use local key bindings, not the Discord API.

Planner & snippets > Import from Google Calendar accepts a public calendar
ID or one exported .ics file. Do not make a private calendar public.
Use an export for private calendars. Select an individual ICS file after
extracting a Google export ZIP. Studio previews up to 64 events in the
next 60 days. Public previews request calendar.google.com. Times convert
to the PC time zone. All-day dates use midnight. Basic daily, weekly,
monthly and yearly recurrence is supported. Matching titles and start
times are skipped. An import adds local copies visible to paired devices.
It does not continuously sync, write back or remove changed events.
Calendar imports affect the planner immediately, separately from Save to PC.

WHAT TO TRY
Restore Productivity.json in Studio and choose Save to PC. This replaces
the current dashboard, so export your existing layout first. Plan and
Clipboard are new pages. Planner & snippets opens PC settings.
The optional installer checkbox starts Pulse in the tray at Windows sign-in
for the current user. Default is off. Quit via the tray to stop listening.

PAIRING
Android searches for Pulse for 12 seconds over mDNS. Select the PC only
if the displayed 16-character fingerprint matches Pair phone in Studio.
Enter the eight-character code. If discovery is blocked use QR pairing.
The Android app retries status reads after a temporary connection loss.
For temporary sessions, pair again after expiry or a PC restart. USB debugging mode requires
the same active bridge. Network discovery is off for direct USB.

PRODUCTIVITY
Tasks and calendar events are local. They do not sync to online accounts.
Add or remove up to 64 entries in Studio. Events require a date and time.
All paired devices can view entries and mark tasks done. Times use PC time.
The Pomodoro tile toggles the shared session. Each focus interval is 25 min,
followed by a 5 min break or a 15 min break after four rounds. At each
boundary press Start for the next phase. Long press on Android for options.
The browser dial can set the current paused interval from 1 to 60 minutes.
The clock resets when the Windows service exits.

Use Clipboard history to open the Windows Win+V picker. Enable clipboard
history in Windows first. History arrows, select and close send standard
keys to the foreground window. Use them only while the picker is visible.
Pulse does not read the clipboard. Save up to eight snippets in Studio,
using {date}, {time} and {weekday}. A snippet action overwrites the PC
clipboard. Use Paste separately. Snippets are plaintext in the PC database.
Keep sensitive data out of them. The JSON layout excludes snippets and
planner data. Shut down Pulse and copy pulse.sqlite3 for a full backup.

App tiles focus an existing visible window or launch from a supported
standard installation path. Windows can refuse a focus change. Browser
and Office app actions require those apps installed. Macro rules optionally
check an executable name before each iteration. Up to five iterations,
24 expanded steps and two seconds total delay. Repeated media actions
are disabled. The included Two new tabs macro runs only in chrome.exe.

INSTALL
Quit any earlier Pulse tray process. Run the Windows installer as a normal
user. Python and dependencies are included. The installer is unsigned.
It adds Pulse Deck to the Start menu, starts the tray service, and opens
Studio in an Edge app window (or your default browser). To remove the app,
quit Pulse first and use Windows Installed apps. Your data is retained in
%LOCALAPPDATA%\PulseDeck. Existing 0.3 to 2.4 layouts are reused.

Install the development-signed APK on Android. Only install packages from
a source you trust. Wi-Fi and USB tethering use the regular Pulse shortcut.
Connect to the same private network and allow private firewall access.
In Studio click Pair phone and choose the correct PC adapter. In the
Android app tap Scan QR code, grant camera access and scan the private QR
on your own PC. It includes the address, code and TLS certificate hash.
For temporary sessions scan again after restarting Pulse or the app. Never share the QR.

For direct USB, use the Direct USB shortcut instead of Pulse Deck. See
ADB requirements below. Enter the pairing code in the Android app or
scan the QR. USB mode uses HTTP only on the loopback bridge.
Close Studio without stopping the tray service. Reopen via the tray menu.
The editor is a local web application. Do not share its launch link.

DASHBOARD DESIGN
Work and Writing remain the default profiles. Add up to six more pages.
New pages duplicate Work. Select Folder as a widget and choose a page to
link it. A manual page change turns off Auto. Custom pages can be renamed
or removed. Each page has nine slots on a 12-column canvas.
Set widgets to Clock, Volume (opens mixer), CPU, RAM or GPU. Live graphs
show up to 36 local samples. GPU needs NVIDIA NVML. Studio plots are samples.
Motion options are Glow and Float. Icons on actions and folders accept PNG
or GIF up to 384 px per side, 256 KB, 60 frames and 4.5 million cumulative
frame pixels. Backgrounds accept PNG/JPEG or animated GIF up to 2048 px per side
and 1.2 MB. Total JSON must stay under 4.9 MB including encoded images.
Appearance presets replace colors across all pages. Remove a wallpaper
to see the solid background.

BACKUPS
Use Export to download the current draft as JSON. It includes dashboard
pages, the visual macros, theme and images. It excludes pairing information,
OBS credentials, plugin files and app-specific preferences. Copy your
plugins separately. Restore validates before importing. Review the draft
and choose Save to PC to replace the active dashboard. Use trusted backups
only. The included example replaces the draft, so export your own first.

MEDIA
Spotify actions target the Spotify desktop app via Windows media sessions.
Start playing a track there first. Browser Spotify and remote Spotify Connect
devices are not directly supported. No account credentials are needed.
For OBS Studio 28+, enable WebSocket server v5 locally on port 4455.
Under Appearance > Spotify & OBS, enter the server password and select
Enable OBS. Pulse stores it in memory until disabled or quit. The connection
is checked on the first action. Only pair devices you trust. OBS actions
include start, pause, resume and stop recording, Studio Mode transition
and saving an active replay buffer. Recording actions take effect immediately.
Demo mode simulates these commands.

STUDIO
Choose Work or Writing. Drag tiles to swap. Select a tile to change its
action, icon (short text or emoji), color and width from 1 to 3 columns.
Appearance sets shared background and accent colors. In Macro builder
enter a name, add or reorder actions and pauses, then Apply to tile.
Use Save to PC to publish. Only saved layouts sync. 32 custom macros max.
Native Android refreshes about every 1.8 seconds while open. Drag the
volume dial or slider, then release. Tap Mixer to control individual apps.
The browser controller remains available and includes a focus timer.
Monitor and mixer limitations are below. The Android app uses ZXing Core
3.5.3 (Apache License 2.0, https://github.com/zxing/zxing).

SOURCE AND BROWSER INSTRUCTIONS
For installed builds, use Pulse Deck wherever Start.cmd appears below
and Direct USB wherever USB.cmd appears. Source builds require Python.


QUICK START
1. Install 64-bit Python 3.12 from python.org with the Windows py launcher.
   Extract this folder. Stop any earlier Pulse process. Use a normal Windows
   user account. The first launch downloads packages into a local env folder.
2. Choose ONE of the connection modes below. Leave Pulse running. Windows
   tray menu > Connection details shows the code and addresses. Choose Quit
   Pulse when done. Disconnect on the phone ends just that session.
3. Enter the PC's eight-character code. Try Files to open Explorer, or
   Notes to open Notepad. Keyboard shortcuts act on the foreground window.
   Elevated windows may ignore them. A macro can change the foreground app.
   Commands run serially. Wait for completion before tapping again.

WI-FI OR USB TETHERING   |   Start.cmd
Connect to the same trusted private network. For tethering use a USB data
cable and enable USB tethering on Android before starting. Tethering may
use mobile data. Only allow private-network firewall access. The server
listens on all IPv4 interfaces, port 8766. Do not forward the port.
On the phone, use the printed https:// address matching the Windows Wi-Fi
or tethering adapter (ipconfig). Do not use 127.0.0.1 for these modes.
Restart after changing adapters. Guest networks may isolate devices.

Pulse creates a local self-signed TLS certificate. Expect a browser trust
warning. Verify the certificate SHA-256 fingerprint against the Windows
console before pairing. If your browser cannot verify it, use direct USB
instead. Never ignore an unexplained fingerprint change. A new certificate
is generated when the IP set changes or after 180 days. Keep pulse.key
private. HTTPS protects traffic but cannot authenticate an unchecked
certificate. Some browsers block WSS with a locally generated certificate.
The dashboard falls back to HTTPS polling every three seconds.

DIRECT USB   |   USB.cmd
Optional developer mode for one personally trusted Windows PC and phone.
Install Google's Android SDK Platform Tools and put adb on PATH. Use a
data cable, enable Developer options and USB debugging, authorize only
your own computer and run USB.cmd. This uses adb reverse for port 8766.
Open http://127.0.0.1:8766 on Android. This mode binds to loopback only,
uses HTTP over the USB bridge and does not need tethering or Wi-Fi.
USB debugging grants the PC broad device access. Avoid shared computers.
Quit via the tray before unplugging, then disable debugging and revoke
debugging authorizations when no longer needed. If the cable disconnects,
exit and restart USB.cmd. An existing reverse mapping is not overwritten.
Use tethering if you prefer to leave debugging disabled.

PERSONALIZE
Edit layout > tap a tile > choose an action and/or swap position > Save.
Work and Writing sync to all clients via %LOCALAPPDATA%\PulseDeck\pulse.sqlite3.
The PC database is reused. Timers sync between controllers. Auto profile follows the
foreground app when mapped. Tapping Work or Writing returns to manual mode.
The mixer groups active Windows audio sessions by executable name. If
several sessions share a name, one value is shown and changing it sets all.
Start audio playback if no session appears. CPU and RAM show utilization.
GPU requires an NVIDIA driver with NVML support, first GPU only.

ACTION PACKS
Edit plugins/productivity.json on the PC or add another UTF-8 JSON file
in plugins, then restart. Use unique labels of 1 to 24 characters. Keep
the names of actions currently assigned to tiles. Reassign those tiles
before removing an action. Inspect packs before using them.
* shortcuts map names to combinations of Ctrl, Alt, Shift or Win plus
  one A-Z, 0-9, F1-F12, Tab, Space or arrow (Left, Right, Up, Down).
* macros contain built-in action names or shortcut names and optional
  integer delays in milliseconds. Up to 12 steps and 2000 ms total delay.
  Nested macros and executable code are not supported.
* profiles map Windows executable names to Work or Writing.
Example: Copy all runs Select all, waits 100 ms, then runs Copy.
The code changes on exit or device removal. Up to 16 sessions last 12 hours each.
Restart ends sessions. Trusted controllers can reconnect. Paired clients see audio app names
and system load and can run the listed actions and change shared layouts.

DEVELOPMENT
Python 3.12: python -m pip install -r requirements.txt
python -m unittest -v
python deck.py --demo           loopback, in-memory database
python deck.py --demo --tls     loopback with a test certificate
Demo simulates foreground Notepad, audio and key dispatch. CPU and RAM
are real. Hardware and tray integration require Windows.

API
Use the numeric URL. POST with matching Origin and X-Deck: 1. Bodies
up to 4096 bytes. Responses are JSON. POST /pair with raw code for a
token. Send the raw token in Authorization for other POSTs.
/run       text state, a listed action name, or volume=0 through volume=100
/layouts   JSON {revision, layouts} with two to eight rows of nine action names.
           HTTP 409 returns the newer snapshot. Reapply edits explicitly.
/mixer     JSON {"name":"Music","value":45} using a current mixer name
/assets    paired image data by revision
/logout    text logout to revoke this token
/live      WebSocket with matching Origin. Send token as first text frame
           within five seconds. State pushes follow changes and refresh
           every 1.5 seconds. Commands use POST. Never retry actions blindly.
