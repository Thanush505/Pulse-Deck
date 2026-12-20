"""Install signed application files using the existing per-user runtime and launcher."""
import ctypes
import hashlib
import io
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import zipfile

from desk import VERSION
from updates import number, verify


def installed():
    root = Path(os.environ['LOCALAPPDATA']) / 'Programs' / 'Pulse Deck'
    if not (root/'PulseDeck.exe').is_file() or Path(sys.executable).resolve().parent != (root/'runtime').resolve():
        raise ValueError('This update needs the installed Windows edition.')
    return root


def check(raw, digest):
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError('Update checksum mismatch.')
    files = {}
    seen = set()
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        if len(archive.filelist)>4000 or sum(x.file_size for x in archive.filelist)>100_000_000:
            raise ValueError('Oversized update.')
        for entry in archive.filelist:
            name = entry.filename
            parts = name.split('/')
            if (not re.fullmatch(r'[a-zA-Z0-9_./!+ -]+',name) or
                    any(not p or p.endswith(('.', ' ')) or PureWindowsPath(p).is_reserved() for p in parts)
                    or name.lower() in seen or name.lower().endswith(('.exe','.sqlite3'))
                    or len(parts)>1 and not name.startswith(('runtime/packages/','plugins/'))):
                raise ValueError('Unsafe update path.')
            seen.add(name.lower())
            files[name] = archive.read(entry)
            if name.endswith('.py'):
                compile(files[name],name,'exec')
    if not {'desk.py','deck.py','studio.py','studio.html','inplace.py','updates.py'} <= files.keys():
        raise ValueError('Incomplete application files.')
    return files


def apply(root, files, backup):
    """Restore all replaced files if a write fails. User data is outside root."""
    changed = []
    for name in files:
        path = root/name
        if path.resolve()!=root.resolve()/name or path.is_symlink():
            raise ValueError('Unexpected link in application folder.')
    try:
        for name, data in files.items():
            path = root/name
            old = backup/name
            if path.exists():
                if path.read_bytes()==data:
                    continue
                old.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(path,old)
            path.parent.mkdir(parents=True,exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as stream:
                tmp = Path(stream.name)
                stream.write(data)
            try:
                os.replace(tmp,path)
            finally:
                tmp.unlink(missing_ok=True)
            changed.append(name)
    except Exception:
        for name in reversed(changed):
            old = backup/name
            if old.exists():
                os.replace(old,root/name)
            else:
                (root/name).unlink()
        raise


def handoff(raw, digest, version, mode):
    root = installed()
    if number(version)<=number(VERSION) or mode not in ('wifi','usb','hybrid'):
        raise ValueError()
    check(raw,digest)
    folder = Path(tempfile.mkdtemp(prefix='PulseUpdate-',dir=root.parent))
    try:
        (folder/'update.zip').write_bytes(raw)
        subprocess.Popen([str(root/'runtime/pythonw.exe'),'-B',str(root/'inplace.py'),
                          str(folder),digest,version,mode,str(os.getpid())],cwd=root)
    except Exception:
        shutil.rmtree(folder,ignore_errors=True)
        raise


def idle():
    with socket.socket() as probe:
        probe.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        probe.bind(('127.0.0.1',8766))


def install():
    root = installed()
    repair = len(sys.argv)==1
    if repair:
        folder = Path(__file__).resolve().parent
        version = '2.6.2'
        if VERSION not in ('2.5.2','2.6','2.6.1'):
            raise ValueError('This repair supports only Pulse Deck 2.5.2, 2.6 and 2.6.1.')
        digest = verify((folder/'manifest.json').read_bytes(),version)['PulseDeck-2.6.2-Windows.zip']
        mode = 'wifi'
    else:
        location,digest,version,mode,pid = sys.argv[1:]
        folder = Path(location)
        if folder.parent!=root.parent or not folder.name.startswith('PulseUpdate-') or number(version)<=number(VERSION):
            raise ValueError('Invalid update session.')
        import psutil
        try:
            psutil.Process(int(pid)).wait(60)
        except psutil.NoSuchProcess:
            pass
    files = check((folder/'update.zip').read_bytes(),digest)
    if ("VERSION='"+version+"'").encode() not in files['desk.py']:
        raise ValueError('Unexpected update version.')
    for attempt in range(12):
        try:
            idle()
            break
        except OSError as e:
            if attempt==11:
                raise ValueError('Quit Pulse Deck from the system tray and try again. Port 8766 must be free.') from e
            time.sleep(.5)
    backup = Path(tempfile.mkdtemp(prefix='PulseBackup-',dir=root.parent))
    apply(root,files,backup)
    if not repair:
        (folder/'update.zip').unlink(missing_ok=True)
        try:
            folder.rmdir()
        except OSError:
            pass
    flags = {'usb':['--usb'],'hybrid':['--hybrid'],'wifi':[]}
    subprocess.Popen([str(root/'PulseDeck.exe'),*flags[mode]],cwd=root)


if __name__=='__main__':
    try:
        install()
    except Exception as exc:
        ctypes.windll.user32.MessageBoxW(None,str(exc)+'\nCheck the installation folder and reopen Pulse Deck.','Pulse Deck update failed',16)
        sys.exit(1)
