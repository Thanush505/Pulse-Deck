"""PC-only settings and explicitly shared presentation frames."""
import base64
import io
import json
import os
from pathlib import Path
import secrets
from PIL import Image

SLIDES={'start':[116],'current':[16,116],'previous':[37],'next':[39],'blank':[66],'end':[27]}


class Preview:
    def __init__(self,clock):
        self.clock=clock
        self.stop()

    def stop(self):
        self.owner=self.key=self.frame=''
        self.until=self.updated=0

    def expire(self,online):
        if self.clock()>=self.until or not any(r['device'] and r['id']==self.owner for r in online.values()):
            self.stop()
        elif self.clock()-self.updated>3:
            self.frame=''

    def manage(self,online,req):
        self.expire(online)
        op=req['op']
        if op=='start':
            if not any(v['device'] and v['id']==req['id'] for v in online.values()):
                raise ValueError()
            self.stop()
            self.owner=req['id']
            self.key=secrets.token_urlsafe(24)
            self.until=self.clock()+300
            return {'key':self.key}
        if not self.key or req['key']!=self.key:
            raise ValueError()
        if op=='stop':
            self.stop()
        elif op=='frame':
            frame=req['frame']
            if not isinstance(frame,str) or len(frame)>390000:
                raise ValueError()
            try:
                with Image.open(io.BytesIO(base64.b64decode(frame,validate=True)),formats=['JPEG']) as image:
                    if image.width>960 or image.height>540:
                        raise ValueError()
                    image.verify()
            except Exception as error:
                raise ValueError() from error
            self.frame=frame
            self.updated=self.clock()
        else:
            raise ValueError()
        return dict(seconds=max(0,int(self.until-self.clock())))

    def read(self,online,live):
        self.expire(online)
        if not live['device'] or not self.owner or live['id']!=self.owner:
            return 403,{}
        return 200,dict(frame=self.frame)


class Companion:
    def __init__(self,db,mixer,demo):
        self.db,self.mixer,self.demo=db,mixer,demo
        self.mode='Off'
        self.default='speakers'
        with db:
            db.execute('CREATE TABLE IF NOT EXISTS mixes(name TEXT PRIMARY KEY, levels TEXT)')

    def outputs(self):
        if self.demo:
            return {'speakers':'Desk speakers','headset':'Headphones'},self.default
        try:
            from pycaw.pycaw import AudioUtilities
            devices=AudioUtilities.GetAllDevices(0,1)
            return {d.id:d.FriendlyName or 'Playback device' for d in devices},AudioUtilities.GetSpeakers().id
        except Exception:
            return {},''

    def route(self,target):
        if target not in self.outputs()[0]:
            raise ValueError()
        if self.demo:
            self.default=target
            return
        try:
            import comtypes
            from pycaw.constants import CLSID_CPolicyConfigClient,ERole
            from pycaw.api.policyconfig import IPolicyConfig
            policy=comtypes.CoCreateInstance(CLSID_CPolicyConfigClient,IPolicyConfig,comtypes.CLSCTX_ALL)
            for role in (ERole.eConsole,ERole.eMultimedia):
                policy.SetDefaultEndpoint(target,role.value)
        except Exception as error:
            raise ValueError() from error

    def startup(self,mode=None):
        if mode is not None and mode not in ('Off','Wi-Fi','Auto USB + Wi-Fi'):
            raise ValueError()
        if self.demo:
            if mode is not None:
                self.mode=mode
            return self.mode
        root=Path(__file__).resolve().parent
        runtime=root/'runtime'/'pythonw.exe'
        if not runtime.is_file():
            return 'Installer only'
        try:
            from comtypes.client import CreateObject
            shell=CreateObject('WScript.Shell',dynamic=True)
            import ctypes
            folder=ctypes.create_unicode_buffer(260)
            if ctypes.windll.shell32.SHGetFolderPathW(None,7,None,0,folder)!=0:
                raise ValueError()
            link=Path(folder.value)/'Pulse Deck.lnk'
            shortcut=shell.CreateShortcut(str(link))
            if link.exists() and Path(shortcut.TargetPath)!=runtime:
                return 'Other installation'
            if mode=='Off' and link.exists():
                link.unlink()
            elif mode and mode!='Off':
                shortcut.TargetPath=str(runtime)
                shortcut.IconLocation=str(root/'PulseDeck.ico')+',0'
                shortcut.WorkingDirectory=str(root)
                shortcut.Arguments='"'+str(root/'launch.py')+'" --tray'+(' --hybrid' if mode.startswith('Auto') else '')
                shortcut.Save()
            return ('Auto USB + Wi-Fi' if '--hybrid' in shortcut.Arguments else 'Wi-Fi') if link.exists() else 'Off'
        except Exception:
            return 'Unavailable'

    def handle(self,req):
        op=req.get('op','list')
        name=req.get('name','')
        note=''
        if op=='adjust':
            self.mixer.set(req['app'],req['value'])
            note='Volume updated'
        elif op=='route':
            self.route(req['target'])
        elif op=='startup':
            if self.startup(req['mode'])!=req['mode']:
                raise ValueError()
        elif op in ('save','apply','delete'):
            if not isinstance(name,str) or not 1<=len(name.strip())<=32:
                raise ValueError()
            row=self.db.execute('SELECT levels FROM mixes WHERE name=?',(name,)).fetchone()
            if op=='save':
                levels=req['levels']
                active=self.mixer.read()
                if (not isinstance(levels,dict) or not 1<=len(levels)<=32 or
                    any(k not in active or type(v)!=int or not 0<=v<=100 for k,v in levels.items())):
                    raise ValueError()
                if not row and self.db.execute('SELECT count(*) FROM mixes').fetchone()[0]>=16:
                    raise ValueError()
                with self.db:
                    self.db.execute('INSERT OR REPLACE INTO mixes VALUES(?,?)',(name,json.dumps(levels)))
            elif not row:
                raise ValueError()
            elif op=='delete':
                with self.db:
                    self.db.execute('DELETE FROM mixes WHERE name=?',(name,))
            else:
                levels=json.loads(row[0])
                applied=0
                for app,value in levels.items():
                    try:
                        self.mixer.set(app,value)
                        applied+=1
                    except Exception:
                        continue
                note=f'Applied {applied} of {len(levels)} app levels'
        elif op!='list':
            raise ValueError()
        outputs,current=self.outputs()
        return dict(outputs=outputs,current=current,startup=self.startup(),levels=self.mixer.read(),demo=self.demo,
                    mixes=[r[0] for r in self.db.execute('SELECT name FROM mixes ORDER BY name')],note=note)
