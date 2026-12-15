"""Opt-in presence monitor. Never unlocks or authenticates a user."""
import ctypes, time, uuid, math


class Proximity:
    def __init__(self,b):
        self.b=b
        self.cfg=b.smart_setting('lock',dict(mode='off',device='',delay=30,threshold=-78,grace=45))
        self.events=b.smart_setting('events',[])
        self.watcher=None
        self.notify=None
        self.reset()

    def reset(self):
        self.since=self.deadline=self.signal=self.seen=None
        self.armed=False
        self.paused=0
        self.label='Off' if self.cfg['mode']=='off' else 'Waiting for trusted device'
        self.beacon=str(uuid.uuid4())
        self.rssi=None
        self.watch_error=False
        if self.watcher:
            try:
                self.watcher.stop()
            except Exception:
                pass
            self.watcher=None
        if self.cfg['mode']=='ble' and not self.b.controls.demo:
            try:
                from winrt.windows.devices.bluetooth.advertisement import BluetoothLEAdvertisementWatcher
                self.watcher=BluetoothLEAdvertisementWatcher()
                self.watcher.add_received(self.received)
                self.watcher.start()
            except Exception:
                self.watch_error=True

    def received(self,watcher,event):
        if self.watcher and self.beacon in map(str,event.advertisement.service_uuids):
            self.sample(event.raw_signal_strength_in_dbm)

    def sample(self,value):
        if -125<=value<0:
            self.rssi=value if self.rssi is None else .75*self.rssi+.25*value
            self.signal=self.b.clock()

    def log(self,note):
        self.events=([time.strftime('%m-%d %H:%M')+' · '+note]+self.events)[:24]
        self.b.smart_save('events',self.events)

    def lock(self):
        self.armed=False
        self.since=self.deadline=None
        ok=self.b.controls.demo or ctypes.windll.user32.LockWorkStation()
        self.label='Lock requested' if ok else 'Windows declined lock'
        self.log(self.label)
        self.paused=self.b.clock()+60

    def cancel(self):
        self.paused=self.b.clock()+300
        self.armed=False
        self.since=self.deadline=None
        self.label='Paused for 5 minutes'
        self.log(self.label)

    def tick(self):
        cfg=self.cfg
        now=self.b.clock()
        if cfg['mode']=='off' or now<self.paused:
            return
        if self.watcher and not self.watch_error:
            try:
                self.watch_error=int(self.watcher.status)!=1
            except Exception:
                self.watch_error=True
        if self.watch_error:
            self.label='Bluetooth scanner unavailable · locking suspended'
            self.armed=False
            self.deadline=self.since=None
            return
        recent=any(v['device']==cfg['device'] and now-v['last']<24 for v in self.b.devices.online.values())
        if recent:
            self.seen=now
        near=recent
        if cfg['mode']=='ble':
            near=self.signal is not None and now-self.signal<15 and self.rssi>=cfg['threshold']+(0 if self.armed else 4)
        if near:
            if self.deadline:
                self.log('Presence restored')
            self.since=self.deadline=None
            if recent:
                self.armed=True
            self.label='Near · monitoring' if self.armed else 'Waiting for trusted device'
            return
        if not self.armed:
            self.label='Waiting for trusted device'
            return
        if self.since is None:
            self.since=now
        if now-self.since<cfg['grace']:
            self.label='Signal lost · connection grace period'
            return
        if self.deadline is None:
            self.deadline=now+cfg['delay']
            self.log('Countdown started')
            if self.notify:
                try:
                    self.notify('Lock in '+str(cfg['delay'])+' seconds. Use Pause lock in the Pulse tray menu.', 'Pulse Deck')
                except Exception:
                    pass
        self.label='Lock in '+str(max(0,math.ceil(self.deadline-now)))+' s'
        if now>=self.deadline:
            self.lock()

    def handle(self,r,local,device):
        op=r.get('op','list')
        if op=='save' and local:
            cfg=r['settings']
            if cfg['mode'] not in ('ble','network','off') or (cfg['mode']!='off' and 'lock' not in self.b.grants.get(cfg['device'],[])):
                raise ValueError()
            for key,a,b in [('threshold',-110,-35),('delay',10,3600),('grace',15,600)]:
                if type(cfg[key])!=int or not a<=cfg[key]<=b:
                    raise ValueError()
            self.b.smart_save('lock',cfg)
            self.cfg=cfg
            self.reset()
            self.log('Mode · '+cfg['mode'])
        elif op=='lock':
            self.lock()
        elif op=='pause' and (local or device==self.cfg['device']):
            self.cancel()
        elif op!='list':
            raise ValueError()
        return dict(status=self.label,events=self.events,settings=self.cfg if local else {},
                    beacon=self.beacon if device==self.cfg['device'] and self.cfg['mode']=='ble' else '',
                    signal=round(self.rssi) if self.rssi is not None else None)
