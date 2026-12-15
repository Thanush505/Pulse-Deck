"""Local encrypted history. Only explicitly published entries reach approved phones."""
import base64, ctypes as c, hashlib, io, json, re, time
from ctypes import wintypes as w
from PIL import Image
from cryptography.fernet import Fernet
import design

BLOCKED={'keepass','bitwarden','1password','lastpass','dashlane','protonpass','enpass','keeper','authenticator','nordpass','roboform','password'}
PRIVATE=re.compile(r'(?i)(?:password|passcode|secret|bearer\s|private key|api[_ -]?key|access[_ -]?token|^ *[0-9]{4,8} *$|(?:\d[ -]?){13,19}|\b(?:sk-|ghp_|github_pat_|AKIA)[\w-]{12,})')


class Blob(c.Structure):
    _fields_=[('size',w.DWORD),('ptr',c.c_void_p)]


def dpapi(data,encrypt):
    raw=c.create_string_buffer(data)
    source=Blob(len(data),c.addressof(raw))
    out=Blob()
    api=c.windll.crypt32
    fn=api.CryptProtectData if encrypt else api.CryptUnprotectData
    if not fn(c.byref(source),None,None,None,None,1,c.byref(out)):
        raise ValueError()
    try:
        return c.string_at(out.ptr,out.size)
    finally:
        c.windll.kernel32.LocalFree(c.c_void_p(out.ptr))


