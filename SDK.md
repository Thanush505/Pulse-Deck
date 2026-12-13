# Pulse Deck 1.5 action pack SDK

Use Python 3.12 with the project dependencies from BUILD.txt. Run this example in the source folder.

```python
from pack_sdk import Pack

pack = Pack()
pack.shortcut("Go to line", "Ctrl+G")
pack.workflow("Navigate", Pack.decision("notepad.exe", "Go to line", "Find"))
pack.profile("notepad.exe", "Writing")
pack.export("navigate.json")
```

Run `python pack_sdk.py navigate.json` to validate a hand-edited file. Export checks the candidate against the source plugins before writing and refuses to overwrite a file. Use unique labels across all plugins and your saved dashboard. The checker cannot see your live dashboard. Review the file and copy it into the Windows installation's plugins folder while Pulse Deck is closed. Restart and assign Navigate to a tile. Remove the assignment before removing the plugin. Keep a separate copy across upgrades.

Use action names or shortcut labels, integer millisecond delays and decisions as steps. Each decision picks one action and execution resumes at the next step. A workflow accepts up to 12 steps and 2,000 ms of pauses. Nested macros are unsupported. Profiles map executable names to Work or Writing. Packs contain JSON data only. The SDK runs on the developer's computer.
