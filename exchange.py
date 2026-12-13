"""Short-lived text controls for one approved Android session."""
import ctypes
import json


def type_text(text):
    # Unicode key events leave the user's clipboard untouched.
    from ctypes import wintypes as w
    class Keyboard(ctypes.Structure):
        _fields_=[('vk',w.WORD),('scan',w.WORD),('flags',w.DWORD),('time',w.DWORD),('info',ctypes.c_size_t)]
    class Mouse(ctypes.Structure):
        _fields_=[('x',w.LONG),('y',w.LONG),('data',w.DWORD),('flags',w.DWORD),('time',w.DWORD),('info',ctypes.c_size_t)]
    class Payload(ctypes.Union):
        _fields_=[('key',Keyboard),('mouse',Mouse)]
    class Input(ctypes.Structure):
        _fields_=[('kind',w.DWORD),('payload',Payload)]
    raw=text.encode('utf-16-le')
    events=(Input*len(raw))()
    for i in range(0,len(raw),2):
        unit=int.from_bytes(raw[i:i+2],'little')
        for up in (0,1):
            events[i+up]=Input(1,Payload(key=Keyboard(0,unit,4+2*up,0,0)))
    if ctypes.windll.user32.SendInput(len(events),events,ctypes.sizeof(Input))!=len(events):
        raise ValueError()


def checked(text,typing=False):
    if not isinstance(text,str) or not text or len(text.encode('utf-8'))>1800:
        raise ValueError()
    if any(not c.isprintable() and (typing or c not in '\n\r\t') for c in text):
        raise ValueError()
    return text


class TextSession:
    def __init__(self,clock,demo):
        self.clock=clock
        self.demo=demo
        self.mock=''
        self.clear()

    def clear(self):
        self.owner=''
        self.until=0
        self.shared=''

    def expire(self,online):
        if self.owner and (self.clock()>=self.until or not any(v['id']==self.owner and v['device'] for v in online.values())):
            self.clear()

    def manage(self,online,req):
        self.expire(online)
        op=req['op']
        target=req['id']
        if op=='allowText':
            if not any(v['id']==target and v['device'] for v in online.values()):
                raise ValueError()
            self.clear()
            self.owner=target
            self.until=self.clock()+600
        elif op=='stopText':
            self.clear()
        elif op=='shareText' and self.owner and self.owner==target:
            self.shared=checked(req['text'])
        else:
            raise ValueError()

    def handle(self,live,body):
        if not live['device'] or self.owner!=live['id'] or self.clock()>=self.until:
            return 403,{}
        req=json.loads(body)
        if not isinstance(req,dict):
            raise ValueError()
        if req=={'op':'receive'}:
            text,self.shared=self.shared,''
            return 200,dict(text=text)
        if set(req)!={'op','text'} or req['op'] not in ('type','copy'):
            raise ValueError()
        typing=req['op']=='type'
        text=checked(req['text'],typing)
        if self.demo:
            if not typing:
                self.mock=text
        elif typing:
            type_text(text)
        else:
            try:
                import pyperclip
                pyperclip.copy(text)
            except Exception as e:
                raise ValueError() from e
        return 200,dict(ok=True)
