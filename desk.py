"""Shared PC countdown and local release notices."""
import base64
import json
import math
import re
from pathlib import Path

VERSION='2.5.2'
PUBLIC='MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEkdAKKnDXpagaXsrjQ0j+5L6fD4GBYG58aBjhpg6sKHJ6Zo+xN8FUHoCSRSVYnS4uiIojR+YUJjRU8UWhbz1ILw=='


class Countdown:
    def __init__(self,clock):
        self.clock=clock
        self.duration=300
        self.left=300
        self.end=None

    def state(self):
        if self.end is not None:
            self.left=max(0,self.end-self.clock())
            if not self.left:
                self.end=None
        return dict(seconds=math.ceil(self.left),duration=self.duration,running=self.end is not None)

    def change(self,op):
        self.state()
        if re.fullmatch(r'start=[1-9][0-9]{0,4}',op) and int(op[6:])<=86400:
            self.duration=self.left=int(op[6:])
            self.end=self.clock()+self.left
        elif op=='pause' and self.end is not None:
            self.end=None
        elif op=='resume' and self.end is None and self.left:
            self.end=self.clock()+self.left
        elif op=='reset':
            self.end=None
            self.left=self.duration
        else:
            raise ValueError()


def newest(folder,current=VERSION,public=PUBLIC):
    """Only inspect explicitly named, small Pulse Deck manifests."""
    from cryptography.hazmat.primitives import hashes,serialization
    from cryptography.hazmat.primitives.asymmetric import ec,utils
    key=serialization.load_der_public_key(base64.b64decode(public))
    def number(version):
        return tuple(map(int,version.split('.')))
    result=current
    try:
        for path in folder.glob('PulseDeck-*-release.json'):
            try:
                if path.is_symlink() or not path.is_file() or path.stat().st_size>32000:
                    continue
                with path.open('rb') as stream:
                    data=json.loads(stream.read(32001))
                raw=base64.b64decode(data['signature'],validate=True)
                if len(raw)!=64:
                    continue
                sig=utils.encode_dss_signature(int.from_bytes(raw[:32],'big'),int.from_bytes(raw[32:],'big'))
                key.verify(sig,data['payload'].encode(),ec.ECDSA(hashes.SHA256()))
                info=json.loads(data['payload'])
                version=info['version']
                if (info['product']=='Pulse Deck' and re.fullmatch(r'\d{1,4}\.\d{1,4}(?:\.\d{1,4})?',version)
                        and number(version)>number(result)):
                    result=version
            except Exception:
                continue
    except OSError:
        pass
    return result if result!=current else ''


def local_update():
    return newest(Path.home()/'Downloads')
