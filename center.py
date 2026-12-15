"""Native Win32 control center. No additional runtime or web view required."""
import os
from pathlib import Path
import ctypes
import struct
import threading

_lock=threading.Lock()


def template():
    def wide(s):
        return (s+'\0').encode('utf-16le')
    # DLGTEMPLATE and DWORD-aligned DLGITEMTEMPLATE records, in dialog units.
    items=[
        (100,0x82,14,12,270,14,'PULSE DECK    /    CONTROL CENTER'),
        (101,0x82,14,30,270,30,'Reading connection status…'),
        (110,0x80,14,64,166,27,'Open Studio'),
        (111,0x80,186,64,98,27,'Pairing details'),
        (112,0x80,14,103,132,24,'Mute / unmute'),
        (113,0x80,152,103,132,24,'Play / pause'),
        (114,0x80,14,133,132,24,'Start / pause focus'),
        (115,0x80,152,133,132,24,'Stop input and sharing'),
        (116,0x82,14,173,270,16,'Closing this window keeps Pulse running in the tray.'),
        (117,0x80,14,194,104,22,'Open user guide'),
        (2,0x80,202,194,82,22,'Close')]
    out=bytearray(struct.pack('<IIHhhhhHH',0x80c808c0,0,len(items),0,0,298,229,0,0))
    out+=wide('Pulse Deck 2.6.1')+struct.pack('<H',10)+wide('Segoe UI')
    for n,kind,x,y,w,h,label in items:
        out+=bytes((-len(out))%4)
        flags=0x50000000|(0x10000 if kind==0x80 else 0)
        out+=struct.pack('<IIhhhhHHH',flags,0,x,y,w,h,n,65535,kind)+wide(label)+bytes(2)
    return bytes(out)


def show(status,editor,details,quick):
    if not _lock.acquire(False):
        return
    def worker():
        icons=[]
        try:
            from ctypes import wintypes as w
            user=ctypes.windll.user32
            proc=ctypes.WINFUNCTYPE(ctypes.c_ssize_t,w.HWND,w.UINT,w.WPARAM,w.LPARAM)
            user.LoadImageW.argtypes=[w.HANDLE,w.LPCWSTR,w.UINT,ctypes.c_int,ctypes.c_int,w.UINT]
            user.LoadImageW.restype=w.HANDLE
            user.SendMessageW.argtypes=[w.HWND,w.UINT,w.WPARAM,w.LPARAM]
            user.DestroyIcon.argtypes=[w.HANDLE]
            user.EndDialog.argtypes=[w.HWND,ctypes.c_ssize_t]
            user.SetDlgItemTextW.argtypes=[w.HWND,ctypes.c_int,w.LPCWSTR]
            user.SetTimer.argtypes=[w.HWND,ctypes.c_size_t,w.UINT,ctypes.c_void_p]
            @proc
            def handler(hwnd,msg,wp,lp):
                try:
                    if msg in (272,275):
                        if msg==272:
                            user.SetTimer(hwnd,1,2000,None)
                            for kind,metric in ((0,49),(1,11)):
                                size=user.GetSystemMetrics(metric)
                                icon=user.LoadImageW(None,str(Path(__file__).with_name("PulseDeck.ico")),1,size,size,0x10)
                                if icon:
                                    icons.append(icon)
                                    user.SendMessageW(hwnd,0x80,kind,icon)
                        user.SetDlgItemTextW(hwnd,101,status())
                        return 1
                    if msg==16 or (msg==273 and (wp&65535)==2):
                        user.EndDialog(hwnd,0)
                        return 1
                    if msg==273:
                        key=wp&65535
                        if key==110:
                            editor()
                        elif key==111:
                            details()
                        elif key==117:
                            os.startfile(str(Path(__file__).with_name("README.txt")))
                        elif 112<=key<=115:
                            command=['Mute','Play / pause','Focus toggle','Disable input'][key-112]
                            quick(command)
                            user.SetDlgItemTextW(hwnd,116,'Requested · '+command)
                        return 1
                except Exception:
                    user.SetDlgItemTextW(hwnd,116,'Unavailable. Open Studio for details.')
                return 0
            dialog=user.DialogBoxIndirectParamW
            dialog.argtypes=[w.HINSTANCE,ctypes.c_void_p,w.HWND,proc,w.LPARAM]
            dialog.restype=ctypes.c_ssize_t
            buf=ctypes.create_string_buffer(template())
            if dialog(None,buf,None,handler,0)==-1:
                editor()
        finally:
            for icon in icons:
                user.DestroyIcon(icon)
            _lock.release()
    threading.Thread(target=worker,daemon=True).start()
