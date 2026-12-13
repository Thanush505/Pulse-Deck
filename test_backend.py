from aiohttp.test_utils import TestClient, TestServer
from unittest.mock import patch
from extensions import chord, Packs
import json
import tempfile

import unittest
from pathlib import Path
from backend import Backend
from deck import Service


class BackendTests(unittest.TestCase):
    def grant_file(self):
        import hashlib,base64
        token=self.b.devices.issue('unit','Test Android')[1]['token']
        sid=self.b.devices.online[token]['id']
        raw='Notes ✓'.encode()
        req=dict(name='Notes.txt',sha256=hashlib.sha256(raw).hexdigest(),content=base64.b64encode(raw).decode())
        self.b.manage(dict(op='allowFile',id=sid))
        return token,sid,req

    def test_inbox_one_file(self):
        token,sid,req=self.grant_file()
        send=lambda key:self.b.request('/upload',token,json.dumps(req),command=key)[0]
        self.assertEqual(send(''),400)
        self.assertEqual(send('a'*16),200)
        self.assertEqual(send('a'*16),409)
        self.assertEqual(send('b'*16),403)
        status=self.b.manage({})['inbox']
        self.assertNotIn('content',status['file'])
        self.assertEqual(self.b.tools({'download':req['sha256']})['content'],req['content'])
        self.b.manage(dict(op='stopFile',id=sid))
        with self.assertRaises(ValueError):
            self.b.tools({'download':req['sha256']})
        self.assertFalse(self.b.inbox.content)

    def test_inbox_limits(self):
        import hashlib,base64
        token,sid,req=self.grant_file()
        raw=b'A'*(2*1024*1024+1)
        changes=[dict(name='../other.txt'),dict(name='a.exe'),dict(name='x.pdf'),dict(content='!'),
                 dict(sha256='wrong'),dict(content=base64.b64encode(raw).decode(),sha256=hashlib.sha256(raw).hexdigest())]
        for i,change in enumerate(changes):
            self.assertEqual(self.b.request('/upload',token,json.dumps(dict(req,**change)),command=f'{i:016x}')[0],400)
        self.assertFalse(self.b.inbox.content)

    def test_inbox_ownership(self):
        token,sid,req=self.grant_file()
        other=self.b.devices.issue('other','Other')[1]['token']
        for peer in [self.token,other]:
            self.assertEqual(self.b.request('/upload',peer,json.dumps(req),command='a'*16)[0],403)
            with self.assertRaises(ValueError):
                self.b.manage(dict(op='allowFile',id=self.b.devices.online[peer]['id']))
        self.assertEqual(self.b.request('/upload',token,json.dumps(req),command='a'*16)[0],200)
        self.b.manage(dict(op='disconnect',id=sid))
        self.assertFalse(self.b.inbox.content)

    def test_inbox_expiry(self):
        token,sid,req=self.grant_file()
        self.now=301
        self.assertEqual(self.b.request('/upload',token,json.dumps(req),command='a'*16)[0],403)
        self.b.manage(dict(op='allowFile',id=sid))
        self.assertEqual(self.b.request('/upload',token,json.dumps(req),command='b'*16)[0],200)
        self.now=602
        self.b.tick()
        self.assertFalse(self.b.inbox.content)
        self.b.manage(dict(op='allowFile',id=sid))
        self.b.quick('Disable input')
        self.assertFalse(self.b.inbox.owner)

    def test_alert_keys(self):
        for n in range(7):
            self.b.tools(dict(alert='Repeat'))
        data=self.b.request('/run',self.token,'state')[1]
        self.assertEqual(len(set(data['alertIds'])),5)
        self.assertEqual(len(data['alerts']),len(data['alertIds']))
        self.b.tools(dict(alert=''))
        self.assertEqual(self.b.request('/run',self.token,'state')[1]['alertIds'],[])

    def test_library_persistence(self):
        import base64,io
        from PIL import Image
        raw=io.BytesIO()
        Image.new('RGB',(12,12),'blue').save(raw,'PNG')
        picture='data:image/png;base64,'+base64.b64encode(raw.getvalue()).decode()
        item=dict(name='My logo',glyph='',picture=picture)
        before=self.b.snapshot()
        self.assertEqual(self.b.tools(dict(icons=dict(op='add',**item)))['entries'],[item])
        restart=Backend(self.path,True)
        self.addCleanup(restart.db.close)
        self.assertEqual(restart.tools(dict(icons=dict(op='list')))['entries'],[item])
        self.assertEqual(restart.tools(dict(icons=dict(op='remove',name='My logo')))['entries'],[])
        self.assertEqual(before,self.b.snapshot())

    def test_library_validation(self):
        add=dict(op='add',name='Star',glyph='✦',picture='')
        self.b.icons(add)
        for change in [dict(name='star'),dict(name=''),dict(name='other',glyph=''),dict(name='bad',glyph='',picture='data:text/plain;base64,QQ=='),dict(name='long',glyph='1234567'),dict(name='test',op='other')]:
            with self.assertRaises(ValueError):
                self.b.icons(dict(add,**change))
        for n in range(47):
            self.b.icons(dict(add,name=str(n)))
        with self.assertRaises(ValueError):
            self.b.icons(dict(add,name='overflow'))
        self.assertEqual(len(self.b.icons(dict(op='list'))['entries']),48)

    def test_command_desk_template(self):
        payload=json.loads(Path(__file__).with_name('Command-Desk.json').read_text())
        payload['revision']=self.b.snapshot()['revision']
        self.assertEqual(self.b.edit(payload)[0],200)
        page=self.b.snapshot()
        self.assertEqual(page['layouts'][0][:3],['Previous desktop','Task view','Next desktop'])
        self.assertEqual([t['kind'] for t in page['design']['tiles'][0][-3:]],['CPU','RAM','Master dial'])
        self.assertNotIn('Close desktop',page['layouts'][0])

    def test_guard_focus_shift(self):
        packs=Packs(extra={'Review':['Copy',100,dict(app='notepad.exe',yes='Save',no='Find')]},
            rules={'Review':dict(app='notepad.exe',repeat=1,otherwise='Undo',guard=True)})
        c=self.b.controls
        with patch.object(c,'execute') as send,patch('controls.time.sleep'),patch.object(c,'foreground',side_effect=['notepad.exe','notepad.exe','chrome.exe']):
            with self.assertRaisesRegex(ValueError,'Workflow stopped'):
                c.run('Review',packs)
            send.assert_called_once_with('Copy')
        with patch.object(c,'execute') as send,patch.object(c,'foreground',return_value='chrome.exe'):
            c.run('Review',packs)
            send.assert_called_once_with('Undo')

    def test_guard_schema(self):
        for app,flag in [('',True),('notepad.exe',1),('notepad.exe','yes'),('notepad.exe',None)]:
            with self.assertRaises(ValueError):
                Packs(extra={'Review':['Save']},rules={'Review':dict(app=app,repeat=1,otherwise='',guard=flag)})

    def test_context_panels(self):
        draft=self.b.edit({})[1]
        d=draft['design']
        d['installed']=['Explorer navigation','Notepad editing']
        d['profiles']={'explorer.exe':1}
        d['triggers']=[dict(when='focus',page=0,value=None)]
        self.assertEqual(self.b.edit(draft)[0],200)
        c=self.b.controls
        with patch.object(c,'demo',False),patch.object(c,'shortcut') as send,patch.object(c,'state',return_value={}),patch.object(c,'foreground',return_value='explorer.exe'):
            c.run('Explorer parent',self.b.packs)
            with self.assertRaises(ValueError):
                c.run('Note paste',self.b.packs)
            send.assert_called_once_with(chord('Alt+Up'))
        with patch.object(self.b.monitor,'foreground',return_value='explorer.exe'):
            state=self.b.request('/run',self.token,'state')[1]
            self.assertEqual((state['autoProfile'],state['autoReason']),(1,'App rule'))
            state=self.b.request('/run',self.token,'Focus toggle')[1]
            self.assertEqual((state['autoProfile'],state['autoReason']),(0,'Focus'))

    def test_mobile_publish(self):
        token=self.b.devices.issue('unit','Desk')[1]['token']
        before=self.b.snapshot()
        page=len(before['layouts'])
        row=['Copy','Action','Test','✦','#204858',18,'Glow']
        req=dict(revision=before['revision'],page=page,name='Tablet',tiles=[row]*9)
        def submit(n):
            return self.b.request('/compose',token,json.dumps(req),command=f'{n:016x}')[0]
        self.assertEqual(self.b.request('/compose',self.token,json.dumps(req),command='f'*16)[0],403)
        self.assertEqual(submit(1),200)
        self.assertEqual(submit(2),409)
        after=self.b.snapshot()
        self.assertEqual(after['layouts'][:-1],before['layouts'])
        self.assertEqual(after['design']['pages'][-1],'Tablet')
        req.update(revision=after['revision'],tiles=[['Paste']+row[1:]]+[None]*8)
        self.assertEqual(submit(3),200)
        restart=Backend(self.path,True)
        self.addCleanup(restart.db.close)
        self.assertEqual(restart.snapshot()['layouts'][-1],['Paste']+['Copy']*8)

    def test_mobile_rejects_invalid(self):
        token=self.b.devices.issue('unit','Desk')[1]['token']
        snap=self.b.snapshot()
        row=['Copy','Action','Test','✦','#204858',18,'Glow']
        for i,(idx,value) in enumerate([(0,'unknown'),(1,'Folder'),(1,'App audio'),(4,'#xyz'),(5,61),(5,False),(6,'Other')]):
            bad=row.copy()
            bad[idx]=value
            req=dict(revision=snap['revision'],page=len(snap['layouts']),name='Tablet',tiles=[row]*8+[bad])
            self.assertEqual(self.b.request('/compose',token,json.dumps(req),command=f'{i:016x}')[0],400)
            self.assertEqual(self.b.snapshot(),snap)

    def test_meeting_focus(self):
        draft=self.b.edit({})[1]
        d=draft['design']
        d['installed']=['Teams meeting','Zoom meeting']
        d['macros']['Call']=['Teams mic','Zoom camera']
        d['macros']['Fallback']=['Save']
        d['rules']['Fallback']=dict(app='winword.exe',repeat=1,otherwise='Teams camera')
        self.assertEqual(self.b.edit(draft)[0],200)
        c=self.b.controls
        with patch.object(c,'demo',False),patch.object(c,'shortcut') as send,patch.object(c,'state',return_value={}):
            c.foreground=lambda:'notepad.exe'
            for name in ['Teams mic','Zoom hand','Fallback','Call']:
                with self.assertRaises(ValueError):
                    c.run(name,self.b.packs)
            send.assert_not_called()
            c.foreground=lambda:'ms-teams.exe'
            with self.assertRaises(ValueError):
                c.run('Call',self.b.packs)
            send.assert_called_once_with(chord('Ctrl+Shift+M'))
            c.foreground=lambda:'zoom.exe'
            c.run('Zoom camera',self.b.packs)
            send.assert_called_with(chord('Alt+V'))

    def test_wheel_legacy_and_restore(self):
        draft=self.b.edit({})[1]
        del draft['design']['radial']
        self.assertEqual(self.b.edit(draft)[0],200)
        self.assertEqual(self.b.design['radial'][0],'Copy')
        draft=self.b.edit({})[1]
        draft['design']['radial'][0]='Next desktop'
        self.b.edit(draft)
        other=Backend(self.path,True)
        self.addCleanup(other.db.close)
        self.assertEqual(other.snapshot()['design']['radial'][0],'Next desktop')

    def test_invalid_wheel(self):
        for wheel in [None,[],['Copy']*5,['Unknown']*6]:
            draft=json.loads(json.dumps(self.b.edit({})[1]))
            draft['design']['radial']=wheel
            with self.assertRaises(ValueError):
                self.b.edit(draft)

    def test_profiles_are_separate(self):
        data=self.b.edit({})[1]
        req=dict(op='save',name='Team',design=data['design'],layouts=data['layouts'])
        req['layouts'][0][0]='Screenshot'
        self.b.tools({'workspace':req})
        self.assertEqual(self.b.snapshot()['layouts'][0][0],'Files')
        other=Backend(self.path,True)
        self.addCleanup(other.db.close)
        self.assertEqual(other.workspaces(dict(op='load',name='Team'))['layouts'][0][0],'Screenshot')
        self.assertFalse(other.workspaces(dict(op='remove',name='Team'))['entries'])

    def test_profile_limit(self):
        data=self.b.edit({})[1]
        req=dict(op='save',design=data['design'],layouts=data['layouts'])
        for i in range(8):
            self.b.workspaces(dict(req,name=str(i)))
        self.b.workspaces(dict(req,name='3'))
        with self.assertRaises(ValueError):
            self.b.workspaces(dict(req,name='9'))
        self.assertEqual(len(self.b.workspaces({})['entries']),8)

    def test_arrange_commit_and_recovery(self):
        token=self.b.devices.issue('unit','Desk')[1]['token']
        snap=self.b.snapshot()
        req=json.dumps(dict(revision=snap['revision'],page=0,order=[1,0,2,3,4,5,6,7,8]))
        def send(n):
            return self.b.request('/arrange',token,req,command=n*16)[0]
        self.assertEqual(send('a'),200)
        self.assertEqual(send('a'),409)
        self.assertEqual(send('b'),409)
        after=self.b.snapshot()
        self.assertEqual(snap['layouts'],after['layouts'])
        self.assertEqual(after['design']['tiles'][0][0]['rect'],snap['design']['tiles'][0][1]['rect'])
        old=self.b.tools(dict(revision=snap['revision']))
        self.assertEqual(old['design']['tiles'][0][0]['rect'],snap['design']['tiles'][0][0]['rect'])
        restarted=Backend(self.path,True)
        self.addCleanup(restarted.db.close)
        self.assertEqual(restarted.snapshot(),after)

    def test_arrange_limits(self):
        token=self.b.devices.issue('unit','Desk')[1]['token']
        snap=self.b.snapshot()
        req=dict(revision=snap['revision'],page=0,order=list(range(9)))
        self.assertEqual(self.b.request('/arrange',self.token,json.dumps(req),command='a'*16)[0],403)
        for n,change in enumerate([dict(page=-1),dict(order=[0]*9),dict(order=[False]+list(range(1,9))),dict(order=[]),dict(extra=1)]):
            body=json.dumps(dict(req,**change))
            self.assertEqual(self.b.request('/arrange',token,body,command=f'{n:016x}')[0],400)
        self.assertEqual(self.b.snapshot(),snap)

    def test_session_adjustment(self):
        adjust=lambda name,level:self.b.companion.handle(dict(op='adjust',app=name,value=level))
        self.assertEqual(adjust('Music',0)['levels']['Music'],0)
        self.assertEqual(adjust('Music',65)['levels']['Music'],65)
        for app,level in [('Music',-1),('Music',101),('Music',False),('Unknown',60)]:
            with self.assertRaises(ValueError):
                adjust(app,level)

    def test_native_center_template(self):
        from center import template
        import struct
        data=template()
        count=struct.unpack_from('<H',data,8)[0]
        self.assertEqual(count,11)
        self.assertIn('Open Studio'.encode('utf-16le'),data)
        self.assertIn('Stop input and sharing'.encode('utf-16le'),data)

    def test_countdown_lifecycle(self):
        def send(op,n):
            status,result=self.b.request('/timer',self.token,op,command=f'{n:016x}')
            self.assertEqual(status,200)
            return result['countdown']
        self.assertTrue(send('start=95',1)['running'])
        self.now=20.25
        self.assertEqual(send('pause',2)['seconds'],75)
        self.now=200
        self.assertEqual(send('resume',3)['seconds'],75)
        self.now=275
        self.assertEqual(self.b.request('/run',self.token,'state')[1]['countdown']['seconds'],0)
        self.assertEqual(send('reset',4),dict(seconds=95,duration=95,running=False))

    def test_countdown_boundary(self):
        for n,op in enumerate(['start=0','start=86401','start=2.5','stop','pause']):
            self.assertEqual(self.b.request('/timer',self.token,op,command=f'{n:016x}')[0],400)
        self.assertEqual(self.b.request('/timer',self.token,'start=1')[0],400)
        for status in (200,409):
            self.assertEqual(self.b.request('/timer',self.token,'start=86400',command='b'*16)[0],status)

    def test_app_list(self):
        self.assertEqual(self.b.request('/apps','','state')[0],401)
        status,result=self.b.request('/apps',self.token,'state')
        self.assertEqual(status,200)
        self.assertEqual(len(result['apps']),10)
        for app in result['apps']:
            self.assertIn(app['name'],self.b.packs.names)
            self.assertEqual(set(app),{'name','available','icon'})

    def test_window_keys(self):
        import display
        from unittest.mock import Mock
        controls=Mock(demo=False)
        for name,key in [('snap-left',37),('snap-right',39),('maximize',38),('restore-down',40)]:
            display.apply(controls,name)
            controls.shortcut.assert_called_with([91,key])

    def test_local_notices(self):
        import base64,desk
        from cryptography.hazmat.primitives.asymmetric import ec,utils
        from cryptography.hazmat.primitives import hashes,serialization
        private=ec.generate_private_key(ec.SECP256R1())
        public=base64.b64encode(private.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo))
        folder=Path(self.temp.name)
        path=folder/'PulseDeck-1.10-release.json'
        payload=json.dumps(dict(product='Pulse Deck',version='1.10',files={}))
        r,s=utils.decode_dss_signature(private.sign(payload.encode(),ec.ECDSA(hashes.SHA256())))
        signature=base64.b64encode(r.to_bytes(32,'big')+s.to_bytes(32,'big')).decode()
        path.write_text(json.dumps(dict(payload=payload,signature=signature)))
        self.assertEqual(desk.newest(folder,'1.7',public),'1.10')
        self.assertEqual(desk.newest(folder,'1.11',public),'')
        self.assertEqual(desk.newest(folder),'')
        path.write_text(path.read_text().replace('1.10','1.12'))
        self.assertEqual(desk.newest(folder,'1.7',public),'')

    def test_stage_round_trip(self):
        draft=self.b.edit({})[1]
        d=draft['design']
        d['theme']='Glass'
        d['tiles'][0][0]['kind']='Master dial'
        d['tiles'][0][1]['kind']='Fader'
        self.assertEqual(self.b.edit(draft)[0],200)
        loaded=Backend(self.path,True).design
        self.assertEqual(loaded['theme'],'Glass')
        self.assertEqual([t['kind'] for t in loaded['tiles'][0][:2]],['Master dial','Fader'])

    def test_stage_invalid_control(self):
        draft=self.b.edit({})[1]
        draft['design']['tiles'][0][0]['kind']='Invalid fader'
        with self.assertRaises(ValueError):
            self.b.edit(draft)

    def test_decision_checks_each_step(self):
        step=dict(app='notepad.exe',yes='Find',no='New tab')
        packs=Packs(extra={'Decide':[step,125,step,'Copy']})
        c=self.b.controls
        with patch.object(c,'foreground',side_effect=['notepad.exe','chrome.exe']),patch.object(c,'execute') as run,patch('controls.time.sleep') as wait:
            c.run('Decide',packs)
            self.assertEqual([call.args[0] for call in run.call_args_list],['Find','New tab','Copy'])
            wait.assert_called_once_with(.125)

    def test_decision_validation(self):
        step=dict(app='notepad.exe',yes='Find',no='New tab')
        for extra in [dict(app=''),dict(no='Decide'),dict(yes='Unknown'),dict(no=3),dict(extra='Save'),dict(yes=step)]:
            with self.assertRaises(ValueError):
                Packs(extra={'Decide':[dict(step,**extra)]})

    def test_decision_schedule(self):
        step=dict(app='notepad.exe',yes='Bold',no='Italic')
        packs=Packs(extra={'Decide':[step]})
        jobs=self.b.schedule
        jobs.manage(packs,dict(at='09:15',days='02',name='Decide',signature=jobs.signature(packs,'Decide')))
        for k in ['yes','no']:
            changed=Packs(extra={'Decide':[dict(step,**{k:'Find'})]})
            self.assertIn('Paused',jobs.manage(changed,{})['jobs'][0]['result'])
            other=Packs(extra={'Decide':[step]})
            other.shortcuts[step[k]]=chord('Ctrl+J')
            self.assertIn('Paused',jobs.manage(other,{})['jobs'][0]['result'])

    def test_transfer_rates(self):
        from telemetry import Monitor
        from types import SimpleNamespace
        m=Monitor(True)
        counters=[SimpleNamespace(bytes_recv=0,bytes_sent=0),SimpleNamespace(bytes_recv=4096,bytes_sent=2048)]
        with patch('telemetry.time.monotonic',return_value=1) as clock,patch('telemetry.psutil.net_io_counters',side_effect=counters):
            self.assertIsNone(m.sample()['download'])
            clock.return_value=3
            self.assertEqual(m.sample()['download'],2)
            self.assertEqual(m.sample()['upload'],1)

    def test_sdk_export(self):
        from pack_sdk import Pack
        with tempfile.TemporaryDirectory() as folder:
            out=Path(folder)/'pack.json'
            pack=Pack().workflow('Decide',Pack.decision('Chrome.exe','Copy','Find'))
            pack.export(out)
            self.assertEqual(Packs(directory=Path(folder)).macros['Decide'][0]['app'],'chrome.exe')
            with self.assertRaises(FileExistsError):
                pack.export(out)

    def test_preview_owner_and_expiration(self):
        import base64,io
        from PIL import Image
        def start(t):
            return self.b.tools({'preview':dict(op='start',id=self.b.devices.online[t]['id'])})['key']
        with self.assertRaises(ValueError):
            start(self.token)
        t=self.b.devices.issue('unit','Phone')[1]['token']
        other=self.b.devices.issue('other','Tablet')[1]['token']
        key=start(t)
        def send(frame):
            self.b.tools({'preview':dict(op='frame',key=key,frame=frame)})
        with self.assertRaises(ValueError):
            send('invalid')
        buf=io.BytesIO()
        Image.new('RGB',(10,10)).save(buf,'JPEG')
        raw=base64.b64encode(buf.getvalue()).decode()
        send(raw)
        read=lambda token:self.b.request('/preview',token,'state')
        self.assertEqual(read(t),(200,{'frame':raw}))
        for token in (other,self.token):
            self.assertEqual(read(token)[0],403)
        self.now=4
        self.assertEqual(read(t),(200,{'frame':''}))
        for i in range(1,11):
            self.now=i*30
            status=read(t)[0]
            self.assertEqual(status,403 if i==10 else 200)
        with self.assertRaises(ValueError):
            send(raw)
        start(t)
        self.b.quick('Stop sharing')
        self.assertEqual(read(t)[0],403)

    def test_presentation_commands(self):
        def send(t,body,uid):
            return self.b.request('/slides',t,body,command=uid*16)[0]
        self.assertEqual(send('','next','a'),401)
        self.assertEqual(send(self.token,'next','a'),200)
        self.assertEqual(send(self.token,'next','a'),409)
        self.assertEqual(send(self.token,'unknown','b'),400)

    def test_audio_profiles(self):
        handle=self.b.companion.handle
        for levels in ({'Music':True},{'Music':101},{'Unknown':12}):
            with self.assertRaises(ValueError):
                handle(dict(op='save',name='Work',levels=levels))
        handle(dict(op='save',name='Work',levels={'Music':24}))
        self.assertEqual(handle(dict(op='apply',name='Work'))['levels']['Music'],24)
        self.assertIn('Work',Backend(self.path,True).companion.handle({})['mixes'])
        self.assertNotIn('Work',handle(dict(op='delete',name='Work'))['mixes'])

    def test_output_and_startup(self):
        handle=self.b.companion.handle
        self.assertEqual(handle(dict(op='route',target='headset'))['current'],'headset')
        self.assertEqual(handle(dict(op='startup',mode='Wi-Fi'))['startup'],'Wi-Fi')
        for req in (dict(op='startup',mode='unknown'),dict(op='route',target='invalid')):
            with self.assertRaises(ValueError):
                handle(req)

    def trusted_text(self,device='test'):
        token=self.b.devices.issue(device,'Phone')[1]['token']
        sid=self.b.devices.online[token]['id']
        self.b.manage(dict(op='allowText',id=sid))
        return token,sid

    def test_text_session(self):
        with self.assertRaises(ValueError):
            self.b.manage(dict(op='allowText',id=self.b.devices.online[self.token]['id']))
        token,sid=self.trusted_text()
        body=json.dumps(dict(op='type',text='Hello Ω'))
        self.assertEqual(self.b.request('/text',self.token,body,command='a'*16)[0],403)
        self.assertEqual(self.b.request('/text',token,body,command='a'*16)[0],200)
        self.assertEqual(self.b.request('/text',token,body,command='a'*16)[0],409)
        self.now=600
        self.assertEqual(self.b.request('/text',token,body,command='b'*16)[0],403)

    def test_shared_text_isolation(self):
        first,sid=self.trusted_text()
        self.b.manage(dict(op='shareText',id=sid,text='example'))
        second,other=self.trusted_text('second')
        req=json.dumps(dict(op='receive'))
        self.assertEqual(self.b.request('/text',first,req,command='a'*16)[0],403)
        self.assertEqual(self.b.request('/text',second,req,command='b'*16)[1]['text'],'')
        self.b.manage(dict(op='shareText',id=other,text='one\ntwo'))
        self.assertEqual(self.b.request('/text',second,req,command='c'*16)[1]['text'],'one\ntwo')
        self.assertEqual(self.b.request('/text',second,req,command='d'*16)[1]['text'],'')

    def test_quick_stop(self):
        token,sid=self.trusted_text()
        self.b.tools({'pointer':True})
        self.b.quick('Disable input')
        self.assertFalse(self.b.pointer_enabled)
        self.assertFalse(self.b.text_session.owner)

    def test_text_bounds(self):
        from exchange import checked
        for bad in ['hello\n','\x00','a\t','Ω'*901,{},'']:
            with self.assertRaises(ValueError):
                checked(bad,True)
        self.assertEqual(checked('hello\n'),'hello\n')

    def test_drag_cleanup(self):
        from unittest.mock import MagicMock
        self.b.controls.demo=False
        with patch('ctypes.windll',create=True) as win:
            mouse=win.user32.mouse_event
            mouse.side_effect=[None,RuntimeError(),None]
            with self.assertRaises(RuntimeError):
                self.b.controls.pointer(['drag',50,50])
            self.assertEqual([call.args[0] for call in mouse.call_args_list],[2,1,4])

    def test_app_library(self):
        import launcher
        self.assertEqual({a['name'] for a in self.b.tools({'apps':True})['apps']},set(launcher.PROGRAMS))
        self.assertEqual(self.b.request('/run',self.token,'Not a program')[0],400)

    def add_job(self,**extra):
        name='Copy all'
        req=dict(at='09:15',days='02',name=name,signature=self.b.schedule.signature(self.b.packs,name))
        req.update(extra)
        return self.b.tools({'schedule':req})

    def test_schedule_once_after_restart(self):
        from datetime import datetime
        now=datetime(2026,12,14,9,15)
        self.add_job()
        with patch.object(self.b.controls,'run') as action:
            self.assertTrue(self.b.schedule.tick(self.b.packs,self.b.controls,now))
            self.assertFalse(self.b.schedule.tick(self.b.packs,self.b.controls,now))
            action.assert_called_once_with('Copy all',self.b.packs)
        restarted=Backend(self.path,True)
        self.addCleanup(restarted.db.close)
        with patch.object(restarted.controls,'run') as action:
            for day in [14,15]:
                self.assertFalse(restarted.schedule.tick(restarted.packs,restarted.controls,now.replace(day=day)))
            self.assertTrue(restarted.schedule.tick(restarted.packs,restarted.controls,now.replace(day=16)))
            self.assertEqual(action.call_count,1)

    def test_schedule_change_pauses(self):
        from datetime import datetime
        self.add_job()
        self.b.packs.macros['Copy all']=['Save']
        with patch.object(self.b.controls,'run') as action:
            self.assertFalse(self.b.schedule.tick(self.b.packs,self.b.controls,datetime(2026,12,14,9,15)))
            action.assert_not_called()
        self.assertIn('Paused',self.b.tools({'schedule':{}})['jobs'][0]['result'])

    def test_schedule_failure_not_retried(self):
        from datetime import datetime
        now=datetime(2026,12,14,9,15)
        self.add_job()
        with patch.object(self.b.controls,'run',side_effect=ValueError()) as action:
            self.assertTrue(self.b.schedule.tick(self.b.packs,self.b.controls,now))
            self.assertFalse(self.b.schedule.tick(self.b.packs,self.b.controls,now))
            self.assertEqual(action.call_count,1)

    def test_schedule_reject_invalid_and_duplicate(self):
        for invalid in [dict(at='24:00'),dict(days=''),dict(days='77'),dict(name='Save'),dict(signature='old')]:
            with self.assertRaises(ValueError):
                self.add_job(**invalid)
        job=self.add_job()['jobs'][0]
        with self.assertRaises(ValueError):
            self.add_job()
        self.assertFalse(self.b.tools({'schedule':dict(remove=job['id'])})['jobs'])

    def test_display_operations(self):
        req=lambda msg,key:self.b.request('/display',self.token,msg,command=key*16)
        self.assertEqual(req('left','')[0],400)
        self.assertEqual(req('left','a')[0],200)
        self.assertEqual(req('left','a')[0],409)
        self.assertEqual(req('brightness=9','b')[0],400)
        self.assertEqual(req('brightness=101','c')[0],400)
        self.assertEqual(req('brightness=10','d')[1]['notice'],'Brightness 10%')
        self.assertEqual(req('brightness=100','e')[1]['notice'],'Brightness 100%')
        self.assertEqual(req('unknown','f')[0],400)

    def test_folder_gestures(self):
        import copy
        draft=copy.deepcopy(self.b.edit({})[1])
        draft['design']['tiles'][0][0].update(kind='Folder',target=1,double='Copy',hold='Copy all')
        draft['design']['tiles'][0][1]['kind']='Displays'
        self.assertEqual(self.b.edit(draft)[0],200)
        view=self.b.snapshot()['design']['tiles'][0]
        self.assertEqual(view[0]['hold'],'Copy all')
        self.assertEqual(view[1]['kind'],'Displays')

    def test_time_boundaries(self):
        from triggers import choose
        rules=[dict(when='hours',value='21:00-05:00',page=1)]
        for now in ['21:00','23:59','00:00','04:59']:
            self.assertEqual(choose(rules,{}, {},now,0),1)
        for now in ['05:00','20:59']:
            self.assertEqual(choose(rules,{}, {},now,0),0)

    def test_threshold_priority(self):
        from triggers import choose
        rules=[dict(when='battery',value=20,page=0),dict(when='ram',value=80,page=1)]
        self.assertEqual(choose(rules,dict(battery=20,ram=81),{},'',2),0)
        self.assertEqual(choose(rules,dict(battery=None,ram=80),{},'',2),1)
        self.assertEqual(choose(rules,dict(battery=31,ram=12),{},'',2),2)

    def test_auto_focus(self):
        from triggers import choose
        rules=[dict(when='focus',value=None,page=1),dict(when='break',value=None,page=2)]
        for running,phase,expected in [(True,'Focus',1),(False,'Focus',0),(True,'Long break',2)]:
            self.assertEqual(choose(rules,{},dict(running=running,phase=phase),'',0),expected)

    def test_rule_validation(self):
        from triggers import validate_rules
        for when,value,page in [('cpu',0,0),('ram',101,0),('focus',None,2),
                                ('hours','25:00-05:00',0),('hours','01:00-01:00',1),
                                ('other',None,0),('charging',True,1),('cpu',True,0)]:
            with self.assertRaises(ValueError):
                validate_rules([dict(when=when,value=value,page=page)],['Work','Writing'])

    def test_mic_privacy(self):
        def level():
            return self.b.request('/run',self.token,'state')[1]['metrics']['mic']
        self.assertIsNone(level())
        with self.assertRaises(ValueError):
            self.b.tools({'mic':'yes'})
        self.b.tools({'mic':True})
        self.assertTrue(0<=level()<=100)
        self.b.tools({'mic':False})
        self.assertIsNone(level())

    def test_legacy_and_rules_restart(self):
        import copy
        draft=copy.deepcopy(self.b.edit({})[1])
        del draft['design']['triggers']
        self.assertEqual(self.b.edit(draft)[0],200)
        draft=copy.deepcopy(self.b.edit({})[1])
        draft['design']['triggers']=[dict(when='focus',value=None,page=0)]
        self.assertEqual(self.b.edit(draft)[0],200)
        new=Backend(self.path,True)
        self.addCleanup(new.db.close)
        token=new.request('/pair','',new.pin)[1]['token']
        self.assertEqual(new.request('/run',token,'state')[1]['autoProfile'],1)
        self.assertEqual(new.request('/run',token,'Focus toggle')[1]['autoProfile'],0)
        self.assertNotIn('triggers',new.snapshot()['design'])

    def test_orbit(self):
        payload=json.loads(Path(__file__).with_name('Orbit.json').read_text())
        payload['revision']=0
        self.assertEqual(self.b.edit(payload)[0],200)
        state=self.b.request('/run',self.token,'state')[1]
        self.assertEqual(state['playing']['title'],'Demo track')
        self.assertEqual(state['design']['tiles'][0][0]['hold'],'Select all')

    def test_limits(self):
        import copy
        for key,value in [('radius',61),('radius',False),('double','unlisted'),('hold',None),('gap',19)]:
            payload=copy.deepcopy(self.b.edit({})[1])
            d=payload['design']
            (d if key=='gap' else d['tiles'][0][0])[key]=value
            with self.assertRaises(ValueError):
                self.b.edit(payload)
        self.assertEqual(self.b.snapshot()['revision'],0)

    def test_alerts(self):
        with self.assertRaises(ValueError):
            self.b.tools({'alert':'x'*121})
        for n in range(6):
            self.b.tools({'alert':str(n)})
        state=self.b.request('/run',self.token,'state')[1]
        self.assertEqual([v[-1] for v in state['alerts']],list('54321'))
        self.b.tools({'alert':''})
        self.assertFalse(self.b.alerts)

    def test_media_opt_in(self):
        with patch.object(self.b.playback,'read') as read:
            self.b.request('/run',self.token,'state')
            read.assert_not_called()

    def test_cover(self):
        from playback import cover
        from PIL import Image
        import io,base64
        stream=io.BytesIO()
        Image.new('RGB',(640,320),'#dae3ec').save(stream,format='PNG')
        with Image.open(io.BytesIO(base64.b64decode(cover(stream.getvalue())))) as image:
            self.assertEqual(image.size,(128,64))
        self.assertFalse(cover(bytes(2000001)))

    def test_migration_from_nine(self):
        import copy
        draft=copy.deepcopy(self.b.edit({})[1])
        d=draft['design']
        del d['gap']
        for row in d['tiles']:
            for tile in row:
                for key in ('hold','double','radius'):
                    del tile[key]
        self.assertEqual(self.b.edit(draft)[0],200)
        self.assertEqual(self.b.design['gap'],8)
        self.assertEqual(self.b.design['tiles'][0][0]['double'],'')

    def test_auto_override(self):
        import copy
        draft=copy.deepcopy(self.b.edit({})[1])
        draft['design']['profiles']={'notepad.exe':0}
        self.assertEqual(self.b.edit(draft)[0],200)
        state=self.b.request('/run',self.token,'state')[1]
        self.assertEqual(state['autoProfile'],0)
        self.assertNotIn('profiles',state['design'])

    def test_invalid_mapping(self):
        import copy
        draft=copy.deepcopy(self.b.edit({})[1])
        for app,page in [('abc',0),('abc.exe',2),('abc.exe',True)]:
            draft['design']['profiles']={app:page}
            with self.assertRaises(ValueError):
                self.b.edit(draft)

    def test_recovery_limit_and_restart(self):
        for i in range(10):
            draft=self.b.snapshot()
            draft['layouts'][0][0]='Copy' if i%2 else 'Paste'
            self.assertEqual(self.b.save(json.dumps(draft))[0],200)
            self.assertEqual(self.b.save(json.dumps(draft))[0],409)
        new=Backend(self.path,True)
        self.addCleanup(new.db.close)
        self.assertEqual([r for r,d in new.tools({})['backups']],list(range(9,1,-1)))
        self.assertEqual(new.tools({'revision':9})['layouts'][0][0],'Paste')
        self.assertEqual(new.snapshot()['layouts'][0][0],'Copy')

    def test_pointer_requires_permission_and_session(self):
        def click(token):
            return self.b.request('/pointer',token,'["left",0,0]',command='a'*16)[0]
        self.assertEqual(click(self.token),403)
        self.b.tools({'pointer':True})
        self.assertEqual(click('unknown'),401)
        token=self.pair()
        with patch.object(self.b.controls,'pointer') as pointer:
            self.assertEqual(click(token),200)
            self.assertEqual(click(token),409)
            pointer.assert_called_once_with(['left',0,0])
        new=Backend(self.path,True)
        self.addCleanup(new.db.close)
        self.assertFalse(new.tools({})['pointer'])

    def test_pointer_bounds(self):
        for bad in [['move',501,1],['wheel',0,9],['right',1,0],['left',True,0],['bad',0,0],{}]:
            with self.assertRaises(ValueError):
                self.b.controls.pointer(bad)

    def test_sequence_and_desktop(self):
        packs=Packs(recorded={'A1':'Ctrl+K','A2':'Ctrl+S'},extra={'Seq':['A1','A2','Next desktop']})
        control=self.b.controls
        control.demo=False
        with patch.object(control,'shortcut') as press,patch.object(control,'state'):
            control.run('Seq',packs)
            self.assertEqual([c.args[0] for c in press.call_args_list],[[17,75],[17,83],[91,17,39]])

    def setUp(self):
        self.now = 0
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'test.db'
        self.b = Backend(self.path, True, lambda: self.now)
        self.addCleanup(self.b.db.close)
        self.token = self.pair()

    def pair(self):
        return self.b.request('/pair', '', self.b.pin)[1]['token']

    def test_studio_sync(self):
        state=lambda:self.b.request('/run',self.token,'state')[1]
        draft=json.loads((Path(__file__).parent/'Command-Desk.json').read_text())
        draft.update(revision=0,studioPage=3)
        self.b.edit(dict(draft,preview=True))
        self.assertNotIn('studioEvent',state())
        self.assertEqual(self.b.edit(draft)[0],200)
        first=state()
        self.assertEqual(first['studioPage'],3)
        self.assertEqual(len(first['design']['pages']),6)
        self.assertEqual(first['studioEvent'],state()['studioEvent'])
        self.assertEqual(self.b.edit(dict(draft,studioPage=2))[0],409)
        self.assertEqual(self.b.edit(dict(revision=0,studioPage=2))[0],409)
        self.assertEqual(state()['studioPage'],3)
        for bad in (-1,6,True,'1'):
            with self.assertRaises(ValueError):
                self.b.edit(dict(revision=1,studioPage=bad))
        self.assertEqual(self.b.edit(dict(revision=1,studioPage=4))[0],200)
        second=state()
        self.assertEqual((second['studioPage'],second['revision']),(4,1))
        self.assertNotEqual(first['studioEvent'],second['studioEvent'])
        self.now+=61
        self.assertNotIn('studioEvent',state())

    def test_sessions(self):
        second = self.pair()
        self.assertNotEqual(second, self.token)
        self.b.request('/logout', self.token, '')
        self.assertEqual(self.b.request('/run', self.token, 'Mute')[0], 401)
        self.assertEqual(self.b.request('/run', second, 'state')[0], 200)
        self.now = 43201
        self.assertEqual(self.b.request('/run', second, 'state')[0], 401)

    def test_retry(self):
        self.assertEqual(self.b.request('/pair', '', 'wrong')[0], 401)
        self.assertEqual(self.b.request('/pair', '', self.b.pin)[0], 429)
        self.now = 3
        self.assertTrue(self.pair())

    def test_actions(self):
        for invalid in ('volume=-1', 'volume=101', 'volume=9.1', 'unknown'):
            self.assertEqual(self.b.request('/run', self.token, invalid)[0], 400)
        for value in (0, 45, 100):
            self.assertEqual(self.b.request('/run', self.token, f'volume={value}')[1]['volume'], value)
        self.assertTrue(self.b.request('/run', self.token, 'Mute')[1]['muted'])

    def test_validation(self):
        snapshot = self.b.snapshot()
        snapshot['layouts'][0][0] = 'unknown'
        for bad in ('{', 'null', '{}', json.dumps(snapshot)):
            self.assertEqual(self.b.request('/layouts', self.token, bad)[0], 400)
        self.assertEqual(self.b.snapshot()['revision'], 0)

    def test_conflict_and_restart(self):
        other = self.pair()
        data = self.b.snapshot()
        data['layouts'][0][0] = 'Paste'
        result = self.b.request('/layouts', other, json.dumps(data))
        self.assertEqual(result[0], 200)
        data['layouts'][0][0] = 'Undo'
        self.assertEqual(self.b.request('/layouts', self.token, json.dumps(data)), (409, result[1]))
        self.b.db.close()
        restarted = Backend(self.path, True)
        self.addCleanup(restarted.db.close)
        self.assertEqual(restarted.snapshot(), result[1])
        self.assertEqual(restarted.request('/run', other, 'state')[0], 401)

    def test_editor(self):
        import copy
        current = copy.deepcopy(self.b.edit({})[1])
        current['design']['macros']['My macro'] = ['Copy', 75, 'Paste']
        current['layouts'][1][0] = 'My macro'
        current['design']['tiles'][1][0]['size'] = 2
        self.assertEqual(self.b.edit(current)[0], 200)
        self.assertEqual(self.b.edit(current)[0], 409)
        restarted = Backend(self.path, True)
        self.addCleanup(restarted.db.close)
        self.assertEqual(restarted.snapshot()['design']['tiles'][1][0]['size'], 2)
        self.assertIn('My macro', restarted.packs.names)
        current['design']['tiles'][1][0]['color'] = 'invalid'
        with self.assertRaises(ValueError):
            self.b.edit(current)

    def test_packs(self):
        self.assertEqual(chord('Ctrl+Shift+S'), [17, 16, 83])
        for invalid in ('S', 'Alt+Ctrl+Ctrl+C', 'Ctrl+Unknown'):
            with self.assertRaises(ValueError):
                chord(invalid)
        with patch.object(self.b.controls, 'execute') as execute:
            self.b.request('/run', self.token, 'Copy all')
            self.assertEqual([c.args[0] for c in execute.call_args_list], ['Select all', 'Copy'])
        self.assertEqual(self.b.request('/run', self.token, 'Bold')[0], 200)
        self.assertEqual(self.b.request('/run', self.token, 'state')[1]['autoProfile'], 1)

    def test_bad_macros(self):
        path = Path(self.temp.name)
        for steps in [['Loop'], ['unknown'], [3000, 'Copy'], [True], ['Copy']*13]:
            (path/'pack.json').write_text(json.dumps({'macros': {'Loop': steps}}))
            with self.assertRaises(ValueError):
                Packs(path)

    def test_mixer(self):
        for value, expected in [(33, 200), (101, 400), ('25', 400)]:
            body = json.dumps(dict(name='Music', value=value))
            self.assertEqual(self.b.request('/mixer', self.token, body)[0], expected)
        self.assertEqual(self.b.request('/run', self.token, 'state')[1]['mixer']['Music'], 33)


