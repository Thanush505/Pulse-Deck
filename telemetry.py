import ctypes
import time
from pathlib import Path
import psutil


class Monitor:
    def __init__(self, demo):
        self.demo = demo
        self.last = float('-inf')
        self.gpu = None
        self.net = None
        if not demo:
            try:
                import pynvml
                pynvml.nvmlInit()
                self.gpu = pynvml.nvmlDeviceGetHandleByIndex(0)
            except Exception:
                pass

    def sample(self):
        now = time.monotonic()
        if now - self.last < 1:
            return self.cached
        self.last = now
        gpu = None
        if self.gpu is not None:
            try:
                import pynvml
                gpu = pynvml.nvmlDeviceGetUtilizationRates(self.gpu).gpu
            except Exception:
                pass
        try:
            battery=psutil.sensors_battery()
        except Exception:
            battery=None
        self.cached = dict(battery=round(battery.percent) if battery else None, charging=bool(battery and battery.power_plugged),cpu=round(psutil.cpu_percent()), ram=round(psutil.virtual_memory().percent), gpu=gpu)
        self.cached.update(disk=None,download=None,upload=None,readRate=None,writeRate=None,
                           availableMiB=psutil.virtual_memory().available//1048576)
        try:
            disk=psutil.disk_io_counters()
            if disk and getattr(self,'io',None):
                start,prev=self.io
                for key,attr in [('readRate','read_bytes'),('writeRate','write_bytes')]:
                    delta=max(0,getattr(disk,attr)-getattr(prev,attr))
                    self.cached[key]=round(delta/(now-start)/1024)
            self.io=(now,disk) if disk else None
        except (OSError,psutil.Error,AttributeError):
            self.io=None
        try:
            self.cached['disk']=round(psutil.disk_usage(Path.home().anchor).percent)
        except (OSError,psutil.Error):
            pass
        try:
            counters=psutil.net_io_counters()
            if self.net:
                start,old=self.net
                for key,attr in [('download','bytes_recv'),('upload','bytes_sent')]:
                    delta=getattr(counters,attr)-getattr(old,attr)
                    self.cached[key]=round(max(delta,0)/(now-start)/1024)
            self.net=now,counters
        except (OSError,psutil.Error,AttributeError):
            self.net=None
        return self.cached

    def foreground(self):
        if self.demo:
            return 'notepad.exe'
        user = ctypes.windll.user32
        user.GetForegroundWindow.restype = ctypes.c_void_p
        pid = ctypes.c_ulong()
        user.GetWindowThreadProcessId(ctypes.c_void_p(user.GetForegroundWindow()), ctypes.byref(pid))
        try:
            return psutil.Process(pid.value).name().lower() if pid.value else ''
        except psutil.Error:
            return ''


class Mixer:
    def __init__(self, demo):
        self.demo = demo
        self.levels = {'Music': 65, 'Browser': 35}

    def sessions(self):
        from pycaw.pycaw import AudioUtilities
        for session in AudioUtilities.GetAllSessions():
            try:
                if session.ProcessId and session.Process:
                    yield session.Process.name(), session.SimpleAudioVolume
            except Exception:
                continue

    def read(self):
        if self.demo:
            return self.levels.copy()
        levels = {}
        try:
            for name, audio in self.sessions():
                levels[name] = round(audio.GetMasterVolume() * 100)
        except Exception:
            pass
        return levels

    def set(self, name, value):
        if type(value) is not int or not 0 <= value <= 100 or not isinstance(name, str):
            raise ValueError()
        if self.demo and name in self.levels:
            self.levels[name] = value
            return
        if not self.demo:
            matched = False
            for exe, audio in self.sessions():
                if name == exe:
                    audio.SetMasterVolume(value / 100, None)
                    matched = True
            if matched:
                return
        raise ValueError('Audio session ended')


class MicPeak:
    """Read only the default capture endpoint's peak scalar on the PC worker."""
    def __init__(self,demo):
        self.demo=demo
        self.enabled=False
        self.endpoint=None
        self.refresh=0

    def sample(self):
        if not self.enabled:
            self.endpoint=None
            return None
        now=time.monotonic()
        if self.demo:
            import math
            return round(36+28*math.sin(now*5))
        try:
            if now>=self.refresh:
                self.refresh=now+4
                from pycaw.pycaw import IAudioMeterInformation,AudioUtilities
                from comtypes import CLSCTX_ALL
                device=AudioUtilities.GetMicrophone()
                self.endpoint=device.Activate(IAudioMeterInformation._iid_,CLSCTX_ALL,None).QueryInterface(IAudioMeterInformation)
            if self.endpoint:
                return round(self.endpoint.GetPeakValue()*100)
        except Exception:
            self.endpoint=None
        return None
