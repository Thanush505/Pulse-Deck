"""Build a declarative Pulse Deck plugin with the same validator used by Studio."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copyfile
from extensions import Packs


class Pack:
    def __init__(self):
        self.data=dict(shortcuts={},macros={},profiles={})

    def shortcut(self,name,chord):
        self.data['shortcuts'][name]=chord
        return self

    def workflow(self,name,*steps):
        self.data['macros'][name]=list(steps)
        return self

    def profile(self,exe,page):
        self.data['profiles'][exe]=page
        return self

    @staticmethod
    def decision(app,yes,no):
        return dict(app=app.lower(),yes=yes,no=no)

    def export(self,path):
        payload=json.dumps(self.data,indent=2,ensure_ascii=False)
        validate(payload)
        with Path(path).open('x',encoding='utf-8') as stream:
            stream.write(payload)


def validate(payload):
    with TemporaryDirectory() as folder:
        root=Path(folder)
        for i,src in enumerate(Path(__file__).with_name('plugins').glob('*.json')):
            copyfile(src,root/f'{i}.json')
        (root/'candidate.json').write_text(payload,encoding='utf-8')
        Packs(directory=root)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Validate a new action pack against installed source plugins')
    parser.add_argument('candidate',type=Path)
    args=parser.parse_args()
    validate(args.candidate.read_text(encoding='utf-8-sig'))
    print('Valid pack')