class TransportTests(unittest.IsolatedAsyncioTestCase):
    async def test_compact_layout(self):
        response=await self.post('/pair',self.service.backend.pin)
        self.headers['Authorization']=(await response.json())['token']
        self.assertEqual((await self.post('/text','{}')).status,403)
        state=await (await self.post('/run','state')).json()
        self.headers['X-Pulse-Revision']=str(state['revision'])
        compact=await (await self.post('/run','state')).json()
        self.assertTrue(compact['compact'])
        self.assertNotIn('layouts',compact)
        self.headers['X-Pulse-Revision']='-1'
        self.assertIn('layouts',await (await self.post('/run','state')).json())

    async def asyncSetUp(self):
        self.service = Service(':memory:', True)
        self.client = TestClient(TestServer(self.service.app))
        await self.client.start_server()
        self.addAsyncCleanup(self.client.close)
        self.headers = {'Origin': str(self.client.make_url('/')).rstrip('/'), 'X-Deck':'1'}

    async def post(self, route, body):
        return await self.client.post(route, data=body, headers=self.headers)

    async def test_http(self):
        self.assertEqual((await self.client.post('/pair', data='wrong')).status, 403)
        self.assertEqual((await self.post('/run', 'state')).status, 401)
        response = await self.post('/pair', self.service.backend.pin)
        self.headers['Authorization'] = (await response.json())['token']
        self.assertEqual((await self.post('/run', 'state')).status, 200)
        self.assertEqual((await self.post('/run', 'x'*4097)).status, 413)

    async def test_stream(self):
        ws = await self.client.ws_connect('/live', headers=self.headers)
        await ws.send_str('invalid')
        await ws.receive(timeout=3)
        self.assertEqual(ws.close_code, 4001)
        response = await self.post('/pair', self.service.backend.pin)
        token = (await response.json())['token']
        ws = await self.client.ws_connect('/live', headers=self.headers)
        await ws.send_str(token)
        self.assertEqual((await ws.receive_json(timeout=3))['volume'], 45)
        self.headers['Authorization'] = token
        await self.post('/run', 'volume=12')
        self.assertEqual((await ws.receive_json(timeout=3))['volume'], 12)
        await self.post('/logout', 'logout')
        await ws.receive(timeout=3)
        self.assertTrue(ws.closed)


