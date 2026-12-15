"""Separate loopback-only editor with a process-local capability."""
import base64
import asyncio
import calendar_bridge
import io
import json
import os
from pathlib import Path
import secrets
from updates import Updates
import subprocess
import webbrowser
from aiohttp import web
import qrcode


class Studio:
    def __init__(self, service, addresses, fingerprint):
        self.updates=Updates()
        self.restart=None
        self.installing=False
        self.service = service
        self.welcome = service.mode!="Demo"
        self.secret = secrets.token_urlsafe(32)
        self.fingerprint=fingerprint.replace(':','')[:16]
        self.addresses=list(addresses)
        self.full_fp=fingerprint.replace(':','')
        self.refresh_codes()
        app = web.Application(client_max_size=5000000)
        app.router.add_get('/', self.page)
        app.router.add_post('/studio', self.edit)
        self.runner = web.AppRunner(app, access_log=None)

    def refresh_codes(self):
        self.current_pin=self.service.backend.pin
        self.codes = {}
        for url in self.addresses:
            data = json.dumps([url, self.current_pin, self.full_fp], separators=(',', ':'))
            out = io.BytesIO()
            qrcode.make(data, box_size=6).save(out, format='PNG')
            self.codes[url] = base64.b64encode(out.getvalue()).decode()

    async def start(self):
        await self.runner.setup()
        site = web.TCPSite(self.runner, '127.0.0.1', 0)
        await site.start()
        self.origin = 'http://127.0.0.1:' + str(self.runner.addresses[0][1])
        self.link = self.origin + '/#' + self.secret

    def open(self):
        for key in ('ProgramFiles(x86)', 'ProgramFiles', 'LOCALAPPDATA'):
            edge = Path(os.environ.get(key, '')) / 'Microsoft/Edge/Application/msedge.exe'
            if key in os.environ and edge.is_file():
                subprocess.Popen([str(edge), '--app=' + self.link])
                return
        webbrowser.open(self.link)

    async def page(self, req):
        return web.Response(text=Path(__file__).with_name('studio.html').read_text(encoding='utf8').replace('<!-- productivity -->',Path(__file__).with_name('smart26.html').read_text(encoding='utf8')),
                            content_type='text/html', headers={'X-Frame-Options':'DENY',
                            'Referrer-Policy':'no-referrer','Cache-Control':'no-store'})

    async def edit(self, req):
        if (req.headers.get('Origin') != self.origin or 'http://' + req.host != self.origin or
                not secrets.compare_digest(req.headers.get('Authorization', '').encode(), self.secret.encode())):
            raise web.HTTPForbidden()
        try:
            payload = await req.json()
            if not isinstance(payload, dict):
                raise ValueError()
            if payload=={'browsePC':True}:
                if self.service.mode=='Demo' or os.name!='nt':
                    return web.json_response({'error':'Requires Windows Studio'},status=400)
                import appicons
                try:
                    target=await asyncio.to_thread(appicons.browse)
                    return web.json_response(dict(target=target),headers={'Cache-Control':'no-store'})
                except Exception:
                    return web.json_response({'error':'Use the full path instead'},status=400)
            if set(payload)=={'smart'}:
                try:
                    value=await self.service.worker_call(self.service.backend.studio_smart,payload['smart'])
                    return web.json_response(value,headers={'Cache-Control':'no-store'})
                except Exception:
                    return web.json_response(dict(error='Check settings, permissions and limits'),status=400)
            if set(payload)=={'github'}:
                if payload['github']=='progress':
                    result=self.updates.progress
                elif payload['github']=='status':
                    result=self.updates.status
                elif payload['github']=='check':
                    result=await self.updates.check(force=True)
                else:
                    raise ValueError()
                return web.json_response(dict(result,installedApp=self.restart is not None),headers={'Cache-Control':'no-store'})
            if set(payload)=={'install'}:
                if self.restart is None or self.installing:
                    return web.json_response({'error':'Open the installed Windows app to update.'},status=409)
                self.installing=True
                try:
                    import inplace
                    version=payload['install']
                    release=self.updates.release
                    name,raw=await self.updates.download(version,'inplace')
                    mode='hybrid' if self.service.backend.hybrid else 'usb' if self.service.mode=='Direct USB' else 'wifi'
                    await asyncio.to_thread(inplace.handoff,raw,release[2][name],version,mode)
                except Exception:
                    self.installing=False
                    return web.json_response({'error':'Could not verify or stage the update. Check your connection, free space and installation folder, then retry.'},status=400)
                asyncio.get_running_loop().call_later(1,self.restart)
                return web.json_response({'restarting':True})
            if set(payload)=={'package','version'}:
                if payload['package']!='android':
                    raise ValueError()
                try:
                    name,raw=await self.updates.download(payload['version'],payload['package'])
                except Exception:
                    return web.json_response({'error':'Download verification failed'},status=409)
                return web.Response(body=raw,content_type='application/octet-stream',
                    headers={'Content-Disposition':f'attachment; filename="{name}"','Cache-Control':'no-store'})
            if set(payload)=={'tools'}:
                result=await self.service.worker_call(self.service.backend.tools,payload['tools'])
                return web.json_response(result,headers={'Cache-Control':'no-store'})
            if set(payload)=={'devices'}:
                result=await self.service.worker_call(self.service.backend.manage,payload['devices'])
                if self.current_pin!=self.service.backend.pin:
                    self.refresh_codes()
                self.service.changed.set() if payload['devices'].get('op','list')!='list' else None
                return web.json_response(dict(result,mode=self.service.mode,version='2.6.1',
                    bridge=self.service.bridge.status if self.service.bridge else 'Off',
                    streams=len(self.service.clients),addresses=self.addresses,
                    fingerprint=self.fingerprint),headers={'Cache-Control':'no-store'})
            if set(payload)=={'template'}:
                names={'Command Desk':'Command-Desk.json','Flow':'Flow.json','Everyday':'Everyday.json','Orbit':'Orbit.json','Focus':'Focus.json','Studio Pro':'Studio-Pro.json','Productivity':'Productivity.json','Studio':'Studio-example.json'}
                filename=names[payload['template']]
                return web.json_response(json.loads(Path(__file__).with_name(filename).read_text(encoding='utf8')))
            if set(payload)=={'calendar'}:
                try:
                    req=payload['calendar']
                    if 'events' in req:
                        count=await self.service.worker_call(calendar_bridge.import_items,self.service.backend.planner,req['events'])
                        self.service.changed.set()
                        return web.json_response({'added':count})
                    text=await calendar_bridge.public_calendar(req['public']) if 'public' in req else req['ics']
                    rows=await asyncio.to_thread(calendar_bridge.upcoming,text)
                    return web.json_response({'events':rows},headers={'Cache-Control':'no-store'})
                except Exception:
                    return web.json_response({'error':'Calendar import failed'},status=400)
            if set(payload)=={'planner'}:
                req=payload['planner']
                if not isinstance(req,dict):
                    raise ValueError()
                planner=self.service.backend.planner
                if 'op' in req:
                    await self.service.worker_call(planner.change,req,True)
                    self.service.changed.set()
                result=await self.service.worker_call(planner.settings,req)
                return web.json_response(result,headers={'Cache-Control':'no-store'})
            if set(payload) == {'obs'}:
                password = payload['obs']
                if password is not None and (not isinstance(password, str) or len(password)>256):
                    raise ValueError()
                await self.service.worker_call(setattr,self.service.backend.controls,'obs_password',password)
                return web.json_response({'enabled':password is not None})
            status, data = await self.service.worker_call(self.service.backend.edit, payload)
            if payload and status == 200:
                self.service.changed.set()
            welcome=self.welcome and data['revision']==0 and not payload
            if welcome:
                self.welcome=False
            return web.json_response(dict(data, welcome=welcome, codes=self.codes, fingerprint=self.fingerprint, pin=self.service.backend.pin),
                                     status=status, headers={'Cache-Control':'no-store'})
        except (KeyError, TypeError, AttributeError, ValueError, RecursionError):
            return web.json_response({'error':'Check tile settings, action names and macro steps.'},status=400)
