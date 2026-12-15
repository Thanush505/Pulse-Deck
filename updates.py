"""Checks for a complete, signed GitHub release without blocking PC actions."""
import asyncio
import base64
import hashlib
import json
import re
import time
from urllib.parse import urljoin, urlsplit
from urllib.request import getproxies, proxy_bypass

import aiohttp
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, utils
from desk import VERSION, PUBLIC

REPO = 'Thanush505/Pulse-Deck'
LATEST = f'https://api.github.com/repos/{REPO}/releases/latest'
INTERVAL = 6 * 3600
HOSTS = {'api.github.com','github.com','release-assets.githubusercontent.com','objects.githubusercontent.com','raw.githubusercontent.com'}


def number(version):
    if not re.fullmatch(r'[0-9]{1,4}\.[0-9]{1,4}(?:\.[0-9]{1,4})?', version):
        raise ValueError()
    return (*map(int,version.split('.')),0)[:3]


def verify(data,version,public=PUBLIC):
    doc=json.loads(data)
    payload=doc['payload'].encode()
    raw=base64.b64decode(doc['signature'],validate=True)
    if len(raw)!=64:
        raise ValueError()
    signature=utils.encode_dss_signature(int.from_bytes(raw[:32],'big'),int.from_bytes(raw[32:],'big'))
    key=serialization.load_der_public_key(base64.b64decode(public))
    key.verify(signature,payload,ec.ECDSA(hashes.SHA256()))
    info=json.loads(payload)
    if info['product']!='Pulse Deck' or info['version']!=version:
        raise ValueError()
    for suffix in ('.apk','-Setup.exe'):
        if not re.fullmatch('[0-9a-f]{64}',info['files']['PulseDeck-'+version+suffix]):
            raise ValueError()
    return info['files']


async def fetch(url,limit,progress=None):
    timeout=aiohttp.ClientTimeout(total=90 if limit>1000000 else 12)
    async with aiohttp.ClientSession(timeout=timeout,headers={'User-Agent':'PulseDeck/'+VERSION}) as session:
        for _ in range(4):
            parsed=urlsplit(url)
            if parsed.scheme!='https' or parsed.netloc not in HOSTS:
                raise ValueError()
            proxy=None if proxy_bypass(parsed.hostname) else getproxies().get('https')
            async with session.get(url,allow_redirects=False,proxy=proxy) as r:
                if r.status in (301,302,303,307,308):
                    url=urljoin(url,r.headers['Location'])
                    continue
                if r.status==404 and url==LATEST:
                    return None
                r.raise_for_status()
                result=bytearray()
                async for chunk in r.content.iter_chunked(65536):
                    if len(result)+len(chunk)>limit:
                        raise ValueError()
                    result.extend(chunk)
                    if progress:
                        progress(len(result),r.content_length or 0)
                return bytes(result)
    raise ValueError()


class Updates:
    def __init__(self):
        self.lock=asyncio.Lock()
        self.status={'message':'Waiting for the first check.'}
        self.release=None
        self.checked=None
        self.downloading=False
        self.progress={}

    def report(self,received,total):
        self.progress=dict(received=received,total=total)

    async def check(self,force=False):
        async with self.lock:
            if not force and self.checked is not None and time.monotonic()-self.checked < INTERVAL:
                return self.status
            try:
                self.status=await self.latest()
            except Exception:
                self.release=None
                self.status={'message':'Could not verify a complete GitHub release. Check your connection or try again later.'}
                self.checked=None
            else:
                self.checked=time.monotonic()
            return self.status

    async def latest(self):
        self.release=None
        raw=await fetch(LATEST,512000)
        if raw is None:
            return {'message':'No public stable release found.'}
        doc=json.loads(raw)
        if doc['draft'] or doc['prerelease']:
            raise ValueError()
        tag=doc['tag_name']
        version=tag.removeprefix('v')
        metadata=dict(latest=version,notes=str(doc.get('body') or ''))
        if number(version)<=number(VERSION):
            return dict(metadata,message='No newer stable version. Installed '+VERSION+'.')
        names={a['name'] for a in doc['assets'] if a.get('state')=='uploaded'}
        base='PulseDeck-'+version
        if all(base+s in names for s in ('-release.json','.apk','-Setup.exe')):
            url=f'https://github.com/{REPO}/releases/download/{tag}/'
        else:
            url=f'https://raw.githubusercontent.com/{REPO}/refs/heads/downloads/v{version}/'
        files=verify(await fetch(url+base+'-release.json',32000),version)
        self.release=(version,url,files)
        metadata['inplace']=base+'-Windows.zip' in files
        return dict(metadata,version=version,message='Verified release '+version+' is available for Windows and Android.')

    async def download(self,version,target):
        if self.downloading or not self.release or version!=self.release[0]:
            raise ValueError()
        _,url,files=self.release
        name='PulseDeck-'+version+{'windows':'-Setup.exe','android':'.apk','inplace':'-Windows.zip'}[target]
        if name not in files:
            raise ValueError('No signed application update for this version.')
        self.downloading=True
        try:
            self.report(0,0)
            raw=await fetch(url+name,200000000 if target=='windows' else 32000000,self.report)
            if not raw or hashlib.sha256(raw).hexdigest()!=files[name]:
                raise ValueError()
            return name,raw
        finally:
            self.downloading=False

    async def monitor(self,icon):
        notified=''
        while True:
            status=await self.check()
            version=status.get('version')
            if version and version!=notified:
                try:
                    icon.notify('Open Studio → Check for Updates to update both devices.', 'Pulse Deck '+version+' available')
                    notified=version
                except Exception:
                    pass
            await asyncio.sleep(600)