class MediaTests(unittest.IsolatedAsyncioTestCase):
    async def test_spotify_session_selection(self):
        from unittest.mock import AsyncMock, Mock
        import integrations
        other = Mock(source_app_user_model_id='other.exe')
        app = Mock(source_app_user_model_id='SpotifyAB.SpotifyMusic')
        app.try_skip_next_async = AsyncMock(return_value=True)
        manager = Mock()
        manager.get_sessions.return_value = [other,app]
        await integrations.spotify('Spotify next', manager)
        app.try_skip_next_async.assert_awaited_once()
        other.try_skip_next_async.assert_not_called()
        manager.get_sessions.return_value = [other]
        with self.assertRaises(ValueError):
            await integrations.spotify('Spotify play/pause',manager)

    async def test_obs_local_protocol(self):
        from aiohttp import web
        import integrations
        received = []
        async def fake(req):
            ws = web.WebSocketResponse()
            await ws.prepare(req)
            await ws.send_json({'op':0,'d':{'authentication':{'salt':'salt','challenge':'challenge'}}})
            hello = await ws.receive_json()
            received.append(hello['d']['authentication'])
            await ws.send_json({'op':2,'d':{}})
            message = (await ws.receive_json())['d']
            received.append(message['requestType'])
            await ws.send_json({'op':7,'d':dict(requestId=message['requestId'],requestStatus=dict(result=True))})
            await ws.close()
            return ws
        app = web.Application()
        app.router.add_get('/',fake)
        async with TestServer(app) as server:
            await integrations.obs('OBS pause recording','example',server.port)
        self.assertEqual(received,[integrations.digest(integrations.digest('examplesalt')+'challenge'),'PauseRecord'])


