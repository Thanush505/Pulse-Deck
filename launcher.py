"""Bring an existing window forward or launch a known desktop program."""
import os
from pathlib import Path
import ctypes
import subprocess
import psutil

PROGRAMS={
    'Notes':('notepad.exe','System32/notepad.exe'),
    'Calculator':('calculatorapp.exe','System32/calc.exe'),
    'Paint':('mspaint.exe','System32/mspaint.exe'),
    'Edge':('msedge.exe','Microsoft/Edge/Application/msedge.exe'),
    'Chrome':('chrome.exe','Google/Chrome/Application/chrome.exe'),
    'Firefox':('firefox.exe','Mozilla Firefox/firefox.exe'),
    'VS Code':('code.exe','Programs/Microsoft VS Code/Code.exe'),
    'Word':('winword.exe','Microsoft Office/root/Office16/WINWORD.EXE'),
    'Excel':('excel.exe','Microsoft Office/root/Office16/EXCEL.EXE'),
    'PowerPoint':('powerpnt.exe','Microsoft Office/root/Office16/POWERPNT.EXE')
}

def focus(exe):
    user=ctypes.windll.user32
    hits=[]
    @ctypes.WINFUNCTYPE(ctypes.c_bool,ctypes.c_void_p,ctypes.c_ssize_t)
    def visit(hwnd,unused):
        handle=ctypes.c_void_p(hwnd)
        if user.IsWindowVisible(handle) and user.GetWindowTextLengthW(handle):
            pid=ctypes.c_ulong()
            user.GetWindowThreadProcessId(handle,ctypes.byref(pid))
            try:
                if psutil.Process(pid.value).name().lower()==exe:
                    hits.append(handle)
                    return False
            except psutil.Error:
                pass
        return True
    user.EnumWindows(visit,0)
    if not hits:
        return False
    if user.IsIconic(hits[0]):
        user.ShowWindow(hits[0],9)
    if not user.SetForegroundWindow(hits[0]):
        raise ValueError('Windows blocked the focus change')
    return True

def open_app(name):
    exe,rel=PROGRAMS[name]
    if focus(exe):
        return
    roots=['SystemRoot'] if rel.startswith('System32') else ['ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA']
    for key in roots:
        if key in os.environ:
            path=Path(os.environ[key])/rel
            if path.is_file():
                subprocess.Popen([str(path)])
                return
    raise ValueError('Application not found in its standard location')


def location(name):
    rel=PROGRAMS[name][1]
    roots=['SystemRoot'] if rel.startswith('System32') else ['ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA']
    return next((Path(os.environ[k])/rel for k in roots if k in os.environ and (Path(os.environ[k])/rel).is_file()),None)


def shell_icon(path):
    """Render the first embedded large icon into a small PNG."""
    import base64,io
    from PIL import Image
    from ctypes import c_void_p as P,c_int as I,c_uint as U,byref
    shell,user,gdi=ctypes.windll.shell32,ctypes.windll.user32,ctypes.windll.gdi32
    icon=P()
    if shell.ExtractIconExW(str(path),0,byref(icon),None,1)!=1 or not icon.value:
        return ''
    gdi.CreateCompatibleDC.restype=gdi.CreateDIBSection.restype=gdi.SelectObject.restype=P
    dc=P(gdi.CreateCompatibleDC(None))
    pixels=P()
    header=(U*10)(40,32,-32,1|(32<<16),0,4096,0,0,0,0)
    bmp=P(gdi.CreateDIBSection(dc,byref(header),0,byref(pixels),None,0))
    previous=None
    try:
        if not dc.value or not bmp.value or not pixels.value:
            return ''
        previous=P(gdi.SelectObject(dc,bmp))
        ctypes.memset(pixels,0,4096)
        if not user.DrawIconEx(dc,0,0,icon,32,32,0,None,3):
            return ''
        gdi.GdiFlush()
        image=Image.frombytes('RGBA',(32,32),ctypes.string_at(pixels,4096),'raw','BGRA')
        if not image.getbbox():
            return ''
        data=io.BytesIO()
        image.save(data,'PNG')
        return 'data:image/png;base64,'+base64.b64encode(data.getvalue()).decode()
    finally:
        if previous:
            gdi.SelectObject(dc,previous)
        if bmp.value:
            gdi.DeleteObject(bmp)
        if dc.value:
            gdi.DeleteDC(dc)
        user.DestroyIcon(icon)


def library(demo):
    result=[]
    for name in PROGRAMS:
        path=None if demo else location(name)
        icon=''
        if path:
            try:
                icon=shell_icon(path)
            except Exception:
                pass
        result.append(dict(name=name,available=demo or bool(path),icon=icon))
    return result
