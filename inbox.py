"""One pending document per PC, available only in local Studio."""
import base64
import hashlib
import json
import re

MAX_FILE=2*1024*1024

class Inbox:
    def __init__(self,clock):
        self.clock=clock
        self.clear()

    def clear(self):
        self.owner=''
        self.until=0
        self.info={}
        self.content=''

    def expire(self,online):
        if self.owner and (self.clock()>=self.until or not any(
                v['device'] and v['id']==self.owner for v in online.values())):
            self.clear()

    def ready(self,online,token):
        self.expire(online)
        live=online.get(token)
        return bool(live and live['device'] and live['id']==self.owner and not self.info)

    def manage(self,online,req):
        self.expire(online)
        target=req.get('id')
        if req['op']=='allowFile' and not self.owner and any(
                v['device'] and v['id']==target for v in online.values()):
            self.owner=target
            self.until=self.clock()+300
        elif req['op']=='stopFile' and self.owner and target==self.owner:
            self.clear()
        else:
            raise ValueError()

    def status(self,online):
        self.expire(online)
        return dict(owner=self.owner,seconds=max(0,int(self.until-self.clock())),file=self.info.copy())

    def download(self,online,digest):
        self.expire(online)
        if not self.info or self.info['sha256']!=digest:
            raise ValueError()
        return dict(content=self.content,**self.info)

    def receive(self,online,token,body):
        if not self.ready(online,token):
            return 403,{}
        req=json.loads(body)
        if not isinstance(req,dict) or set(req)!={'name','content','sha256'} or not all(isinstance(x,str) for x in req.values()):
            raise ValueError()
        name=req['name']
        if not re.fullmatch(r'[A-Za-z0-9_-][A-Za-z0-9 _-]{0,75}\.(?:txt|pdf|png|jpe?g)',name,re.I):
            raise ValueError()
        raw=base64.b64decode(req['content'],validate=True)
        digest=hashlib.sha256(raw).hexdigest()
        if not 0<len(raw)<=MAX_FILE or digest!=req['sha256']:
            raise ValueError()
        ext=name.rsplit('.',1)[1].lower()
        if ext=='txt':
            if '\0' in raw.decode('utf-8'):
                raise ValueError()
        elif not raw.startswith({'png':b'\x89PNG\r\n\x1a\n','jpg':b'\xff\xd8\xff','jpeg':b'\xff\xd8\xff','pdf':b'%PDF-'}[ext]):
            raise ValueError()
        self.content=req['content']
        self.info=dict(name='Pulse-'+name,size=len(raw),sha256=digest)
        self.until=self.clock()+300
        return 200,dict(sha256=digest)
