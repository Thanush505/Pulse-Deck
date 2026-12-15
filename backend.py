"""Local pairing, session lifecycle and versioned layout storage."""
import json
from playback import Playback
import triggers
from telemetry import MicPeak
import display
import desk
from schedules import Schedule
import launcher
from exchange import TextSession
from companion import Preview,Companion,SLIDES
import catalog
import re
import secrets
import sqlite3
import time

from controls import Controls
from devices import Devices
from productivity import Planner,Focus
from datetime import datetime
from design import upgrade, validate
from extensions import Packs
from telemetry import Monitor, Mixer

DEFAULTS = [
    ['Files', 'Notes', 'Calculator', 'Copy', 'Paste', 'Screenshot',
     'Snap left', 'Switch app', 'Snap right'],
    ['Save', 'Find', 'Undo', 'Copy', 'Paste', 'Select all',
     'New tab', 'Reopen tab', 'Clipboard']
]


from smart import Smart


class Backend(Smart):
    def __init__(self, path, demo=False, clock=time.monotonic):
        self.clock = clock
        self.studio_event = None
        self.timer=desk.Countdown(clock)
        self.controls = Controls(demo)
        self.base = Packs()
        self.monitor = Monitor(demo)
        self.mixer = Mixer(demo)
        self.pin = secrets.token_hex(4)
        self.sessions = {}
        self.retry = 0
        self.db = sqlite3.connect(path)
        with self.db:
            self.db.execute('CREATE TABLE IF NOT EXISTS dashboard '
                            '(id INTEGER PRIMARY KEY, revision INTEGER, tiles TEXT)')
            self.db.execute('INSERT OR IGNORE INTO dashboard VALUES (1, 0, ?)',
                            (json.dumps(DEFAULTS),))

            self.db.execute('CREATE TABLE IF NOT EXISTS design (id INTEGER PRIMARY KEY, body TEXT)')
            self.db.execute('CREATE TABLE IF NOT EXISTS recovery (revision INTEGER PRIMARY KEY, saved TEXT, body TEXT)')
        row = self.db.execute('SELECT body FROM design WHERE id=1').fetchone()
        self.design = json.loads(row[0]) if row else dict(
            background='#101114', accent='#cffb78', macros={},
            tiles=[[dict(icon='', size=1, color='#282932') for _ in range(9)] for _ in range(2)])
        with self.db:
            self.db.execute('CREATE TABLE IF NOT EXISTS workspaces(name TEXT PRIMARY KEY,body TEXT,saved TEXT)')
        self.devices=Devices(self.db,clock,self.sessions)
        self.hybrid=False
        self.preview=Preview(clock)
        self.companion=Companion(self.db,self.mixer,demo)
        self.schedule=Schedule(self.db)
        self.mic=MicPeak(demo)
        self.playback=Playback(demo)
        from inbox import Inbox
        self.inbox=Inbox(clock)
        self.alert_ids=[]
        self.alerts=[]
        self.text_session=TextSession(clock,demo)
        self.pointer_enabled=False
        self.planner=Planner(self.db)
        self.controls.planner=self.planner
        self.controls.foreground=self.monitor.foreground
        self.controls.focus=Focus(clock)
        self.smart_init()
        self.cached=None
        upgrade(self.design)
        self.packs = Packs(extra=self.design['macros'],rules=self.design['rules'],recorded=catalog.shortcuts(self.design))
        self.packs.guards=catalog.guards(self.design)

    def quick(self,action):
        if action=='Pause lock':
            self.guard.cancel()
        elif action=='Lock PC':
            self.guard.lock()
        elif action=='Stop sharing':
            self.preview.stop()
        elif action=='Disable input':
            self.smart_stop()
            self.preview.stop()
            self.inbox.clear()
            self.text_session.clear()
            self.pointer_enabled=False
        elif action in ('Mute','Play / pause','Focus toggle'):
            self.controls.run(action,self.packs)

    def tick(self):
        self.inbox.expire(self.devices.online)
        self.devices.expire()
        self.text_session.expire(self.devices.online)
        self.preview.expire(self.devices.online)
        return not self.disabled and self.schedule.tick(self.packs,self.controls)

    def workspaces(self,req):
        op=req.get('op','list')
        name=req.get('name','')
        if op!='list' and (not isinstance(name,str) or not 1<=len(name.strip())<=32):
            raise ValueError()
        if op=='save':
            body=json.dumps(dict(design=req['design'],layouts=req['layouts']))
            if len(body.encode())>4900000:
                raise ValueError()
            self.edit(dict(json.loads(body),revision=0,preview=True))
            with self.db:
                if (self.db.execute('SELECT COUNT(*) FROM workspaces').fetchone()[0]>=8
                        and not self.db.execute('SELECT 1 FROM workspaces WHERE name=?',(name,)).fetchone()):
                    raise ValueError()
                self.db.execute('INSERT OR REPLACE INTO workspaces VALUES(?,?,?)',
                                (name,body,datetime.now().isoformat(timespec='seconds')))
        elif op=='load':
            row=self.db.execute('SELECT body FROM workspaces WHERE name=?',(name,)).fetchone()
            if not row:
                raise ValueError()
            draft=json.loads(row[0])
            self.edit(dict(draft,revision=0,preview=True))
            return draft
        elif op=='remove':
            with self.db:
                self.db.execute('DELETE FROM workspaces WHERE name=?',(name,))
        elif op!='list':
            raise ValueError()
        return dict(entries=self.db.execute('SELECT name,saved FROM workspaces ORDER BY name').fetchall())

    def icons(self,req):
        from design import image
        if not isinstance(req,dict):
            raise ValueError()
        with self.db:
            self.db.execute('CREATE TABLE IF NOT EXISTS icon_library (name TEXT PRIMARY KEY COLLATE NOCASE, glyph TEXT, picture TEXT)')
            if req!={'op':'list'}:
                name=req.get('name')
                if not isinstance(name,str) or not 1<=len(name.strip())<=24 or name!=name.strip():
                    raise ValueError()
                if req=={'op':'remove','name':name}:
                    self.db.execute('DELETE FROM icon_library WHERE name=?',(name,))
                elif set(req)=={'op','name','glyph','picture'} and req['op']=='add':
                    glyph,picture=req['glyph'],req['picture']
                    if not isinstance(glyph,str) or not isinstance(picture,str) or len(glyph)>6 or bool(glyph.strip())==bool(picture):
                        raise ValueError()
                    if picture:
                        image(picture,False)
                    n,size=self.db.execute('SELECT count(*),coalesce(sum(length(picture)),0) FROM icon_library').fetchone()
                    if n>=48 or size+len(picture)>3000000 or self.db.execute('SELECT 1 FROM icon_library WHERE name=?',(name,)).fetchone():
                        raise ValueError()
                    self.db.execute('INSERT INTO icon_library VALUES(?,?,?)',(name,glyph,picture))
                else:
                    raise ValueError()
            return dict(entries=[dict(name=n,glyph=g,picture=p) for n,g,p in
                self.db.execute('SELECT name,glyph,picture FROM icon_library ORDER BY name')])

    def tools(self,req):
        if set(req)=={'download'}:
            self.devices.expire()
            return self.inbox.download(self.devices.online,req['download'])
        if set(req)=={'icons'}:
            return self.icons(req['icons'])
        if set(req)=={'workspace'}:
            return self.workspaces(req['workspace'])
        if set(req)=={'preview'}:
            self.devices.expire()
            return self.preview.manage(self.devices.online,req['preview'])
        if set(req)=={'companion'}:
            return self.companion.handle(req['companion'])
        if req=={'updates':True}:
            return dict(newer='' if self.controls.demo else desk.local_update())
        if req=={'apps':True}:
            return dict(apps=launcher.library(self.controls.demo),demo=self.controls.demo)
        if set(req)=={'schedule'}:
            return self.schedule.manage(self.packs,req['schedule'])
        if 'mic' in req:
            if type(req['mic'])!=bool:
                raise ValueError()
            self.mic.enabled=req['mic']
            self.mic.refresh=0
        if req=={'meter':True}:
            return dict(level=self.mic.sample(),enabled=self.mic.enabled)
        if 'alert' in req:
            message=req['alert']
            if not isinstance(message,str) or len(message)>120:
                raise ValueError()
            if message.strip():
                self.alert_ids=([secrets.token_hex(8)]+self.alert_ids)[:5]
                self.alerts=([datetime.now().strftime('%H:%M')+'  '+message.strip()]+self.alerts)[:5]
            else:
                self.alert_ids=[]
                self.alerts=[]
        if 'pointer' in req:
            if type(req['pointer'])!=bool:
                raise ValueError()
            self.pointer_enabled=req['pointer']
        if 'revision' in req:
            row=self.db.execute('SELECT body FROM recovery WHERE revision=?',(req['revision'],)).fetchone()
            if not row:
                raise ValueError()
            draft=json.loads(row[0])
            self.edit(dict(draft,preview=True,revision=self.snapshot()['revision']))
            return draft
        return dict(mic=self.mic.enabled,pointer=self.pointer_enabled,metrics=self.monitor.sample(),
                    backups=self.db.execute('SELECT revision,saved FROM recovery ORDER BY revision DESC').fetchall())

    def edit(self, payload):
        status = 200
        if 'studioPage' in payload:
            page = payload['studioPage']
            if type(page) is not int or not 0 <= page < len(payload.get('design', self.design)['pages']):
                raise ValueError()
            if set(payload) == {'revision', 'studioPage'}:
                revision = self.snapshot()['revision']
                if type(payload['revision']) is not int or payload['revision'] != revision:
                    return 409, dict(revision=revision)
                self.studio_event = (secrets.token_hex(12), page, self.clock()+60)
                return 200, dict(revision=revision)
        if payload:
            style = payload['design']
            validate(style)
            if not isinstance(style['macros'], dict) or len(style['macros']) > 32:
                raise ValueError()
            packs = Packs(extra=style['macros'],rules=style['rules'],recorded=catalog.shortcuts(style))
            packs.guards=catalog.guards(style)
            wheel=style['radial']
            if not isinstance(wheel,list) or len(wheel)!=6 or any(a not in packs.names for a in wheel):
                raise ValueError()
            colors = [style['background'], style['accent']]
            rows = style['tiles']
            if not isinstance(rows, list) or len(rows) != len(style['pages']):
                raise ValueError()
            for row in rows:
                if not isinstance(row, list) or len(row) != 9:
                    raise ValueError()
                for tile in row:
                    if (type(tile['size']) is not int
                            or tile['size'] not in (1,2,3) or not isinstance(tile['icon'], str)
                            or len(tile['icon']) > 6):
                        raise ValueError()
                    if any(tile[k] not in ['']+packs.names for k in ('hold','double')):
                        raise ValueError()
                    colors.append(tile['color'])
            if not all(re.fullmatch('#[0-9a-fA-F]{6}', color) for color in colors):
                raise ValueError()
            status, _ = self.save(json.dumps(payload), packs, style)
            if status == 200 and 'studioPage' in payload and not payload.get('preview'):
                self.studio_event = (secrets.token_hex(12), page, self.clock()+60)
        return status, dict(self.snapshot(), design=self.design, base=self.base.names, catalog=catalog.CATALOG, channels=list(self.mixer.read()),
                            steps=[a for a in self.base.names if a not in self.base.macros])

    def snapshot(self):
        if self.cached is not None:
            return json.loads(self.cached)
        revision, tiles = self.db.execute(
            'SELECT revision, tiles FROM dashboard WHERE id=1').fetchone()
        view = dict(self.design, tiles=[[dict(tile) for tile in row] for row in self.design['tiles']])
        view.pop('assets')
        for field in ('recorded','installed','profiles','triggers'):
            view.pop(field,None)
        layouts = json.loads(tiles)
        symbols = ['⧉','▣','↶','↷','↓','⌕','☷','＋','↺','⇄','▤','▱','⌗','◧','◨','▷','▥','✎','±','♪']
        defaults = dict(zip(self.base.names, symbols))
        for row, names in zip(view['tiles'], layouts):
            for tile, name in zip(row, names):
                if not tile['icon']:
                    tile['icon'] = defaults.get(name,'✦')
        result=dict(revision=revision, layouts=layouts, design=view)
        self.cached=json.dumps(result,ensure_ascii=False)
        return result

    def save(self, body, packs=None, design=None):
        payload = json.loads(body)
        if not isinstance(payload, dict):
            raise ValueError()
        tiles = payload.get('layouts')
        revision = payload.get('revision')
        if type(revision) is not int or not 0 <= revision < 2**63 - 1:
            raise ValueError()
        if not isinstance(tiles, list) or len(tiles) != len((design or self.design)['pages']):
            raise ValueError()
        for row in tiles:
            if not isinstance(row, list) or len(row) != 9 or any(x not in (packs or self.packs).names for x in row):
                raise ValueError()
        if payload.get('preview') is True and design is not None:
            return 200, self.snapshot()
        with self.db:
            old=self.snapshot()['layouts']
            updated = self.db.execute(
                'UPDATE dashboard SET tiles=?, revision=revision+1 WHERE id=1 AND revision=?',
                (json.dumps(tiles), revision)).rowcount
            if updated:
                prior=dict(layouts=old,design=self.design)
                self.db.execute('INSERT INTO recovery VALUES(?,?,?)',(revision,datetime.now().isoformat(timespec='seconds'),json.dumps(prior)))
                self.db.execute('DELETE FROM recovery WHERE revision NOT IN (SELECT revision FROM recovery ORDER BY revision DESC LIMIT 8)')
            if updated and design is not None:
                self.db.execute('INSERT OR REPLACE INTO design VALUES(1,?)', (json.dumps(design),))
        if updated:
            self.studio_event=None
            self.cached=None
        if updated and design is not None:
            self.design, self.packs = design, packs
        return (200 if updated else 409), self.snapshot()

    def compose(self,body):
        """Publish one trusted mobile page draft without accepting new commands."""
        from copy import deepcopy
        request=json.loads(body)
        if not isinstance(request,dict) or set(request)!={'page','revision','name','tiles'}:
            raise ValueError()
        page,rev,name,changes=(request[k] for k in ('page','revision','name','tiles'))
        snap=self.snapshot()
        if type(rev) is not int or type(page) is not int:
            raise ValueError()
        if rev!=snap['revision']:
            return 409,{'error':'Dashboard changed'}
        design=deepcopy(self.design)
        layouts=snap['layouts']
        pages=design['pages']
        if not 0<=page<=len(pages) or page>=8 or not isinstance(name,str) or not 1<=len(name.strip())<=20:
            raise ValueError()
        if not isinstance(changes,list) or len(changes)!=9:
            raise ValueError()
        adding=page==len(pages)
        if adding:
            pages.append(name.strip())
            layouts.append(['Copy']*9)
            design['tiles'].append([dict(rect=[i%3*4,i//3*4,4,4],size=1) for i in range(9)])
        elif name!=pages[page]:
            raise ValueError()
        for i,entry in enumerate(changes):
            if entry is None and not adding:
                continue
            if not isinstance(entry,list) or len(entry)!=7:
                raise ValueError()
            action,kind,label,icon,color,radius,motion=entry
            if not all(isinstance(s,str) for s in (action,kind,label,icon,color,motion)):
                raise ValueError()
            if action not in self.packs.names or kind in ('Folder','App audio'):
                raise ValueError()
            layouts[page][i]=action
            design['tiles'][page][i].pop('states',None)
            design['tiles'][page][i].update(kind=kind,label=label,icon=icon,color=color,
                radius=radius,animation=motion,image='',target=0,channel='',double='',hold='')
        refs={design['wallpaper']}|{t['image'] for row in design['tiles'] for t in row}
        refs.update(key for row in design['tiles'] for t in row for key in t.get('states',{}).values())
        design['assets']={k:v for k,v in design['assets'].items() if k in refs}
        payload=dict(revision=rev,design=design,layouts=layouts)
        if len(json.dumps(payload,ensure_ascii=False).encode())>4900000:
            raise ValueError()
        status,result=self.edit(payload)
        return status,dict(revision=result['revision'],page=page)

    def arrange(self,body):
        data=json.loads(body)
        if not isinstance(data,dict) or set(data)!={'page','revision','order'}:
            raise ValueError()
        rev,page,order=data['revision'],data['page'],data['order']
        if type(rev) is not int or type(page) is not int:
            raise ValueError()
        snap=self.snapshot()
        if rev!=snap['revision']:
            return 409,{'error':'Dashboard changed'}
        if (not 0<=page<len(self.design['pages']) or not isinstance(order,list) or len(order)!=9
                or any(type(n) is not int for n in order) or sorted(order)!=list(range(9))):
            raise ValueError()
        from copy import deepcopy
        design=deepcopy(self.design)
        tiles=design['tiles'][page]
        for i,source in enumerate(order):
            tiles[i]['rect']=self.design['tiles'][page][source]['rect'][:]
        result,saved=self.save(json.dumps(dict(layouts=snap['layouts'],revision=rev)),self.packs,design)
        return result,dict(revision=saved['revision'])

    def broadcast(self, tokens):
        # One shared desktop snapshot per tick, authorized individually.
        now=self.clock()
        active={token for token in tokens if self.sessions.get(token,0)>now}
        if not active:
            return set(),None
        status,state=self.request('/run',next(iter(active)),'state',None)
        return (active,json.dumps(state)) if status==200 else (set(),None)

    def manage(self,req):
        if req.get('op') in ('allowFile','stopFile'):
            self.devices.expire()
            self.inbox.manage(self.devices.online,req)
            result=self.devices.manage({})
        elif req.get('op') in ('allowText','stopText','shareText'):
            self.devices.expire()
            self.text_session.manage(self.devices.online,req)
            result=self.devices.manage({})
        else:
            result=self.devices.manage(req)
            if req.get('op')=='revoke':
                self.grant(req['id'],[])
            self.mouse.tick()
        self.text_session.expire(self.devices.online)
        self.preview.expire(self.devices.online)
        result['inbox']=self.inbox.status(self.devices.online)
        result['sharing']=self.preview.owner
        result['textOwner']=self.text_session.owner
        result['seconds']=max(0,int(self.text_session.until-self.clock()))
        if req.get('op') in ('revoke','reject','disconnect'):
            self.pin=secrets.token_hex(4)
        return result

    def request(self, route, token, body, transport='Local', command=''):
        now = self.clock()
        self.devices.expire()
        if route in ('/challenge','/resume'):
            try:
                return self.devices.authenticate(route,body)
            except (ValueError,TypeError,KeyError,RecursionError):
                return 400,{}
        if route == '/pair':
            if now < self.retry:
                return 429, {}
            if not secrets.compare_digest(body.encode(), self.pin.encode()):
                self.retry = now + 2
                return 401, {}
            return self.devices.issue()
        if token not in self.sessions:
            return 401, {}
        if route == '/logout':
            self.devices.drop(token)
            self.inbox.expire(self.devices.online)
            return 200, {}
        live=self.devices.online[token]
        if transport:
            live.update(last=now,route=transport)
        if route=='/ping':
            return 200,dict(version='2.6.1',hybrid=self.hybrid,trusted=bool(live['device']))
        if route=='/remember':
            try:
                return self.devices.register(token,body)
            except (ValueError,TypeError,KeyError,RecursionError):
                return 400,{}
        if self.disabled and (route in ('/smart','/pointer','/slides','/display','/text','/mixer') or (route=='/run' and body!='state')):
            return 403,{}
        if command and route in ('/smart','/run','/mixer','/task','/pointer','/display','/text','/slides','/timer','/arrange','/compose','/upload') and body!='state':
            if not re.fullmatch('[a-f0-9-]{16,64}',command):
                return 400,{}
            seen=self.devices.commands.setdefault(token,{})
            if command in seen:
                return 409,{'error':'Command already received'}
            if len(seen)>=256:
                seen.pop(next(iter(seen)))
            seen[command]=True
        try:
            if route=='/smart':
                if not command or body=='state':
                    return 400,{}
                try:
                    return self.smart_request(token,live,body)
                except Exception:
                    return 400,dict(error='Check input or permission')
            if route=='/preview':
                return self.preview.read(self.devices.online,live)
            if route=='/slides':
                if not command or body not in SLIDES:
                    return 400,{}
                if not self.controls.demo:
                    self.controls.shortcut(SLIDES[body])
                return 200,dict(ok=True)
            if route=='/upload':
                if not command or body=='state':
                    return 400,{}
                return self.inbox.receive(self.devices.online,token,body)
            if route=='/text':
                if not command or body=='state':
                    return 400,{}
                self.text_session.expire(self.devices.online)
                return self.text_session.handle(live,body)
            if route in ('/arrange','/compose'):
                if not live['device']:
                    return 403,{}
                if not command:
                    return 400,{}
                return self.arrange(body) if route=='/arrange' else self.compose(body)
            if route=='/apps' and body=='state':
                return 200,dict(apps=launcher.library(self.controls.demo))
            if route=='/timer':
                if not command:
                    return 400,{}
                self.timer.change(body)
                route,body='/run','state'
            notice=None
            if route=='/display':
                if not command:
                    return 400,{}
                notice=display.apply(self.controls,body)
                route,body='/run','state'
            if route=='/pointer':
                if not self.pointer_enabled:
                    return 403,{}
                if not command:
                    return 400,{}
                self.controls.pointer(json.loads(body))
                return 200,{}
            if route == '/assets':
                return 200, dict(assets=self.design['assets'], revision=self.snapshot()['revision'])
            if route == '/layouts':
                return self.save(body)
            if route == '/task':
                self.planner.change(json.loads(body))
                body='state'
            if route == '/mixer':
                change = json.loads(body)
                if not isinstance(change, dict):
                    raise ValueError()
                self.mixer.set(change.get('name'), change.get('value'))
                body = 'state'
            if route in ('/run', '/mixer', '/task'):
                try:
                    state = self.controls.run(body, self.packs)
                except ValueError as error:
                    if body not in self.packs.names:
                        raise
                    state = self.controls.state(self.packs)
                    state['notice'] = str(error)
                if notice:
                    state['notice']=notice
                app=self.monitor.foreground()
                profile=self.design['profiles'].get(app,self.packs.profiles.get(app))
                state['pointer']=self.pointer_enabled
                state['smart']=dict(lock=self.guard.label,workspace=self.launches.progress(),paused=self.disabled,foreground=app if app and any(t.get('states') and t.get('channel','').lower()==app.lower() for row in self.design['tiles'] for t in row) else '')
                state['alerts']=self.alerts
                state['alertIds']=self.alert_ids
                if any(t['kind']=='Now playing' for row in self.design['tiles'] for t in row):
                    state['playing']=self.playback.read()
                state.update(countdown=self.timer.state(),version='2.6.1',hybrid=self.hybrid,agenda=self.planner.items(),localTime=datetime.now().isoformat(timespec='minutes'))
                metrics=dict(self.monitor.sample(),mic=self.mic.sample())
                reason='App rule' if profile is not None else 'No match'
                if profile is None and self.design['triggers']:
                    profile=0
                profile,matched=triggers.resolve(self.design['triggers'],metrics,state['focus'],state['localTime'][-5:],profile)
                if matched:
                    reason={'cpu':'CPU','ram':'RAM','hours':'Time'}.get(matched,matched.title())
                elif reason=='No match' and profile==0:
                    reason='Default'
                state.update(autoReason=reason,metrics=metrics, mixer=self.mixer.read(), autoProfile=profile)
                if self.studio_event and self.clock()<self.studio_event[2]:
                    state.update(studioEvent=self.studio_event[0],studioPage=self.studio_event[1])
                return 200, state | self.snapshot()
        except (ValueError, RecursionError):
            return 400, dict(error='Invalid action or layout')
        return 404, {}
