"""A held drag is leased to one live controller and expires without keepalives."""
import ctypes


class Mouse:
    def __init__(self,b):
        self.b=b
        self.owner=''
        self.until=0

    def send(self,flag,x=0,y=0,data=0):
        if not self.b.controls.demo:
            ctypes.windll.user32.mouse_event(flag,x,y,data,0)

    def release(self):
        if self.owner:
            self.send(4)
            self.owner=''

    def tick(self):
        if self.owner and (self.b.clock()>=self.until or self.owner not in self.b.devices.online):
            self.release()

    def handle(self,r,token):
        self.tick()
        if self.owner and self.owner!=token:
            raise ValueError()
        op=r['op']
        x,y=r.get('x',0),r.get('y',0)
        if any(type(n)!=int or abs(n)>500 for n in (x,y)):
            raise ValueError()
        if op=='hold':
            if not self.owner:
                self.send(2)
                self.owner=token
        elif op=='up':
            self.release()
        elif op=='keep':
            if not self.owner:
                raise ValueError()
        elif op=='middle':
            self.send(32|64)
        elif op=='scroll' and max(abs(x),abs(y))<=6:
            if x:
                self.send(4096,data=x*120)
            if y:
                self.send(2048,data=y*120)
        elif op in ('left','right','move'):
            self.b.controls.pointer([op,x,y])
        else:
            raise ValueError()
        self.until=self.b.clock()+2
        return dict(ok=True)
