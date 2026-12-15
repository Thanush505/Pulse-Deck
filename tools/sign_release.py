"""Sign an existing pair of release artifacts. Never creates a new signing key."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import sys
import zipfile

from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import ec,utils

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from desk import PUBLIC,VERSION

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--key',required=True,type=Path)
    parser.add_argument('--folder',required=True,type=Path)
    parser.add_argument('--bundle',type=Path,help='Windows bundle for in-place updates')
    args=parser.parse_args()
    key=serialization.load_pem_private_key(args.key.read_bytes(),password=None)
    public=key.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)
    if public!=base64.b64decode(PUBLIC):
        parser.error('Signing key does not match the trusted release key.')
    base='PulseDeck-'+VERSION
    files={}
    for suffix in ('-Setup.exe','.apk'):
        path=args.folder/(base+suffix)
        if not path.stat().st_size:
            parser.error('Package is empty')
        files[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    if args.bundle:
        path=args.folder/(base+'-Windows.zip')
        with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as archive:
            for file in sorted(args.bundle.rglob('*')):
                name=file.relative_to(args.bundle).as_posix()
                if not file.is_file() or '__pycache__' in file.parts or file.suffix.lower()=='.exe':
                    continue
                if ('/' not in name and file.suffix in ('.py','.html','.md','.txt','.ico')) or name.startswith('runtime/packages/winrt/windows/devices/') or name.startswith('runtime/packages/winrt_windows_devices_bluetooth'):
                    archive.write(file,name)
        from inplace import check
        raw=path.read_bytes()
        files[path.name]=hashlib.sha256(raw).hexdigest()
        check(raw,files[path.name])
    payload=json.dumps(dict(product='Pulse Deck',version=VERSION,files=files),separators=(',',':'))
    signature=key.sign(payload.encode(),ec.ECDSA(hashes.SHA256()))
    raw=b''.join(n.to_bytes(32,'big') for n in utils.decode_dss_signature(signature))
    target=args.folder/(base+'-release.json')
    target.write_text(json.dumps(dict(payload=payload,signature=base64.b64encode(raw).decode()),indent=2))
    print(target)

if __name__=='__main__':
    main()
