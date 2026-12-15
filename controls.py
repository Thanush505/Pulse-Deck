"""Windows controls. Calls are serialized on a single worker thread."""
import ctypes
import integrations
import os
import re
import time
import launcher
from productivity import SLOTS, TIMER, CLIPS, Focus

keys = {
 'Copy':[17,67], 'Paste':[17,86], 'Undo':[17,90], 'Redo':[17,89],
 'Save':[17,83], 'Find':[17,70], 'Select all':[17,65], 'New tab':[17,84],
 'Reopen tab':[17,16,84], 'Switch app':[18,9], 'Desktop':[91,68],
 'Files':[91,69], 'Screenshot':[91,16,83], 'Snap left':[91,37],
 'Snap right':[91,39], 'Play / pause':[179], 'Clipboard':[91,86]
}
keys.update({'Task view':[91,9], 'New desktop':[91,17,68],
             'Previous desktop':[91,17,37], 'Next desktop':[91,17,39],
             'Close desktop':[91,17,115]})
apps=launcher.PROGRAMS
history=dict(zip(CLIPS,[[91,86],[38],[40],[13],[27]]))
discord={'Discord mute':[17,16,77],'Discord deafen':[17,16,68],'Discord search':[17,75]}
actions=list(keys)+list(apps)+['Mute']+list(integrations.SPOTIFY)+list(integrations.OBS)+SLOTS+TIMER+CLIPS+list(discord)


class Controls:
    def __init__(self, demo):
        self.demo = demo
        self.focus = Focus()
        self.obs_password = None
        self.volume = 45
        self.muted = False

    def pointer(self, event):
        if not isinstance(event,list) or len(event)!=3:
            raise ValueError()
        mode,x,y=event
        if any(type(n)!=int or abs(n)>500 for n in (x,y)):
            raise ValueError()
        if mode not in ('move','wheel','left','right','drag') or (mode=='wheel' and (x or abs(y)>5)) or (mode in ('left','right') and (x or y)):
            raise ValueError()
        if self.demo:
            return
        send=ctypes.windll.user32.mouse_event
        if mode=='move':
            send(1,x,y,0,0)
        elif mode=='drag':
            send(2,0,0,0,0)
            try:
                for i in range(1,13):
                    send(1,x*i//12-x*(i-1)//12,y*i//12-y*(i-1)//12,0,0)
                    time.sleep(.009)
            finally:
                send(4,0,0,0,0)
        elif mode=='wheel':
            send(2048,0,0,120*y,0)
        else:
            down=2 if mode=='left' else 8
            send(down,0,0,0,0)
            send(down*2,0,0,0)

    def speaker(self):
        from pycaw.pycaw import AudioUtilities
        return AudioUtilities.GetSpeakers().EndpointVolume

    def shortcut(self, sequence):
        event = ctypes.windll.user32.keybd_event
        pressed = []
        try:
            for key in sequence:
                flags = int(key in (33,34,35,36,37,38,39,40,45,46,91,111,173,174,175,176,177,178,179))
                event(key, 0, flags, 0)
                pressed.append((key, flags))
        finally:
            for key, flags in reversed(pressed):
                event(key, 0, flags | 2, 0)

    def dispatch_shortcut(self,packs,name):
        allowed=packs.guards.get(name)
        if allowed and self.foreground() not in allowed:
            raise ValueError('Focus '+allowed[0]+' first')
        if not self.demo:
            self.shortcut(packs.shortcuts[name])

    def run(self, action, packs):
        if re.fullmatch(r'focus=([1-9]|[1-5][0-9]|60)',action):
            if self.focus.end is None:
                self.focus.left=int(action[6:])*60
        elif action != 'state':
            if action not in packs.names and not action.startswith('volume='):
                raise ValueError()
            rule = packs.rules.get(action, {})
            exe = rule.get('app','')
            for _ in range(rule.get('repeat',1)):
                if exe and self.foreground()!=exe:
                    fallback=rule.get('otherwise')
                    if fallback and not _:
                        if fallback in packs.shortcuts:
                            self.dispatch_shortcut(packs,fallback)
                        else:
                            self.execute(fallback)
                        break
                    raise ValueError('Switch to '+exe+' first')
                for step in packs.macros.get(action, [action]):
                    check=rule.get('guard') and type(step) is not int
                    current=self.foreground() if check or isinstance(step,dict) else None
                    if check and current!=exe:
                        raise ValueError('Workflow stopped · focus left '+exe)
                    if isinstance(step,dict):
                        step=step['yes' if current==step['app'] else 'no']
                    if type(step) is int:
                        time.sleep(step / 1000)
                    elif step in packs.shortcuts:
                        self.dispatch_shortcut(packs,step)
                    else:
                        self.execute(step)
        return self.state(packs)

    def execute(self, action):
        if action in discord:
            if not self.demo:
                if self.foreground() not in ('discord.exe','discordcanary.exe','discordptb.exe'):
                    raise ValueError('Focus Discord first')
                self.shortcut(discord[action])
        elif action in integrations.SPOTIFY or action in integrations.OBS:
            if not self.demo:
                integrations.dispatch(action, self.obs_password)
        elif action in apps:
            if not self.demo:
                launcher.open_app(action)
        elif action in TIMER:
            self.focus.status(action)
        elif action in SLOTS:
            text=self.planner.snippet(action)
            if not self.demo:
                import pyperclip
                try:
                    pyperclip.copy(text)
                except Exception as exc:
                    raise ValueError('Clipboard unavailable') from exc
        elif action in history:
            if not self.demo:
                self.shortcut(history[action])
        elif action in keys:
            if not self.demo:
                self.shortcut(keys[action])
        elif action == 'Mute':
            if self.demo:
                self.muted = not self.muted
            else:
                device = self.speaker()
                device.SetMute(int(not device.GetMute()), None)
        elif re.fullmatch(r'volume=(100|[1-9]?[0-9])', action):
            value = int(action.split('=')[1])
            if not self.demo:
                self.speaker().SetMasterVolumeLevelScalar(value / 100, None)
            self.volume = value
        else:
            raise ValueError('Unknown action')


    def state(self, packs):
        if not self.demo:
            try:
                device = self.speaker()
                self.volume = round(device.GetMasterVolumeLevelScalar() * 100)
                self.muted = bool(device.GetMute())
            except Exception:
                # A disconnected audio device should not disable the shortcut grid.
                self.volume = self.muted = None
        return dict(focus=self.focus.status(), volume=self.volume, muted=self.muted, actions=packs.names, demo=self.demo)
