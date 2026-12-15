import base64
import hashlib
import json
import unittest
from unittest.mock import patch
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import ec,utils
import updates


class UpdateTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.client=updates.Updates()
        self.base='PulseDeck-99.10'
        self.assets={self.base+'.apk':b'android',self.base+'-Setup.exe':b'windows'}
        self.hashes={name:hashlib.sha256(data).hexdigest() for name,data in self.assets.items()}
        self.assets[self.base+'-release.json']=b'manifest'
        self.info=dict(tag_name='v99.10',draft=False,prerelease=False,
                       assets=[dict(name=k,state='uploaded') for k in self.assets])

    async def fake(self,url,limit,progress=None):
        if url==updates.LATEST:
            return json.dumps(self.info).encode()
        if progress:
            progress(3,7)
        return self.assets[url.rsplit('/',1)[1]]

    async def test_downloads_and_tampering(self):
        with patch('updates.fetch',self.fake),patch('updates.verify',return_value=self.hashes):
            self.assertEqual((await self.client.check())['version'],'99.10')
            for target,content in [('windows',b'windows'),('android',b'android')]:
                name,raw=await self.client.download('99.10',target)
                self.assertEqual(raw,content)
                self.assets[name]+=b'!'
                with self.assertRaises(ValueError):
                    await self.client.download('99.10',target)
            with self.assertRaises(ValueError):
                await self.client.download('2.1','android')

    async def test_download_branch(self):
        self.info.update(assets=[],body='Release notes')
        with patch('updates.fetch',self.fake),patch('updates.verify',return_value=self.hashes):
            status=await self.client.check()
            self.assertEqual(status['notes'],'Release notes')
            self.assertEqual(self.client.release[1],'https://raw.githubusercontent.com/Thanush505/Pulse-Deck/refs/heads/downloads/v99.10/')
            self.assertEqual((await self.client.download('99.10','android'))[1],b'android')
            self.assertEqual(self.client.progress,dict(received=3,total=7))

    async def test_no_release_and_cooldown(self):
        with patch('updates.fetch',return_value=None) as read:
            for _ in range(3):
                self.assertNotIn('version',await self.client.check())
            self.assertEqual(read.await_count,1)
            self.client.checked-=updates.INTERVAL+1
            await self.client.check()
            self.assertEqual(read.await_count,2)

    async def test_reject_incomplete(self):
        with patch('updates.fetch',self.fake):
            for change in [dict(draft=True),dict(prerelease=True),dict(assets=[]),dict(tag_name='v99.10-rc1'),dict(tag_name='v99.1/other'),dict(tag_name='v1.9'),{}]:
                with patch.dict(self.info,change):
                    self.assertNotIn('version',await updates.Updates().check())

    async def test_offline(self):
        with patch('updates.fetch',side_effect=TimeoutError):
            self.assertNotIn('version',await self.client.check())
            self.assertIsNone(self.client.release)

    async def test_urls(self):
        for url in ['http://github.com/file','https://github.com.example.org/x']:
            with self.assertRaises(ValueError):
                await updates.fetch(url,1024)

    def test_versions(self):
        self.assertGreater(updates.number('2.10'),updates.number('2.9.9'))
        self.assertEqual(updates.number('2.4'),updates.number('2.4.0'))
        self.assertLess(updates.number('2.4'),updates.number('2.4.1'))

    def test_real_signature(self):
        key=ec.generate_private_key(ec.SECP256R1())
        public=base64.b64encode(key.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo))
        payload=json.dumps(dict(product='Pulse Deck',version='99.10',files=self.hashes))
        sig=key.sign(payload.encode(),ec.ECDSA(hashes.SHA256()))
        raw=b''.join(n.to_bytes(32,'big') for n in utils.decode_dss_signature(sig))
        doc=dict(payload=payload,signature=base64.b64encode(raw).decode())
        self.assertEqual(updates.verify(json.dumps(doc),'99.10',public),self.hashes)
        with self.assertRaises(ValueError):
            updates.verify(json.dumps(doc),'99.11',public)
        from cryptography.exceptions import InvalidSignature
        with self.assertRaises(InvalidSignature):
            updates.verify(json.dumps(dict(doc,payload=payload+' ')),'99.10',public)


class InPlaceTests(unittest.IsolatedAsyncioTestCase):
    def test_rollback(self):
        from pathlib import Path
        import tempfile, os, inplace
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'desk.py').write_bytes(b'old')
            (root/'pulse.sqlite3').write_bytes(b'private')
            replace=os.replace
            def locked(a,b):
                if b.name=='locked.py':
                    raise PermissionError()
                replace(a,b)
            with patch('inplace.os.replace',locked),self.assertRaises(PermissionError):
                inplace.apply(root,{'desk.py':b'new','new.py':b'added','locked.py':b''},root/'backup')
            self.assertEqual((root/'desk.py').read_bytes(),b'old')
            self.assertFalse((root/'new.py').exists())
            self.assertEqual((root/'pulse.sqlite3').read_bytes(),b'private')

    def test_paths_and_digest(self):
        import inplace, zipfile, io
        for name in ['../bad','C:/bad','runtime/python.exe','plugins/../../other','con.txt','/abs','desk.PY',None]:
            buf=io.BytesIO()
            with zipfile.ZipFile(buf,'w') as archive:
                for n in ['desk.py','studio.html','studio.py','deck.py','updates.py','inplace.py']:
                    archive.writestr(n,'')
                if name:
                    archive.writestr(name,'')
            raw=buf.getvalue()
            digest=hashlib.sha256(raw).hexdigest()
            with self.assertRaises(ValueError):
                inplace.check(raw+b'!',digest)
            if name:
                with self.assertRaises(ValueError):
                    inplace.check(raw,digest)
            else:
                self.assertEqual(len(inplace.check(raw,digest)),6)

    async def test_install_protocol(self):
        import studio
        from unittest.mock import Mock, AsyncMock
        from types import SimpleNamespace
        server=object.__new__(studio.Studio)
        server.origin='http://localhost'
        server.secret='secret'
        server.installing=False
        server.restart=Mock()
        server.service=SimpleNamespace(backend=SimpleNamespace(hybrid=True),mode='Auto USB + Wi-Fi')
        name='PulseDeck-99.10-Windows.zip'
        server.updates=updates.Updates()
        raw=b'zip bytes'
        digest=hashlib.sha256(raw).hexdigest()
        server.updates.release=('99.10','https://github.com/',{name:digest})
        req=SimpleNamespace(headers={'Origin':server.origin,'Authorization':server.secret},
                            host='localhost',json=AsyncMock(return_value={'install':'99.10'}))
        with patch('updates.fetch',new=AsyncMock(return_value=raw)),patch('inplace.handoff') as handoff:
            response=await server.edit(req)
            self.assertEqual(response.status,200)
            self.assertEqual(json.loads(response.body),{'restarting':True})
            self.assertNotIn('Content-Disposition',response.headers)
            self.assertEqual((await server.edit(req)).status,409)
            handoff.assert_called_once_with(raw,digest,'99.10','hybrid')
            server.installing=False
            server.updates.release[2][name]='0'*64
            self.assertEqual((await server.edit(req)).status,400)
            self.assertFalse(server.installing)
            self.assertEqual(handoff.call_count,1)
