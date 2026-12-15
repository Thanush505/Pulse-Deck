"""Only Studio can configure launch targets. Controllers can refer to saved IDs."""
import json, os, re, secrets, subprocess, time, webbrowser
from pathlib import Path
from urllib.parse import urlsplit
import launcher, windowing


def valid_text(s,n):
    return isinstance(s,str) and len(s)<=n and (not s or s.isprintable())


def validate(item):
    if not valid_text(item['name'],48) or not item['name'].strip() or not valid_text(item['icon'],6):
        raise ValueError()
    if not re.fullmatch('#[a-fA-F0-9]{6}',item['color']) or type(item['parallel'])!=bool:
        raise ValueError()
    if type(item['page'])!=int or not -1<=item['page']<8 or type(item['volume'])!=int or not -1<=item['volume']<=100:
        raise ValueError()
    steps=item['steps']
    if not isinstance(steps,list) or not 1<=len(steps)<=24:
        raise ValueError()
    for s in steps:
        if not valid_text(s['target'],1024) or not s['target'].strip() or not valid_text(s['app'],150):
            raise ValueError()
        if not isinstance(s['args'],list) or len(s['args'])>24 or not all(valid_text(a,512) for a in s['args']):
            raise ValueError()
        if s['mode'] not in ('keep','left','right','max','min','custom','fill'):
            raise ValueError()
        for key,low,high in [('screen',0,31),('delay',0,60000),('audio',-1,100)]:
            if type(s[key])!=int or not low<=s[key]<=high:
                raise ValueError()
        if len(s['rect'])!=4 or not all(type(n)==int and abs(n)<=32000 for n in s['rect']) or min(s['rect'][2:])<100:
            raise ValueError()
        t=s['target']
        if t.startswith(('https://','http://')):
            if not urlsplit(t).hostname or s['args']:
                raise ValueError()
        elif re.fullmatch(r'store:[A-Za-z0-9._-]+![A-Za-z0-9._-]+',t) and not s['args']:
            continue
        elif t not in launcher.PROGRAMS and not re.fullmatch(r'[A-Za-z]:[\\/].+',t):
            raise ValueError()


class Workspaces:
    def __init__(self,b):
        self.b=b
        self.db=b.db
        self.demo=b.controls.demo
        self.job=None
        self.status='Ready'
        self.pending=[]
        with self.db:
            self.db.execute('CREATE TABLE IF NOT EXISTS launch_sets(id TEXT PRIMARY KEY, body TEXT, windows TEXT)')

    def items(self):
        return [dict(json.loads(body),id=k,snapshot=bool(saved)) for k,body,saved in self.db.execute('SELECT * FROM launch_sets ORDER BY rowid')]

    def stop(self):
        self.pending.clear()
        if self.job:
            self.status='Cancelled · opened apps remain open'
        self.job=None

    def handle(self,r,local):
        op=r.get('op','list')
        key=r.get('id','')
        items=self.items()
        item=next((x for x in items if x['id']==key),None)
        if op=='status':
            return self.progress()
        if op=='cancel':
            self.stop()
        elif op=='run' and item:
            if self.job:
                raise ValueError('Workspace already running')
            self.job=item
            self.index=0
            self.next=0
            self.failures=[]
            self.status='Starting '+item['name']
            if item['volume']>=0:
                try:
                    self.b.controls.execute('volume='+str(item['volume']))
                except Exception:
                    self.failures.append('Master volume')
            if 0<=item['page']<len(self.b.design['pages']):
                self.b.studio_event=(secrets.token_hex(12),item['page'],self.b.clock()+60)
            self.tick()
        elif op=='restore' and item and item['snapshot']:
            rows=self.db.execute('SELECT windows FROM launch_sets WHERE id=?',(key,)).fetchone()
            self.status=str(windowing.restore(json.loads(rows[0]),self.demo))+' windows restored'
        elif local and op=='save':
            value=r['value']
            validate(value)
            if (key and not item) or (not key and len(items)>=64):
                raise ValueError()
            key=key or secrets.token_hex(10)
            with self.db:
                self.db.execute('INSERT INTO launch_sets(id,body) VALUES(?,?) ON CONFLICT(id) DO UPDATE SET body=excluded.body',(key,json.dumps(value)))
        elif local and op=='delete' and item:
            with self.db:
                self.db.execute('DELETE FROM launch_sets WHERE id=?',(key,))
            key=''
        elif local and op=='capture' and item:
            rows=windowing.inventory(self.demo)[1]
            for row in rows:
                row.pop('handle',None)
            with self.db:
                self.db.execute('UPDATE launch_sets SET windows=? WHERE id=?',(json.dumps(rows),key))
            self.status=str(len(rows))+' window positions saved'
        elif op!='list':
            raise ValueError()
        items=self.items()
        if not local:
            items=[{k:i[k] for k in ('id','name','color','icon','snapshot')} for i in items]
        quick=bool(op=='run' and item and item.get('quick') is True and len(item['steps'])==1)
        return dict(self.progress(),items=items,id=key,quick=quick)

    def progress(self):
        return dict(status=self.status,busy=bool(self.job),current=self.job['id'] if self.job else '')

    def launch(self,s):
        target=s['target']
        name=s['app'].lower()
        if target.startswith('store:'):
            if not self.demo:
                os.startfile('shell:AppsFolder'+chr(92)+target[6:])
        elif target.startswith(('https://','http://')):
            if not self.demo and not webbrowser.open_new_tab(target):
                raise ValueError()
        else:
            path=launcher.location(target) if target in launcher.PROGRAMS else Path(target)
            name=name or (launcher.PROGRAMS[target][0] if target in launcher.PROGRAMS else Path(target).name.lower())
            if not self.demo:
                if not path or not path.exists():
                    raise FileNotFoundError()
                if path.suffix.lower()=='.exe':
                    subprocess.Popen([str(path),*s['args']],shell=False)
                elif s['args']:
                    raise ValueError()
                else:
                    os.startfile(path)
        if s['mode']!='keep' or s['audio']>=0:
            self.pending.append((s,name,self.b.clock()+12))

    def tick(self):
        job=self.job
        if not job:
            return
        now=self.b.clock()
        while self.index<len(job['steps']) and now>=self.next:
            s=job['steps'][self.index]
            self.index+=1
            try:
                self.launch(s)
            except Exception:
                self.failures.append('Step '+str(self.index)+' unavailable')
            self.next=now+(0 if job['parallel'] else s['delay']/1000)
            if not job['parallel']:
                break
        if self.pending:
            screens,wins=windowing.inventory(self.demo)
            for entry in self.pending[:]:
                step,name,end=entry
                try:
                    if step['mode']!='keep':
                        win=next(w for w in wins if w['app']==name)
                        windowing.place(win,windowing.position(screens[step['screen']],step['mode'],step['rect']),step['mode'],self.demo)
                        step['mode']='keep'
                    if step['audio']>=0:
                        self.b.mixer.set(name,step['audio'])
                except Exception:
                    if now<end:
                        continue
                    self.failures.append('Window or audio unavailable')
                self.pending.remove(entry)
        self.status=f"{self.index}/{len(job['steps'])} launched · {len(self.pending)} pending"
        if self.index==len(job['steps']) and not self.pending:
            self.job=None
            self.status='Finished · '+('; '.join(self.failures) if self.failures else job['name'])
