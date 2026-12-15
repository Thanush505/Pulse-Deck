import base64, json, secrets, unittest
from unittest.mock import Mock, patch
from io import BytesIO
from PIL import Image
from backend import Backend
from smart import RIGHTS
from keyboard_input import keyboard
import iconpacks, appicons, windowing, workspaces


def picture(fmt='PNG'):
    out=BytesIO()
    frames=[Image.new('RGB',(12,12),color) for color in ('red','blue')]
    frames[0].save(out,fmt,save_all=fmt=='GIF',append_images=frames[1:])
    return 'data:image/'+fmt.lower()+';base64,'+base64.b64encode(out.getvalue()).decode()


class SmartTests(unittest.TestCase):
    def setUp(self):
        self.now=100
        self.b=b=Backend(':memory:',True,clock=lambda:self.now)
        self.addCleanup(b.db.close)
        self.token=b.devices.issue('abc','Phone')[1]['token']
        b.grant('abc',list(RIGHTS))
        self.h=b.history
        self.w=b.launches
        self.g=b.guard

    def post(self,feature,op='list',**params):
        return self.b.request('/smart',self.token,json.dumps(dict(feature=feature,op=op,**params)),command=secrets.token_hex(12))

    def test_new_permissions(self):
        self.assertEqual(self.b.request('/smart','bad','{}')[0],401)
        self.b.grant('abc',['keyboard'])
        self.assertEqual(self.post('clipboard')[0],403)
        self.assertEqual(self.post('keyboard','key',key='A',mods=['Ctrl'])[0],200)
        self.b.manage(dict(op='revoke',id='abc'))
        self.assertEqual(self.post('keyboard')[0],401)
        self.assertNotIn('abc',self.b.grants)

    def test_fresh_pairing(self):
        self.token=self.b.devices.issue()[1]['token']
        for feature in RIGHTS:
            self.assertEqual(self.post(feature)[0],403)

    def test_rate(self):
        for _ in range(4):
            self.assertEqual(self.post('clipboard')[0],200)
        self.assertEqual(self.post('clipboard')[0],429)
        self.now+=2
        self.assertEqual(self.post('clipboard')[0],200)

    def test_lease(self):
        self.b.mouse.send=Mock()
        self.assertEqual(self.post('mouse','hold')[0],200)
        self.now+=1
        self.post('mouse','keep')
        self.now+=1.5
        self.b.smart_tick()
        self.assertEqual(self.b.mouse.owner,self.token)
        self.now+=1
        self.b.smart_tick()
        self.b.mouse.send.assert_called_with(4)
        self.assertFalse(self.b.mouse.owner)
        self.post('mouse','hold')
        self.b.devices.drop(self.token)
        self.b.mouse.tick()
        self.assertFalse(self.b.mouse.owner)

    def test_stop(self):
        self.post('mouse','hold')
        self.b.quick('Disable input')
        self.assertFalse(self.b.mouse.owner)
        self.assertEqual(self.post('mouse','move')[0],403)
        self.b.studio_smart(dict(feature='permissions',op='resume'))
        self.assertEqual(self.post('mouse','move',x=-5,y=6)[0],200)
        self.assertEqual(self.post('mouse','move',x=600)[0],400)

    def test_scroll(self):
        self.b.mouse.send=Mock()
        self.post('mouse','scroll',x=2,y=-1)
        self.assertEqual(self.b.mouse.send.call_count,2)
        self.b.mouse.send.assert_called_with(2048,data=-120)
        self.assertEqual(self.post('mouse','scroll',x=-7)[0],400)

    def test_chords(self):
        c=Mock(demo=False)
        keyboard(c,dict(op='key',mods=['Ctrl','Shift'],key='P'))
        c.shortcut.assert_called_once_with([17,16,80])
        self.assertEqual(self.post('keyboard','key',mods=['Ctrl','Ctrl'],key='P')[0],400)
        self.assertEqual(self.post('keyboard','type',text='Hello 🌟')[0],200)
        self.assertEqual(self.post('keyboard','key',key='F13',mods=[])[0],400)

    def test_clipboard(self):
        h=self.h
        h.add(dict(text='hello world',format='rich'))
        h.add(dict(text='hello world'))
        self.assertEqual(len(h.rows()),1)
        self.assertNotIn(b'hello world',h.db.execute('select data from clip26').fetchone()[0])
        self.assertFalse(self.post('clipboard')[1]['items'])
        h.handle(dict(op='share',id=h.rows()[0]['id']),True)
        item=self.post('clipboard')[1]['items'][0]
        self.assertNotIn('format',item)
        self.assertEqual(item['text'],'hello world')
        self.assertEqual(self.post('clipboard','clear')[0],400)
        h.handle(dict(op='clear'),True)
        self.assertFalse(h.rows())

    def test_private(self):
        for s in ['123456','password=example','Bearer example','4111 1111 1111 1111']:
            with self.assertRaises(ValueError):
                self.h.add(dict(text=s))
        self.h.cfg['exclude']='Finance, Bank'
        for name in ['KeePassXC.exe','bitwarden.exe','Bank.exe','']:
            self.assertTrue(self.h.blocked(name))
        self.assertFalse(self.h.blocked('notepad.exe'))

    def test_images(self):
        img=picture()
        self.assertEqual(self.post('clipboard','send',image=img)[0],200)
        self.assertEqual(self.h.rows()[0]['image'],img)
        self.assertEqual(self.post('clipboard','send',image='not png')[0],400)

    def test_expiry(self):
        self.h.cfg['limit']=2
        self.h.add(dict(text='Pinned',pinned=True))
        self.h.add(dict(text='Old'))
        self.h.add(dict(text='Fresh'))
        self.assertEqual([r['text'] for r in self.h.rows()],['Pinned','Fresh'])
        self.h.db.execute('UPDATE clip26 SET stamp=1')
        self.h.expire()
        self.assertEqual(len(self.h.rows()),1)

    def workspace(self):
        step=dict(target='Notes',app='notepad.exe',mode='left',screen=1,delay=600,args=[],rect=[0,0,600,640],audio=-1)
        return dict(name='Notes',icon='N',color='#fedcba',parallel=False,page=1,volume=-1,steps=[step,step.copy()])

    def test_launch(self):
        key=self.w.handle(dict(op='save',value=self.workspace()),True)['id']
        self.assertEqual(self.post('workspace','save',value=self.workspace())[0],400)
        self.assertEqual(self.post('workspace','run',id='invalid')[0],400)
        r=self.post('workspace','run',id=key)[1]
        self.assertNotIn('steps',r['items'][0])
        self.assertTrue(r['busy'])
        self.assertEqual(self.b.studio_event[1],1)
        self.now+=1
        self.b.smart_tick()
        self.assertFalse(self.w.job)
        self.w.handle(dict(op='capture',id=key),True)
        self.assertIn('1 windows',self.post('workspace','restore',id=key)[1]['status'])
        self.post('workspace','run',id=key)
        self.post('workspace','cancel')
        self.assertFalse(self.w.job)

    def test_launch_failure(self):
        v=self.workspace()
        v['parallel']=True
        key=self.w.handle(dict(op='save',value=v),True)['id']
        with patch.object(self.w,'launch',side_effect=FileNotFoundError):
            self.assertIn('Step 2 unavailable',self.post('workspace','run',id=key)[1]['status'])
        v['steps'][0]['target']='../relative'
        with self.assertRaises(ValueError):
            workspaces.validate(v)

    def test_monitors(self):
        screen=[-1920,10,1920,1080]
        self.assertEqual(windowing.position(screen,'right',[]),[-960,10,960,1080])
        self.assertEqual(windowing.position(screen,'custom',[15,15,400,500]),[-1905,25,400,500])

    def enable(self,mode):
        self.g.handle(dict(op='save',settings=dict(mode=mode,device='abc',threshold=-80,delay=10,grace=15)),True,'')

    def test_network(self):
        self.enable('network')
        self.g.tick()
        self.assertTrue(self.g.armed)
        self.now+=30
        self.g.tick()
        self.assertIsNone(self.g.deadline)
        self.now+=16
        self.g.tick()
        self.assertTrue(self.g.deadline)
        self.b.request('/ping',self.token,'state')
        self.g.tick()
        self.assertIsNone(self.g.deadline)
        self.g.cancel()
        self.assertFalse(self.g.armed)

    def test_ble(self):
        self.enable('ble')
        self.g.tick()
        self.assertFalse(self.g.armed)
        self.g.sample(-60)
        self.g.sample(-100)
        self.assertEqual(self.g.rssi,-70)
        self.g.tick()
        self.assertTrue(self.g.armed)
        for step in (16,16,11):
            self.now+=step
            self.g.tick()
        self.assertEqual(self.g.label,'Lock requested')
        self.b.grant('abc',[])
        self.assertEqual(self.g.label,'Off')

    def test_icons(self):
        self.assertTrue(any(a['name']=='Notes' for a in appicons.discover(True)))
        for fmt in ['GIF','PNG']:
            rows=[dict(name='Mine',image=picture(fmt))]
            self.assertEqual(iconpacks.check(rows),rows)
            for name in ['../bad','C:\\temp']:
                with self.assertRaises(ValueError):
                    iconpacks.check([dict(name=name,image=rows[0]['image'])])
        with self.assertRaises(ValueError):
            iconpacks.check([dict(name='invalid',image='data:image/png;base64,aaaa')])