class DesignTests(unittest.TestCase):
    def test_restore_and_pages(self):
        from copy import deepcopy
        deck = Backend(':memory:',True)
        self.addCleanup(deck.db.close)
        payload = deepcopy(deck.edit({})[1])
        design = payload['design']
        design['pages'].append('Media')
        design['tiles'].append(deepcopy(design['tiles'][0]))
        payload['layouts'].append(payload['layouts'][0].copy())
        design['tiles'][0][0].update(kind='Folder',target=2)
        payload['preview'] = True
        deck.edit(payload)
        self.assertEqual(deck.snapshot()['revision'],0)
        del payload['preview']
        self.assertEqual(deck.edit(payload)[0],200)
        self.assertEqual(deck.snapshot()['design']['pages'][2],'Media')
        design['tiles'][0][0]['target']=8
        with self.assertRaises(ValueError):
            deck.edit(payload)

    def test_assets_require_pairing(self):
        from PIL import Image
        import io,base64
        from copy import deepcopy
        deck=Backend(':memory:',True)
        self.addCleanup(deck.db.close)
        buf=io.BytesIO()
        Image.new('RGB',(10,10)).save(buf,'PNG')
        request=deepcopy(deck.edit({})[1])
        style=request['design']
        style['wallpaper']='pic'
        style['assets']['pic']='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
        self.assertEqual(deck.edit(request)[0],200)
        self.assertNotIn('assets',deck.snapshot()['design'])
        self.assertEqual(deck.request('/assets','','')[0],401)
        tok=deck.request('/pair','',deck.pin)[1]['token']
        self.assertEqual(deck.request('/assets',tok,'')[1]['assets'],style['assets'])
        style['assets']['pic']='data:text/html;base64,AAAA'
        with self.assertRaises(ValueError):
            deck.edit(request)


