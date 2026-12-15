import datetime as dt
import ipaddress
import ssl
from pathlib import Path


def tls(folder, addresses):
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID
    certfile, keyfile = folder / 'pulse.crt', folder / 'pulse.key'
    now = dt.datetime.now(dt.timezone.utc)
    ips = {ipaddress.ip_address(ip) for ip in addresses}
    if certfile.exists() and keyfile.exists():
        cert = x509.load_pem_x509_certificate(certfile.read_bytes())
        saved = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
        renew = set(saved.get_values_for_type(x509.IPAddress)) != ips or cert.not_valid_after_utc <= now
    else:
        renew = True
    if renew:
        key = ec.generate_private_key(ec.SECP256R1())
        name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, 'Pulse Deck')])
        cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name)
                .public_key(key.public_key()).serial_number(x509.random_serial_number())
                .not_valid_before(now - dt.timedelta(minutes=5))
                .not_valid_after(now + dt.timedelta(days=180))
                .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ip) for ip in ips]), False)
                .sign(key, hashes.SHA256()))
        keyfile.write_bytes(key.private_bytes(serialization.Encoding.PEM,
                            serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
        certfile.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.load_cert_chain(certfile, keyfile)
    return context, cert.fingerprint(hashes.SHA256()).hex(':').upper()


def tray(details, editor, stop, quick, status):
    import center
    import ctypes
    import pystray
    from PIL import Image
    with Image.open(Path(__file__).with_name("PulseDeck.ico")) as source:
        icon = source.ico.getimage((64,64)).convert("RGBA")
    def show():
        ctypes.windll.user32.MessageBoxW(None, details(), 'Pulse Deck', 0)
    def control():
        center.show(status,editor,show,quick)
    menu = pystray.Menu(pystray.MenuItem('Control center', control, default=True),
                        pystray.MenuItem('Open editor', editor), pystray.MenuItem('Connection details', show),
                        pystray.MenuItem('Mute / unmute', lambda: quick('Mute')),
                        pystray.MenuItem('Play / pause', lambda: quick('Play / pause')),
                        pystray.MenuItem('Start / pause focus', lambda: quick('Focus toggle')),
                        pystray.MenuItem('Pause proximity lock · 5 min', lambda: quick('Pause lock')),
                        pystray.MenuItem('Lock PC now', lambda: quick('Lock PC')),
                        pystray.MenuItem('Emergency stop · input and automation', lambda: quick('Disable input')),
                        pystray.MenuItem('Stop screen sharing', lambda: quick('Stop sharing')),
                        pystray.MenuItem('Quit Pulse', stop))
    item = pystray.Icon('Pulse', icon, 'Pulse Deck', menu)
    item.run_detached()
    return item