class SmartTransport(unittest.IsolatedAsyncioTestCase):
    async def test_https_only_and_replay(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from aiohttp import ClientSession, Fingerprint, web
        from deck import Service
        from desktop import tls
        with TemporaryDirectory() as folder:
            ctx,fp=tls(Path(folder),{'127.0.0.1'})
            pin=Fingerprint(bytes.fromhex(fp.replace(':','')))
            service=Service(':memory:',True)
            runner=web.AppRunner(service.app,access_log=None)
            await runner.setup()
            try:
                b=service.backend
                token=(await service.worker_call(b.devices.issue,'abc'))[1]['token']
                await service.worker_call(b.grant,'abc',['clipboard'])
                async with ClientSession() as client:
                    for secure in (False,True):
                        site=web.TCPSite(runner,'127.0.0.1',0,ssl_context=ctx if secure else None)
                        await site.start()
                        url=site.name.replace(':0',':'+str(runner.addresses[-1][1]))
                        headers={'Origin':url,'X-Deck':'1','Authorization':token,'X-Pulse-Command':secrets.token_hex(12)}
                        async def post():
                            async with client.post(url+'/smart',json=dict(feature='clipboard',op='send',text='test card'),headers=headers,ssl=pin if secure else True) as response:
                                return response.status
                        self.assertEqual(await post(),200 if secure else 403)
                        if secure:
                            self.assertEqual(await post(),409)
                        await site.stop()
                result=await service.worker_call(b.history.rows)
                self.assertEqual([x['text'] for x in result],['test card'])
            finally:
                await runner.cleanup()


class PanelTests(unittest.TestCase):
    def test_layout_round_trip(self):
        import design
        b=Backend(':memory:',True)
        self.addCleanup(b.db.close)
        d=b.design
        tile=d['tiles'][0][0]
        for style in ['fade','flat','edge','stripe']:
            tile.update(finish=style,tint='#deadbe')
            design.validate(d)
        tile.update(tint='red')
        with self.assertRaises(ValueError):
            design.validate(d)
        tile.update(tint='#123456',finish='unknown')
        with self.assertRaises(ValueError):
            design.validate(d)

    def test_single_app_privacy(self):
        b=Backend(':memory:',True)
        self.addCleanup(b.db.close)
        value=SmartTests().workspace()
        value['steps']=value['steps'][:1]
        value.update(quick=True,page=-1)
        value['steps'][0].update(target=r'C:\Local\My App.exe',mode='keep')
        manager=b.launches
        key=manager.handle(dict(op='save',value=value),True)['id']
        with patch.object(manager,'launch') as launch:
            result=manager.handle(dict(op='run',id=key,target='untrusted'),False)
            self.assertTrue(result['quick'])
            self.assertNotIn('My App.exe',json.dumps(result))
            launch.assert_called_once_with(value['steps'][0])
