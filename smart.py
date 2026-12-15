"""v2.6 feature routing on the existing serialized backend worker."""
import json, logging
from workspaces import Workspaces
from proximity import Proximity
from cliphistory import History
from mouse_input import Mouse
from keyboard_input import keyboard
import appicons,iconpacks,windowing

RIGHTS={'workspace','clipboard','mouse','keyboard','lock'}


class Smart:
    def smart_save(self,k,value):
        with self.db:
            self.db.execute('INSERT OR REPLACE INTO settings26 VALUES(?,?)',(k,json.dumps(value)))

    def smart_setting(self,k,default):
        row=self.db.execute('SELECT value FROM settings26 WHERE name=?',(k,)).fetchone()
        return json.loads(row[0]) if row else default

    def smart_init(self):
        with self.db:
            self.db.execute('CREATE TABLE IF NOT EXISTS settings26(name TEXT PRIMARY KEY,value TEXT)')
        self.grants=self.smart_setting('permissions',{})
        self.launches=Workspaces(self)
        self.history=History(self)
        self.mouse=Mouse(self)
        self.guard=Proximity(self)
        self.disabled=False
        self.last_sample=0
        self.discovery=None

    def smart_stop(self):
        self.mouse.release()
        self.launches.stop()
        self.history.shared.clear()
        if self.guard.armed:
            self.guard.cancel()
        self.disabled=True

    def smart_tick(self):
        self.mouse.tick()
        try:
            self.launches.tick()
        except Exception:
            self.launches.stop()
            self.launches.status='Workspace interrupted'
        if self.clock()>=self.last_sample:
            self.last_sample=self.clock()+.45
            try:
                self.history.tick()
            except Exception:
                logging.debug('Clipboard entry skipped')
            self.guard.tick()

    def grant(self,key,rights):
        if not isinstance(rights,list) or not set(rights)<=RIGHTS:
            raise ValueError()
        removed=set(self.grants.get(key,[]))-set(rights)
        if rights:
            self.grants[key]=rights
        else:
            self.grants.pop(key,None)
        if key==self.guard.cfg['device'] and 'lock' not in rights:
            self.guard.cfg['mode']='off'
            self.guard.reset()
            self.smart_save('lock',self.guard.cfg)
        if 'mouse' in removed and self.devices.online.get(self.mouse.owner,{}).get('device')==key:
            self.mouse.release()
        if 'workspace' in removed:
            self.launches.stop()
        self.smart_save('permissions',self.grants)

    def studio_smart(self,r):
        feature=r['feature']
        if feature=='permissions':
            op=r.get('op','list')
            trusted=self.devices.manage({})['trusted']
            if op=='save':
                if not any(x['id']==r['id'] for x in trusted):
                    raise ValueError()
                self.grant(r['id'],r['rights'])
            elif op=='stop':
                self.quick('Disable input')
            elif op=='resume':
                self.disabled=False
            elif op!='list':
                raise ValueError()
            return dict(trusted=trusted,grants=self.grants,disabled=self.disabled)
        if feature=='manual':
            from pathlib import Path
            path=Path(r['target'])
            if not path.is_absolute() or path.drive.startswith(chr(92)) or path.suffix.lower() not in ('.exe','.lnk') or len(path.name)>100 or not path.is_file():
                raise ValueError()
            entry=dict(name=path.stem,target=str(path),app=path.name if path.suffix.lower()=='.exe' else '')
            saved=self.smart_setting('manual',[])
            self.smart_save('manual',([entry]+[a for a in saved if a!=entry])[:100])
            self.discovery=None
            return entry
        if feature=='discovery':
            if self.discovery is None or r.get('refresh'):
                self.discovery=self.smart_setting('manual',[])+appicons.discover(self.controls.demo)
            return dict(apps=self.discovery,screens=windowing.inventory(self.controls.demo)[0])
        if feature=='icon':
            return dict(image=appicons.extract(r['target'],self.controls.demo))
        if feature=='collection':
            if r.get('op')=='save':
                v=r['value']
                if not all(isinstance(v[k],list) and len(v[k])<=80 and all(isinstance(x,str) and len(x)<=256 for x in v[k]) for k in ('recent','favorites')):
                    raise ValueError()
                items=iconpacks.check(v['custom']) if v['custom'] else []
                self.smart_save('collection',dict(custom=items,recent=v['recent'],favorites=v['favorites']))
            return self.smart_setting('collection',dict(custom=[],recent=[],favorites=[]))
        if feature=='pack':
            return dict(entries=iconpacks.check(r['entries']))
        if feature=='workspace':
            if self.disabled and r.get('op')=='run':
                raise ValueError()
            return self.launches.handle(r,True)
        if feature=='clipboard':
            return self.history.handle(r,True)
        if feature=='lock':
            return self.guard.handle(r,True,'')
        raise ValueError()

    def smart_request(self,token,live,body):
        if not live['device'] or self.disabled:
            return 403,{}
        r=json.loads(body)
        feature=r['feature']
        if feature not in self.grants.get(live['device'],[]):
            return 403,{}
        now=self.clock()
        # Keep rate metadata outside the device inventory.
        if not hasattr(self,'limits'):
            self.limits={}
        self.limits={t:v for t,v in self.limits.items() if t in self.devices.online}
        slot=self.limits.setdefault(token,{}).setdefault(feature,[now,0])
        if now-slot[0]>=1:
            slot[:]=[now,0]
        slot[1]+=1
        if slot[1]>{'mouse':120,'keyboard':32,'clipboard':4}.get(feature,8):
            return 429,{}
        if feature=='workspace':
            return 200,self.launches.handle(r,False)
        if feature=='mouse':
            return 200,self.mouse.handle(r,token)
        if feature=='keyboard':
            return 200,keyboard(self.controls,r)
        if feature=='clipboard':
            return 200,self.history.handle(r,False)
        if feature=='lock':
            return 200,self.guard.handle(r,False,live['device'])
        return 400,{}