class ProductivityTests(unittest.TestCase):
    def setUp(self):
        self.now=0
        self.b=Backend(':memory:',True,lambda:self.now)
        self.addCleanup(self.b.db.close)
        self.token=self.b.request('/pair','',self.b.pin)[1]['token']

    def run_action(self,name):
        return self.b.request('/run',self.token,name)[1]

    def test_focus_phases(self):
        self.assertTrue(self.run_action('Focus toggle')['focus']['running'])
        self.now=5
        self.assertEqual(self.run_action('Focus toggle')['focus']['remaining'],1495)
        self.now=500
        self.assertEqual(self.run_action('state')['focus']['remaining'],1495)
        self.run_action('Focus toggle')
        self.now+=1495
        self.assertEqual(self.run_action('state')['focus']['phase'],'Break')
        for _ in range(6):
            last=self.run_action('Focus next')['focus']
        self.assertEqual((last['phase'],last['remaining']),('Long break',900))
        self.assertEqual(self.run_action('Focus reset')['focus']['round'],1)

    def test_snippet_privacy(self):
        from productivity import template
        from datetime import datetime
        self.b.planner.settings(dict(slot='Snippet 1',body='Only on PC {date}'))
        self.assertNotIn('Only on PC',json.dumps(self.run_action('Snippet 1')))
        self.assertNotIn('Only on PC',json.dumps(self.b.edit({})[1]))
        self.assertEqual(template('{date} {time}',datetime(2026,4,1,12,30)),'2026-04-01 12:30')
        self.assertIn('notice',self.run_action('Snippet 2'))

    def test_task_roles(self):
        task=dict(kind='Task',op='add',title='Check',due='')
        self.assertEqual(self.b.request('/task',self.token,json.dumps(task))[0],400)
        self.b.planner.change(task,True)
        self.assertEqual(self.b.request('/task','','{}')[0],401)
        for _ in range(2):
            state=self.b.request('/task',self.token,'{"id":1,"done":true}')[1]
            self.assertTrue(state['agenda'][0]['done'])
        with self.assertRaises(ValueError):
            self.b.planner.change(dict(task,kind='Event',due='2026-02-30T12:00'),True)

    def test_macro_repeat_guard(self):
        from copy import deepcopy
        payload=deepcopy(self.b.edit({})[1])
        d=payload['design']
        d['macros']['Repeat']=['Copy']
        d['rules']['Repeat']=dict(app='notepad.exe',repeat=3)
        self.b.edit(payload)
        with patch.object(self.b.controls,'execute') as execute:
            self.run_action('Repeat')
            self.assertEqual(execute.call_count,3)
            self.b.controls.foreground=lambda:'excel.exe'
            self.assertIn('notice',self.run_action('Repeat'))
            self.assertEqual(execute.call_count,3)
        d['rules']['Repeat']['repeat']=6
        with self.assertRaises(ValueError):
            self.b.edit(payload)

    def test_launcher_reuses_window(self):
        import launcher
        with patch.object(launcher,'focus',return_value=True),patch.object(launcher.subprocess,'Popen') as start:
            launcher.open_app('Word')
            start.assert_not_called()

    def test_version_five_restore(self):
        request=json.loads(Path('Studio-example.json').read_text(encoding='utf8'))
        request['revision']=0
        self.assertEqual(self.b.edit(request)[0],200)
        self.assertEqual(self.run_action('state')['design']['rules'],{})
        draft=json.loads(Path('Productivity.json').read_text(encoding='utf8'))
        draft['revision']=1
        self.assertEqual(self.b.edit(draft)[0],200)
        self.assertEqual(len(self.run_action('state')['layouts']),5)


