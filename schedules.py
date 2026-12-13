"""Studio-only weekly schedules, stored independently of dashboard imports."""
from datetime import datetime
from hashlib import sha256
import json
import re
from extensions import targets


class Schedule:
    def __init__(self,db):
        self.db=db
        with db:
            db.execute("""CREATE TABLE IF NOT EXISTS schedules(
                id INTEGER PRIMARY KEY, name TEXT, at TEXT, days TEXT,
                signature TEXT, last TEXT DEFAULT '', result TEXT DEFAULT 'Ready',
                UNIQUE(name,at))""")

    def signature(self,packs,name):
        if name not in packs.macros:
            return None
        steps=packs.macros[name]
        rule=packs.rules.get(name,{})
        names=[a for step in steps for a in targets(step)]+[rule.get('otherwise')]
        keys={n:packs.shortcuts[n] for n in names if n in packs.shortcuts}
        scope={n:packs.guards[n] for n in keys if n in packs.guards}
        spec=[steps,rule,keys]
        if scope:
            spec.append(scope)
        return sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()

    def manage(self,packs,request):
        if not isinstance(request,dict):
            raise ValueError()
        with self.db:
            if set(request)=={'remove'} and type(request['remove']) is int:
                self.db.execute('DELETE FROM schedules WHERE id=?',(request['remove'],))
            elif set(request)=={'name','at','days','signature'}:
                name,at,days=request['name'],request['at'],request['days']
                sig=self.signature(packs,name)
                if (not sig or request['signature']!=sig or not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d',at)
                        or not re.fullmatch('[0-6]{1,7}',days) or len(set(days))!=len(days)
                        or self.db.execute('SELECT count(*) FROM schedules').fetchone()[0]>=24):
                    raise ValueError()
                try:
                    self.db.execute('INSERT INTO schedules(name,at,days,signature) VALUES(?,?,?,?)',(name,at,days,sig))
                except Exception as e:
                    raise ValueError() from e
            elif request:
                raise ValueError()
        rows=[]
        for i,name,at,days,sig,last,result in self.db.execute('SELECT * FROM schedules ORDER BY at,id'):
            rows.append(dict(id=i,name=name,at=at,days=days,last=last,
                result=result if sig==self.signature(packs,name) else 'Paused · macro changed'))
        macros={n:dict(steps=steps,rule=packs.rules.get(n,{}),signature=self.signature(packs,n)) for n,steps in packs.macros.items()}
        return dict(jobs=rows,macros=macros)

    def tick(self,packs,controls,now=None):
        now=now or datetime.now()
        at=now.strftime('%H:%M')
        date=now.date().isoformat()
        ran=False
        for i,name,days,sig in self.db.execute('SELECT id,name,days,signature FROM schedules WHERE at=? AND last<>? ORDER BY id',(at,date)).fetchall():
            if str(now.weekday()) not in days or self.signature(packs,name)!=sig:
                continue
            # Claim before dispatch so a crash or repeated local hour cannot replay the job.
            with self.db:
                if not self.db.execute("UPDATE schedules SET last=?,result='Started' WHERE id=? AND last<>?",(date,i,date)).rowcount:
                    continue
            try:
                controls.run(name,packs)
                result='Simulated' if controls.demo else 'Dispatched'
            except Exception:
                result='Stopped · check app and workflow'
            with self.db:
                self.db.execute('UPDATE schedules SET result=? WHERE id=?',(result,i))
            ran=True
        return ran
