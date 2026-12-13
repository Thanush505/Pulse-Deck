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
