"""Pulse 2.6.2. All PC actions and database work run in order on one thread."""
import argparse
import asyncio
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import socket
import subprocess
import tempfile

from aiohttp import web, WSMsgType
import psutil
from backend import Backend
from bridge import Bridge
from studio import Studio
from desktop import tls, tray

PAGE = Path(__file__).with_name('index.html').read_bytes()


def same_origin(req):
    ip, port = req.transport.get_extra_info('sockname')[:2]
    authority = f'{ip}:{port}'
    return req.host == authority and req.headers.get('Origin') == f'{req.scheme}://{authority}'


class Service:
    def __init__(self, path, demo):
        self.worker = ThreadPoolExecutor(max_workers=1)
        self.backend = self.worker.submit(Backend, path, demo).result()
        self.clients = {}
        self.bridge = None
        self.mode="Demo" if demo else "Wi-Fi"
        self.changed = asyncio.Event()
        self.app = web.Application(client_max_size=4096)
        self.app.router.add_get('/', self.page)
        self.app.router.add_get('/live', self.live)
        self.app.router.add_post('/{route}', self.post)
        self.app.cleanup_ctx.append(self.lifecycle)
        self.app.on_shutdown.append(self.shutdown)

    async def lifecycle(self, app):
        smart=asyncio.create_task(self.smart_loop())
        scheduler=asyncio.create_task(self.schedule_loop())
        task = asyncio.create_task(self.push())
        yield
        task.cancel()
        scheduler.cancel()
        smart.cancel()
        await asyncio.gather(task,scheduler,smart, return_exceptions=True)
        await self.worker_call(self.backend.smart_stop)
        if self.backend.guard.watcher:
            try:
                await self.worker_call(self.backend.guard.watcher.stop)
            except Exception:
                pass
        self.worker.submit(self.backend.db.close).result()
        self.worker.shutdown()

    async def smart_loop(self):
        while True:
            try:
                await self.worker_call(self.backend.smart_tick)
            except Exception:
                print('Productivity monitor paused for one cycle')
            await asyncio.sleep(.12)

    async def schedule_loop(self):
        while True:
            try:
                if await self.worker_call(self.backend.tick):
                    self.changed.set()
            except Exception:
                print('Schedule check failed')
            await asyncio.sleep(5)

    async def shutdown(self, app):
        await asyncio.gather(*(client.close(code=1001) for client in list(self.clients)))

    async def worker_call(self, fn, *args):
        return await asyncio.get_running_loop().run_in_executor(self.worker, fn, *args)

    async def call(self, route, token, body):
        return await asyncio.get_running_loop().run_in_executor(
            self.worker, self.backend.request, route, token, body)

    async def page(self, req):
        return web.Response(body=PAGE, content_type='text/html', headers={
            'Cache-Control': 'no-store', 'X-Frame-Options': 'DENY',
            'Referrer-Policy': 'no-referrer', 'X-Content-Type-Options': 'nosniff'})

    async def post(self, req):
        if not same_origin(req) or req.headers.get('X-Deck') != '1':
            raise web.HTTPForbidden()
        if req.path=='/smart':
            if not req.secure:
                raise web.HTTPForbidden()
            req=req.clone(client_max_size=400000)
        if req.path=='/upload':
            if not req.secure or not await self.worker_call(self.backend.inbox.ready,self.backend.devices.online,req.headers.get('Authorization','')):
                raise web.HTTPForbidden()
            req=req.clone(client_max_size=2800000)
        try:
            body = (await req.read()).decode()
        except UnicodeError:
            raise web.HTTPBadRequest()
        if req.path in ('/remember','/challenge','/resume','/text','/preview','/arrange','/compose') and not req.secure:
            raise web.HTTPForbidden()
        route='Loopback' if req.remote=='127.0.0.1' else 'LAN'
        transport=route+(' · TLS' if req.secure else ' · HTTP')
        status,data=await self.worker_call(self.backend.request,req.path,req.headers.get('Authorization',''),
                                            body,transport,req.headers.get('X-Pulse-Command',''))
        if status==200 and 'design' in data and req.path in ('/run','/mixer','/task','/display','/timer') and req.headers.get('X-Pulse-Revision')==str(data['revision']):
            data={k:v for k,v in data.items() if k not in ('layouts','design','actions')}
            data['compact']=True
        if status == 200 and req.path in ('/run','/timer','/arrange','/compose','/task','/layouts','/logout','/mixer') and body!='state':
            self.changed.set()
        return web.json_response(data, status=status, headers={'Cache-Control': 'no-store'})

    async def live(self, req):
        if not same_origin(req):
            raise web.HTTPForbidden()
        ws = web.WebSocketResponse(heartbeat=15, max_msg_size=256)
        await ws.prepare(req)
        try:
            msg = await ws.receive(timeout=5)
            if msg.type != WSMsgType.TEXT or (await self.call('/run', msg.data, 'state'))[0] != 200:
                await ws.close(code=4001)
                return ws
            self.clients[ws] = msg.data
            self.changed.set()
            async for _ in ws:
                break
        except asyncio.TimeoutError:
            await ws.close()
        finally:
            self.clients.pop(ws, None)
        return ws

    async def push(self):
        while True:
            try:
                await asyncio.wait_for(self.changed.wait(), timeout=1.5)
            except asyncio.TimeoutError:
                pass
            self.changed.clear()
            batch=list(self.clients.items())
            if not batch:
                continue
            try:
                active, payload=await self.worker_call(self.backend.broadcast,[token for _,token in batch])
            except Exception:
                continue

            async def deliver(ws,token):
                try:
                    if token not in active:
                        await ws.close(code=4001)
                    else:
                        await asyncio.wait_for(ws.send_str(payload),timeout=2)
                except Exception:
                    self.clients.pop(ws,None)
                    await ws.close()
            await asyncio.gather(*(deliver(ws,t) for ws,t in batch))