class DiscoveryTests(unittest.IsolatedAsyncioTestCase):
    async def test_local_advertisement(self):
        from discovery import advertise
        from unittest.mock import AsyncMock
        with patch('discovery.AsyncZeroconf') as factory:
            service=factory.return_value
            service.async_register_service=AsyncMock()
            await advertise(['127.0.0.1','192.168.1.100'],'AB'*32)
            service.async_register_service.assert_awaited_once()
            info=service.async_register_service.call_args.args[0]
            self.assertEqual(info.port,8766)
            self.assertEqual(info.properties,{b'sha256':b'AB'*32})


class StudioSevenTests(unittest.TestCase):
    def setUp(self):
        import copy
        self.deck=Backend(':memory:',True)
        self.addCleanup(self.deck.db.close)
        self.edit=copy.deepcopy(self.deck.edit({})[1])
        self.d=self.edit['design']
        self.token=self.deck.request('/pair','',self.deck.pin)[1]['token']

    def test_coordinates(self):
        row=self.d['tiles'][0]
        self.assertEqual(row[1]['rect'],[4,0,4,4])
        row[0]['rect']=[0,0,6,4]
        with self.assertRaises(ValueError):
            self.deck.edit(self.edit)
        row[0]['rect']=[0,12,8,7]
        row[0].update(kind='App audio',channel='Music')
        self.assertEqual(self.deck.edit(self.edit)[0],200)
        self.assertEqual(self.deck.snapshot()['design']['tiles'][0][0]['rect'],[0,12,8,7])

    def test_library_and_shortcut(self):
        self.d['installed']=['Browser essentials']
        self.d['recorded']={'Quick find':'Ctrl+Shift+F'}
        self.d['macros']['Research']=['Next tab','Quick find']
        self.edit['layouts'][0][0]='Research'
        self.deck.edit(self.edit)
        self.assertEqual(self.deck.packs.shortcuts['Quick find'],[17,16,70])
        self.assertEqual(self.deck.request('/run',self.token,'Research')[0],200)
        self.d['installed']=['unrecognized']
        with self.assertRaises(ValueError):
            self.deck.edit(self.edit)

    def test_branch_and_discord(self):
        self.d['macros']['Select']=['Select all']
        self.d['rules']['Select']=dict(app='excel.exe',repeat=2,otherwise='Copy')
        self.deck.edit(self.edit)
        with patch.object(self.deck.controls,'execute') as execute:
            self.deck.request('/run',self.token,'Select')
            execute.assert_called_once_with('Copy')
        self.deck.controls.demo=False
        with patch.object(self.deck.controls,'shortcut') as key:
            with self.assertRaises(ValueError):
                self.deck.controls.execute('Discord mute')
            self.deck.controls.foreground=lambda:'discord.exe'
            self.deck.controls.execute('Discord mute')
            key.assert_called_once_with([17,16,77])

    def test_broadcast(self):
        other=self.deck.request('/pair','',self.deck.pin)[1]['token']
        with patch.object(self.deck.mixer,'read',return_value={}) as read:
            active,encoded=self.deck.broadcast([self.token,other,'invalid'])
            self.assertEqual(active,{self.token,other})
            self.assertEqual(json.loads(encoded)['revision'],0)
            read.assert_called_once()
        self.deck.request('/logout',self.token,'')
        self.assertEqual(self.deck.broadcast([self.token]),(set(),None))

    def test_calendar(self):
        from datetime import date
        import calendar_bridge
        text='BEGIN:VCALENDAR\nVERSION:2.0\nBEGIN:VEVENT\nUID:meeting\nDTSTART:20261213T090000\nDTEND:20261213T100000\nRRULE:FREQ=WEEKLY;COUNT=3\nSUMMARY:Review\nEND:VEVENT\nEND:VCALENDAR\n'
        entries=calendar_bridge.upcoming(text,date(2026,12,12))
        self.assertEqual(len(entries),3)
        self.assertEqual(calendar_bridge.import_items(self.deck.planner,entries),3)
        self.assertEqual(calendar_bridge.import_items(self.deck.planner,entries),0)
        self.assertEqual(len(self.deck.planner.items()),3)


