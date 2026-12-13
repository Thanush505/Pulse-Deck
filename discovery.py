"""Publish only the service address and public TLS fingerprint on the LAN."""
import socket
from zeroconf import IPVersion, ServiceInfo
from zeroconf.asyncio import AsyncZeroconf

TYPE='_pulsedeck._tcp.local.'


async def advertise(ips, fingerprint):
    addresses=[ip for ip in sorted(ips) if not ip.startswith(('127.', '169.254.'))]
    if not addresses or not fingerprint:
        return None
    host=AsyncZeroconf(interfaces=addresses,ip_version=IPVersion.V4Only)
    try:
        for n,ip in enumerate(addresses):
            label='Pulse-'+fingerprint.replace(':','')[:8]+'-'+str(n+1)
            info=ServiceInfo(TYPE,label+'.'+TYPE,addresses=[socket.inet_aton(ip)],port=8766,
                             properties={'sha256':fingerprint.replace(':','')},server=label+'.local.')
            await host.async_register_service(info,allow_name_change=True)
        return host
    except Exception:
        await host.async_close()
        raise