async def main(args):
    if args.demo:
        folder = Path(tempfile.mkdtemp())
    else:
        folder = Path(os.environ['LOCALAPPDATA']) / 'PulseDeck'
        folder.mkdir(exist_ok=True)
    local = args.demo or args.usb
    ips = {'127.0.0.1'}
    if not local:
        ips.update(a.address for rows in psutil.net_if_addrs().values() for a in rows
                   if a.family == socket.AF_INET and a.address != '0.0.0.0')
    secure = not local or args.tls
    context, fingerprint = tls(folder, ips) if secure else (None, '')
    service = Service(':memory:' if args.demo else folder / 'pulse.sqlite3', args.demo)
    service.mode='Demo' if args.demo else 'Direct USB' if args.usb else 'Auto USB + Wi-Fi' if args.hybrid else 'Wi-Fi / tethering'
    service.backend.hybrid=args.hybrid
    stop_bridge=asyncio.Event()
    bridge_task=None
    runner = web.AppRunner(service.app, access_log=None)
    await runner.setup()
    updater = usb = icon = studio = announcer = None
    try:
        site = web.TCPSite(runner, '127.0.0.1' if local else '0.0.0.0', 8766, ssl_context=context)
        await site.start()
        if not local:
            try:
                from discovery import advertise
                announcer=await advertise(ips,fingerprint)
            except Exception:
                print('Discovery unavailable. Use QR pairing.')
        if args.hybrid:
            service.bridge=Bridge()
            bridge_task=asyncio.create_task(service.bridge.run(stop_bridge))
        if args.usb:
            subprocess.run(['adb', '-d', 'reverse', '--no-rebind', 'tcp:8766', 'tcp:8766'], check=True, timeout=30)
            usb = True
        scheme = 'https' if secure else 'http'
        addresses = '\n'.join(f'{scheme}://{ip}:8766' for ip in sorted(ips))
        if fingerprint:
            addresses += '\nCertificate SHA-256:\n' + fingerprint
        urls = [f'{scheme}://{ip}:8766' for ip in sorted(ips) if local or ip != '127.0.0.1']
        studio = Studio(service, urls, fingerprint)
        await studio.start()
        def details():
            return 'Pairing code: ' + service.backend.pin + '\n' + addresses
        print(details(), flush=True)
        if args.demo:
            print(studio.link, flush=True)
        elif not args.tray:
            studio.open()
        quit_event = asyncio.Event()
        if not args.demo:
            import inplace
            try:
                inplace.installed()
                studio.restart=quit_event.set
            except (ValueError,KeyError):
                pass
        loop = asyncio.get_running_loop()
        if not args.demo:
            async def quick(action):
                await service.worker_call(service.backend.quick,action)
                service.changed.set()
            def status():
                bridge=service.bridge.status if service.bridge else 'Off'
                return f'{service.mode}   ·   {len(service.backend.sessions)} open sessions\nUSB bridge   ·   {bridge}'
            icon = tray(details,studio.open,lambda: loop.call_soon_threadsafe(quit_event.set),
                        lambda action: asyncio.run_coroutine_threadsafe(quick(action),loop),status)
            service.backend.guard.notify=icon.notify
            updater=asyncio.create_task(studio.updates.monitor(icon))
        await quit_event.wait()
    finally:
        if updater:
            updater.cancel()
            await asyncio.gather(updater,return_exceptions=True)
        if bridge_task:
            stop_bridge.set()
            await bridge_task
        if announcer:
            await announcer.async_close()
        if studio:
            await studio.runner.cleanup()
        await runner.cleanup()
        if icon:
            icon.stop()
        if usb:
            subprocess.run(['adb', '-d', 'reverse', '--remove', 'tcp:8766'], timeout=10)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--demo', action='store_true')
    mode.add_argument('--hybrid',action='store_true')
    mode.add_argument('--usb', action='store_true')
    parser.add_argument('--tray',action='store_true')
    parser.add_argument('--tls', action='store_true')
    args = parser.parse_args()
    if not args.demo and os.name != 'nt':
        parser.error('Use --demo outside Windows.')
    try:
        asyncio.run(main(args))
    except KeyboardInterrupt:
        pass