def clipboard(value=None):
    u,k=c.windll.user32,c.windll.kernel32
    u.GetClipboardData.restype=u.SetClipboardData.restype=k.GlobalLock.restype=k.GlobalAlloc.restype=c.c_void_p
    k.GlobalSize.restype=c.c_size_t
    html=u.RegisterClipboardFormatW('HTML Format')
    u.GetDesktopWindow.restype=c.c_void_p
    if not u.OpenClipboard(c.c_void_p(u.GetDesktopWindow()) if value else None):
        raise ValueError()
    def read(fmt):
        h=c.c_void_p(u.GetClipboardData(fmt))
        if not h or not 0<k.GlobalSize(h)<=4000000:
            return b''
        ptr=k.GlobalLock(h)
        if not ptr:
            return b''
        try:
            return c.string_at(ptr,k.GlobalSize(h))
        finally:
            k.GlobalUnlock(h)
    def write(fmt,raw):
        h=c.c_void_p(k.GlobalAlloc(0x42,len(raw)))
        ptr=k.GlobalLock(h)
        if not ptr:
            k.GlobalFree(h)
            raise ValueError()
        c.memmove(ptr,raw,len(raw))
        k.GlobalUnlock(h)
        if not u.SetClipboardData(fmt,h):
            k.GlobalFree(h)
            raise ValueError()
    try:
        if value:
            if not u.EmptyClipboard():
                raise ValueError()
            if value['image']:
                pic=Image.open(io.BytesIO(base64.b64decode(value['image'].split(',')[1])))
                buf=io.BytesIO()
                pic.convert('RGB').save(buf,'BMP')
                write(8,buf.getvalue()[14:])
            else:
                write(13,(value['text']+'\0').encode('utf-16le'))
                if value.get('format'):
                    write(html,value['format'].encode()+b'\0')
            return
        if any(u.IsClipboardFormatAvailable(u.RegisterClipboardFormatW(n)) for n in
               ('ExcludeClipboardContentFromMonitorProcessing','Clipboard Viewer Ignore','CanIncludeInClipboardHistory','CanUploadToCloudClipboard')):
            return
        text=read(13).decode('utf-16le',errors='ignore').split('\0')[0]
        if text:
            rich=read(html).split(b'\0')[0].decode(errors='ignore')
            return dict(text=text,format=rich if len(rich)<64000 else '')
        dib=read(8)
        if dib:
            with Image.open(io.BytesIO(dib),formats=['DIB']) as pic:
                if pic.width*pic.height>4000000:
                    return
                pic.thumbnail((240,240))
                buf=io.BytesIO()
                pic.save(buf,'PNG')
                return dict(image='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode())
    finally:
        u.CloseClipboard()


class History:
    def __init__(self,b):
        self.b=b
        self.db=b.db
        self.demo_key=Fernet(Fernet.generate_key()) if b.controls.demo else None
        self.last=None
        self.shared=set()
        self.cfg=b.smart_setting('history',dict(enabled=False,limit=40,hours=24,exclude=''))
        with self.db:
            self.db.execute('CREATE TABLE IF NOT EXISTS clip26(id INTEGER PRIMARY KEY AUTOINCREMENT, stamp INTEGER, pinned INTEGER, data BLOB)')
        self.next=0

    def blocked(self,app):
        return not app or any(k and k in app.lower() for k in BLOCKED|{v.strip().lower() for v in self.cfg['exclude'].split(',')})

    def rows(self):
        rows=[]
        for key,stamp,pinned,data in self.db.execute('SELECT * FROM clip26 ORDER BY pinned DESC,stamp DESC,id DESC'):
            try:
                item=json.loads(self.demo_key.decrypt(data) if self.demo_key else dpapi(data,False))
                rows.append(dict(item,id=key,stamp=stamp,pinned=bool(pinned),shared=key in self.shared))
            except Exception:
                continue
        return rows

    def add(self,r):
        text=r.get('text','')
        image=r.get('image','')
        rich=r.get('format','')
        if not all(isinstance(x,str) for x in (text,image,rich)) or len(text)>16000 or len(rich)>64000 or PRIVATE.search(text+' '+rich) or PRIVATE.search(text.strip()):
            raise ValueError()
        if image:
            if text or rich or not image.startswith('data:image/png;base64,'):
                raise ValueError()
            design.image(image,False)
        elif not text.strip():
            raise ValueError()
        category=r.get('category','')
        if not isinstance(category,str) or len(category)>32:
            raise ValueError()
        kind='Image' if image else 'Formatted' if rich else 'Link' if text.startswith(('http://','https://')) else 'Code' if re.search(r'[\n{};]|^def ',text) else 'Text'
        item=dict(text=text,image=image,format=rich,category=category,kind=kind,favorite=bool(r.get('favorite')))
        rows=self.rows()
        match=next((x for x in rows if x['id']==r.get('id')),None)
        if 'id' in r and not match:
            raise ValueError()
        duplicate=next((x for x in rows if x['text']==text and x['image']==image and x!=match),None)
        if duplicate:
            if match:
                raise ValueError()
            return item
        if not match and sum(x['pinned'] for x in rows)>=self.cfg['limit']:
            raise ValueError()
        sealed=json.dumps(item).encode()
        data=self.demo_key.encrypt(sealed) if self.demo_key else dpapi(sealed,True)
        with self.db:
            if match:
                self.shared.discard(match['id'])
                self.db.execute('DELETE FROM clip26 WHERE id=?',(match['id'],))
            self.db.execute('INSERT INTO clip26(stamp,pinned,data) VALUES(?,?,?)',(int(time.time()),int(bool(r.get('pinned'))),data))
        self.expire()
        return item

    def expire(self):
        with self.db:
            self.db.execute('DELETE FROM clip26 WHERE pinned=0 AND stamp<?',(time.time()-self.cfg['hours']*3600,))
            self.db.execute('DELETE FROM clip26 WHERE id IN (SELECT id FROM clip26 ORDER BY pinned DESC,stamp DESC,id DESC LIMIT -1 OFFSET ?)',(self.cfg['limit'],))

    def tick(self):
        if time.time()>=self.next:
            self.expire()
            self.next=time.time()+60
        if self.demo_key or not self.cfg['enabled']:
            return
        u=c.windll.user32
        n=u.GetClipboardSequenceNumber()
        if self.last==n:
            return
        first=self.last is None
        self.last=n
        if first or self.blocked(self.b.monitor.foreground()):
            return
        import psutil
        u.GetClipboardOwner.restype=c.c_void_p
        pid=w.DWORD()
        owner=u.GetClipboardOwner()
        if not owner:
            return
        u.GetWindowThreadProcessId(w.HWND(owner),c.byref(pid))
        if not pid.value or self.blocked(psutil.Process(pid.value).name()):
            return
        item=clipboard()
        if item and u.GetClipboardSequenceNumber()==n:
            self.add(item)

    def handle(self,r,local):
        op=r.get('op','list')
        self.expire()
        if not local and op not in ('list','send'):
            raise ValueError()
        if op=='settings':
            cfg=r['settings']
            if type(cfg['limit'])!=int or not 1<=cfg['limit']<=100 or type(cfg['hours'])!=int or not 1<=cfg['hours']<=8760 or type(cfg['enabled'])!=bool or not isinstance(cfg['exclude'],str) or len(cfg['exclude'])>500:
                raise ValueError()
            if cfg['limit']<sum(x['pinned'] for x in self.rows()):
                raise ValueError()
            self.b.smart_save('history',cfg)
            self.cfg=cfg
            self.last=None
            self.expire()
        elif op in ('add','send'):
            item=self.add(r if local else dict(text=r.get('text',''),image=r.get('image',''),category='Android'))
            if op=='send' and not self.demo_key:
                clipboard(item)
        elif op in ('clear','delete'):
            with self.db:
                if op=='clear':
                    self.shared.clear()
                    self.db.execute('DELETE FROM clip26')
                else:
                    self.shared.difference_update(r['ids'])
                    self.db.executemany('DELETE FROM clip26 WHERE id=?',[(int(key),) for key in r['ids']])
        elif op in ('copy','share'):
            item=next(x for x in self.rows() if x['id']==r['id'])
            if op=='share':
                self.shared.symmetric_difference_update({item['id']})
            elif not self.demo_key:
                clipboard(item)
        elif op!='list':
            raise ValueError()
        rows=self.rows()
        if not local:
            rows=[{k:x[k] for k in ('text','image','category','kind','favorite','pinned')} for x in rows if x['shared']][:10]
            while len(json.dumps(rows).encode())>3900000:
                rows.pop()
        return dict(items=rows,settings=self.cfg if local else {})