class TrustedDeviceTests(unittest.TestCase):
    def setUp(self):
        from cryptography.hazmat.primitives.asymmetric import ec
        from cryptography.hazmat.primitives import serialization
        import base64
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'devices.db'
        self.now=0
        self.start()
        self.key=ec.generate_private_key(ec.SECP256R1())
        pub=self.key.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)
        self.reg=json.dumps(dict(key=base64.b64encode(pub).decode(),name='Test phone'))
        self.token=self.deck.request('/pair','',self.deck.pin)[1]['token']
        self.device=self.deck.request('/remember',self.token,self.reg)[1]['id']

    def start(self):
        self.deck=Backend(self.path,True,lambda:self.now)
        self.addCleanup(self.deck.db.close)

    def challenge(self):
        return self.deck.request('/challenge','',json.dumps(dict(id=self.device)))

    def sign(self):
        import base64
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import ec
        nonce=self.challenge()[1]['nonce']
        sig=self.key.sign(nonce.encode(),ec.ECDSA(hashes.SHA256()))
        return json.dumps(dict(id=self.device,nonce=nonce,proof=base64.b64encode(sig).decode()))

    def test_restart_and_revocation(self):
        self.assertEqual(self.challenge()[0],401)
        self.deck.manage(dict(op='approve',id=self.device))
        self.deck.db.close()
        self.start()
        request=self.sign()
        status,data=self.deck.request('/resume','',request)
        self.assertEqual(status,200)
        self.assertEqual(self.deck.request('/resume','',request)[0],401)
        self.assertTrue(self.deck.request('/ping',data['token'],'')[1]['trusted'])
        before=self.deck.pin
        self.deck.manage(dict(op='revoke',id=self.device))
        self.assertNotEqual(before,self.deck.pin)
        self.assertEqual(self.deck.request('/run',data['token'],'Mute')[0],401)
        self.assertEqual(self.challenge()[0],401)

    def test_timeout(self):
        self.now=123
        self.assertFalse(self.deck.manage({})['pending'])
        self.assertEqual(self.challenge()[0],401)
        self.deck.request('/remember',self.token,self.reg)
        self.deck.manage(dict(op='approve',id=self.device))
        signed=self.sign()
        self.now+=31
        self.assertEqual(self.deck.request('/resume','',signed)[0],401)

    def test_independent_disconnect(self):
        second=self.deck.request('/pair','',self.deck.pin)[1]['token']
        info=self.deck.manage({})
        self.assertNotIn(self.token,json.dumps(info))
        self.deck.manage(dict(op='disconnect',id=info['sessions'][0]['id']))
        self.assertEqual(self.deck.request('/run',self.token,'state')[0],401)
        self.assertEqual(self.deck.request('/run',second,'state')[0],200)

    def test_duplicate_across_routes(self):
        key='fa'*16
        self.assertTrue(self.deck.request('/run',self.token,'Mute','Wi-Fi',key)[1]['muted'])
        self.assertEqual(self.deck.request('/run',self.token,'Mute','USB',key)[0],409)
        self.assertTrue(self.deck.request('/run',self.token,'state')[1]['muted'])

    def test_bridge_remains_optional(self):
        from bridge import Bridge
        from subprocess import CompletedProcess
        bridge=Bridge()
        with patch('bridge.subprocess.run',side_effect=FileNotFoundError):
            bridge.tick()
            self.assertFalse(bridge.owned)
        with patch('bridge.subprocess.run',return_value=CompletedProcess([],0,'device tcp:8766 tcp:8766')) as call:
            bridge.tick()
            self.assertFalse(bridge.owned)
            self.assertEqual(call.call_count,1)
        with patch('bridge.subprocess.run',return_value=CompletedProcess([],0,'')) as call:
            bridge.tick()
            self.assertTrue(bridge.owned)
            self.assertEqual(call.call_count,2)
