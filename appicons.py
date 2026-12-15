"""PC-only app discovery and original icon extraction."""
import os, subprocess, json
from pathlib import Path
import launcher


def discover(demo):
    apps=[dict(name=k,target=k,app=v[0]) for k,v in launcher.PROGRAMS.items()]
    if demo:
        return apps
    for key in ('ProgramData','APPDATA'):
        if key not in os.environ:
            continue
        for path in (Path(os.environ[key])/'Microsoft/Windows/Start Menu/Programs').rglob('*.lnk'):
            if len(apps)>=500:
                break
            apps.append(dict(name=path.stem,target=str(path),app=''))
    # Fixed, read-only Start catalog query. Never interpolate user data.
    try:
        data=subprocess.check_output([str(Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'),'-NoProfile','-NonInteractive','-Command',
            "[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-StartApps | Where-Object AppID -like '*!*' | ConvertTo-Json -Compress"],
            timeout=6,creationflags=subprocess.CREATE_NO_WINDOW)
        rows=json.loads(data)
        for a in (rows if isinstance(rows,list) else [rows])[:300]:
            apps.append(dict(name=a['Name'],target='store:'+a['AppID'],app=''))
    except (OSError,ValueError,subprocess.SubprocessError):
        pass
    return apps


def extract(target,demo):
    if demo or target.startswith('store:'):
        return ''
    path=launcher.location(target) if target in launcher.PROGRAMS else Path(target)
    if not path or not path.is_absolute() or path.drive.startswith('\\') or not path.is_file():
        return ''
    if path.suffix.lower()=='.lnk':
        from comtypes.client import CreateObject
        path=Path(CreateObject('WScript.Shell',dynamic=True).CreateShortcut(str(path)).TargetPath)
    if path.suffix.lower()=='.exe' and path.is_absolute() and not path.drive.startswith('\\'):
        return launcher.shell_icon(path)
    return ''


def browse():
    """Windows picker on the Studio PC, never on the controller."""
    script = """
Add-Type -AssemblyName System.Windows.Forms
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$dialog = New-Object System.Windows.Forms.OpenFileDialog
$dialog.Title = 'Choose an app for Pulse Deck'
$dialog.Filter = 'Windows applications and shortcuts (*.exe, *.lnk)|*.exe;*.lnk'
$dialog.DereferenceLinks = $false
if ($dialog.ShowDialog() -eq 'OK') { [Console]::Write($dialog.FileName) }
$dialog.Dispose()
"""
    result=subprocess.check_output([str(Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'),
        '-NoProfile','-STA','-Command',script],timeout=180,creationflags=subprocess.CREATE_NO_WINDOW)
    return result.decode('utf-8-sig').strip()
