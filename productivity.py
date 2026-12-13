"""Local planner, focus clock and explicitly saved clipboard items."""
from datetime import datetime, date
import math
import re
import time

SLOTS = [f'Snippet {i}' for i in range(1,9)]
TIMER = ['Focus toggle','Focus next','Focus reset']
CLIPS = ['Clipboard history','History up','History down','History select','History close']


class Focus:
    def __init__(self, clock=time.monotonic):
        self.clock=clock
        self.end=None
        self.cycle=0
        self.left=1500

    def advance(self):
        self.end=None
        self.cycle=(self.cycle+1)%8
        self.left=900 if self.cycle==7 else 300 if self.cycle%2 else 1500

    def status(self, action=None):
        now=self.clock()
        if self.end is not None:
            self.left=max(0,math.ceil(self.end-now))
            if not self.left:
                self.advance()
        if action=='Focus reset':
            self.__init__(self.clock)
        elif action=='Focus next':
            self.advance()
        elif action=='Focus toggle':
            self.end=now+self.left if self.end is None else None
        phase='Long break' if self.cycle==7 else 'Break' if self.cycle%2 else 'Focus'
        return dict(phase=phase,remaining=self.left,running=self.end is not None,round=self.cycle//2+1)


def template(text, now=None):
    now=now or datetime.now()
    for key,fmt in [('date','%Y-%m-%d'),('time','%H:%M'),('weekday','%A')]:
        text=text.replace('{'+key+'}',now.strftime(fmt))
    return text


class Planner:
    def __init__(self,db):
        self.db=db
        with db:
            db.execute("CREATE TABLE IF NOT EXISTS agenda (id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT, title TEXT, due TEXT, done INTEGER)")
            db.execute("CREATE TABLE IF NOT EXISTS clips (name TEXT PRIMARY KEY, body TEXT)")

    def settings(self, req):
        if 'slot' in req:
            name,body=req['slot'],req.get('body')
            if name not in SLOTS or not isinstance(body,str) or len(body)>1500 or '\0' in body:
                raise ValueError()
            with self.db:
                self.db.execute('INSERT OR REPLACE INTO clips VALUES(?,?)',(name,body))
        return dict(clips=dict(self.db.execute('SELECT name,body FROM clips')), agenda=self.items())

    def items(self):
        return [dict(id=i,kind=k,title=t,due=d,done=bool(check)) for i,k,t,d,check in
                self.db.execute("SELECT * FROM agenda ORDER BY done, due='', due, id")]

    def change(self, req, desktop=False):
        if not isinstance(req,dict):
            raise ValueError()
        with self.db:
            if desktop and req.get('op')=='add':
                k,t,d=req.get('kind'),req.get('title'),req.get('due','')
                if k not in ('Task','Event') or not isinstance(t,str) or not 1<=len(t.strip())<=90:
                    raise ValueError()
                if len(self.items())>=64 or not isinstance(d,str):
                    raise ValueError()
                if k=='Event' or d:
                    if not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d',d):
                        raise ValueError()
                    datetime.fromisoformat(d)
                self.db.execute('INSERT INTO agenda(kind,title,due,done) VALUES(?,?,?,0)',(k,t.strip(),d))
            elif type(req.get('id')) is int and 0<req['id']<2**63:
                if desktop and req.get('op')=='remove':
                    self.db.execute('DELETE FROM agenda WHERE id=?',(req['id'],))
                elif type(req.get('done')) is bool:
                    self.db.execute("UPDATE agenda SET done=? WHERE id=? AND kind='Task'",(req['done'],req['id']))
                else:
                    raise ValueError()
            else:
                raise ValueError()
        return self.items()

    def snippet(self,name):
        row=self.db.execute('SELECT body FROM clips WHERE name=?',(name,)).fetchone()
        if not row or not row[0]:
            raise ValueError('Set this snippet in Studio first')
        return template(row[0])
