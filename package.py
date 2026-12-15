"""Run from the build folder containing the Python 3.12 embeddable zip and wheels/."""
from pathlib import Path
from zipfile import ZipFile
from shutil import copy2, copytree
import subprocess

src = Path(__file__).resolve().parent
bundle = Path('bundle')
runtime = bundle / 'runtime'
runtime.mkdir(parents=True, exist_ok=True)
with ZipFile(next(Path('.').glob('python-3.12.*-embed-amd64.zip'))) as archive:
    archive.extractall(runtime)
for wheel in sorted(Path('wheels').glob('*.whl')):
    if not wheel.name.startswith('python_xlib'):
        with ZipFile(wheel) as archive:
            archive.extractall(runtime / 'packages')
(runtime/'python312._pth').write_text('python312.zip\n.\npackages\n..\nimport site\n')
for path in src.iterdir():
    if (path.name=='UPDATES.md' or path.suffix in ('.html','.py','.txt','.json')) and path.name not in ('test_smart.py','test_backend.py','test_updates.py','package.py','make_offline.py','pack_sdk.py'):
        copy2(path, bundle)
copytree(src / 'plugins', bundle / 'plugins', dirs_exist_ok=True)
copy2(src/'PulseDeck.ico',bundle)
subprocess.run(['makensis','-V2','-NOCD',str(src / 'launcher.nsi')], check=True)
with open('remove.nsh', 'w') as script:
    for path in sorted(bundle.rglob('*'),reverse=True):
        target = str(path.relative_to(bundle)).replace('/', chr(92)).replace('$','$$')
        op = 'Delete' if path.is_file() else 'RMDir'
        print(f'{op} "$INSTDIR\\{target}"',file=script)
subprocess.run(['makensis','-V2','-NOCD',str(src / 'windows.nsi')], check=True)
