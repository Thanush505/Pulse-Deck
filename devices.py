"""PC-approved public keys and live controller inventory."""
import base64
import hashlib
import json
import secrets
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.exceptions import InvalidSignature


class Devices:
    def __init__(self, db, clock, sessions):
        self.db, self.clock, self.sessions = db, clock, sessions
        self.online = {}
        self.pending = {}
        self.challenges = {}
        self.commands = {}
        with db:
            db.execute('CREATE TABLE IF NOT EXISTS controllers (id TEXT PRIMARY KEY, label TEXT, public BLOB)')

    def expire(self):
        now = self.clock()
        for token in list(self.online):
            if self.sessions.get(token,0)<=now:
                self.drop(token)
        for key, value in list(self.challenges.items()):
            if value[0]<=now:
                del self.challenges[key]
        for key, value in list(self.pending.items()):
            if value[0]<=now:
                del self.pending[key]

    def drop(self, token):
        self.sessions.pop(token,None)
        self.online.pop(token,None)
        self.commands.pop(token,None)
        for device in list(self.pending):
            if self.pending[device][1]==token:
                del self.pending[device]

    def issue(self, device='', label='Controller'):
        self.expire()
        if device:
            for t,r in list(self.online.items()):
                if r['device']==device:
                    self.drop(t)
        if len(self.sessions)>=16:
            self.drop(min(self.online,key=lambda t:self.online[t]['last']))
        token=secrets.token_urlsafe(32)
        now=self.clock()
        self.sessions[token]=now+43200
        self.online[token]=dict(id=secrets.token_hex(12),label=label,device=device,last=now,route='Connecting')
        return 200,dict(token=token)

    def register(self, token, raw):
        req=json.loads(raw)
        key=base64.b64decode(req['key'],validate=True)
        public=serialization.load_der_public_key(key)
        if not isinstance(public,ec.EllipticCurvePublicKey) or not isinstance(public.curve,ec.SECP256R1):
            raise ValueError()
        label=req['name']
        if not isinstance(label,str) or not 1<=len(label.strip())<=48:
            raise ValueError()
        device=hashlib.sha256(key).hexdigest()
        if self.db.execute('SELECT 1 FROM controllers WHERE id=?',(device,)).fetchone():
            return 409,{}
        if len(self.pending)>=16:
            return 429,{}
        self.pending[device]=(self.clock()+120,token,label,key)
        return 200,dict(id=device)

    def authenticate(self, route, raw):
        self.expire()
        req=json.loads(raw)
        device=req['id']
        if not isinstance(device,str):
            raise ValueError()
        row=self.db.execute('SELECT public,label FROM controllers WHERE id=?',(device,)).fetchone()
        if not row:
            return 401,{}
        if route=='/challenge':
            if len(self.challenges)>=128:
                return 429,{}
            nonce='PulseDeck/v8/'+secrets.token_urlsafe(32)
            self.challenges[nonce]=(self.clock()+30,device)
            return 200,dict(nonce=nonce)
        nonce=req['nonce']
        match=self.challenges.pop(nonce,None)
        if not match or match[1]!=device:
            return 401,{}
        try:
            key=serialization.load_der_public_key(row[0])
            key.verify(base64.b64decode(req['proof'],validate=True),nonce.encode(),ec.ECDSA(hashes.SHA256()))
        except (InvalidSignature,ValueError):
            return 401,{}
        return self.issue(device,row[1])

    def manage(self, req):
        self.expire()
        op=req.get('op','list')
        device=req.get('id','')
        if not isinstance(device,str):
            raise ValueError()
        if op=='approve':
            _,token,label,key=self.pending.pop(device)
            if token not in self.online or self.online[token]['device']:
                raise ValueError()
            with self.db:
                self.db.execute('INSERT INTO controllers VALUES(?,?,?)',(device,label,key))
            self.online[token].update(device=device,label=label)
        elif op=='reject':
            self.drop(self.pending[device][1])
        elif op=='revoke':
            with self.db:
                self.db.execute('DELETE FROM controllers WHERE id=?',(device,))
            for token,record in list(self.online.items()):
                if record['device']==device:
                    self.drop(token)
        elif op=='disconnect':
            for token,record in list(self.online.items()):
                if record['id']==device:
                    self.drop(token)
        elif op!='list':
            raise ValueError()
        return dict(
            trusted=[dict(id=d,label=n) for d,n in self.db.execute('SELECT id,label FROM controllers')],
            pending=[dict(id=d,label=r[2]) for d,r in self.pending.items()],
            sessions=[dict(r,age=int(self.clock()-r['last'])) for r in self.online.values()])
