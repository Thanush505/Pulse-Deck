"""Windows work areas and visible top-level window placement, in desktop coordinates."""
import ctypes as c
from ctypes import wintypes as w
import psutil


def inventory(demo=False):
    if demo:
        return [[0,0,1920,1040],[1920,0,1600,900]], [dict(app='notepad.exe',rect=[0,0,900,700],mode='normal',index=0)]
    u=c.windll.user32
    screens,windows=[],[]
    @c.WINFUNCTYPE(w.BOOL,w.HANDLE,w.HDC,c.POINTER(w.RECT),w.LPARAM)
    def screen(handle,dc,rect,unused):
        class Info(c.Structure):
            _fields_=[('size',w.DWORD),('bounds',w.RECT),('work',w.RECT),('flags',w.DWORD)]
        info=Info()
        info.size=c.sizeof(info)
        if u.GetMonitorInfoW(w.HANDLE(handle),c.byref(info)):
            r=info.work
            screens.append([r.left,r.top,r.right-r.left,r.bottom-r.top])
        return True
    u.EnumDisplayMonitors(None,None,screen,0)
    @c.WINFUNCTYPE(w.BOOL,w.HWND,w.LPARAM)
    def visit(hwnd,unused):
        h=w.HWND(hwnd)
        if u.IsWindowVisible(h) and u.GetWindowTextLengthW(h):
            pid=w.DWORD()
            u.GetWindowThreadProcessId(h,c.byref(pid))
            try:
                name=psutil.Process(pid.value).name().lower()
            except psutil.Error:
                return True
            r=w.RECT()
            if u.GetWindowRect(h,c.byref(r)) and name not in ('shellexperiencehost.exe','dwm.exe','startmenuexperiencehost.exe'):
                windows.append(dict(app=name,handle=hwnd,index=sum(x['app']==name for x in windows),
                    rect=[r.left,r.top,r.right-r.left,r.bottom-r.top],
                    mode='min' if u.IsIconic(h) else 'max' if u.IsZoomed(h) else 'normal'))
        return True
    u.EnumWindows(visit,0)
    return sorted(screens,key=lambda a:(a[:2]!=[0,0],a[0],a[1])),windows


def place(window,rect,mode,demo):
    if demo:
        return
    u=c.windll.user32
    h=w.HWND(window['handle'])
    u.ShowWindowAsync(h,9)
    if mode!='min' and not u.SetWindowPos(h,None,*rect,0x4014):
        raise ValueError('Window unavailable')
    if mode in ('min','max'):
        u.ShowWindowAsync(h,6 if mode=='min' else 3)


def position(screen,mode,rect):
    x,y,w,h=screen
    if mode=='custom':
        return [x+rect[0],y+rect[1],rect[2],rect[3]]
    if mode in ('left','right'):
        return [x+(w//2 if mode=='right' else 0),y,w//2,h]
    return screen


def restore(saved,demo):
    screens,current=inventory(demo)
    count=0
    for item in saved:
        win=next((v for v in current if (v['app'],v['index'])==(item['app'],item['index'])),None)
        if not win:
            continue
        rect=item['rect']
        if item['mode']!='min' and not any(x<=rect[0]<x+w and y<=rect[1]<y+h for x,y,w,h in screens):
            rect=screens[0]
        place(win,rect,item['mode'],demo)
        count+=1
    return count
