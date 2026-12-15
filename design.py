"""Dashboard schema upgrades and asset limits."""
import re
import triggers
import base64
from io import BytesIO
from PIL import Image


def upgrade(style):
    style.setdefault('profiles',{})
    style.setdefault('triggers',[])
    style.setdefault('gap',8)
    style.setdefault('theme','Dark')
    style.setdefault('radial',['Copy','Paste','Undo','Save','Find','Select all'])
    style.setdefault('recorded',{})
    style.setdefault('installed',[])
    style.setdefault('rules',{})
    style.setdefault('pages', ['Work','Writing'])
    style.setdefault('wallpaper','')
    style.setdefault('assets', {})
    for row in style['tiles']:
        x=y=0
        for tile in row:
            w=tile['size']*4
            if x+w>12:
                y+=4
                x=0
            tile.setdefault('rect',[x,y,w,4])
            tile.setdefault('radius',16)
            tile.setdefault('double','')
            tile.setdefault('hold','')
            tile.setdefault('channel','')
            x+=w
            for field, value in dict(kind='Action',target=0,animation='None',image='',label='').items():
                tile.setdefault(field, value)
    return style


def image(value, wallpaper):
    if not isinstance(value, str):
        raise ValueError()
    header, data = value.split(',', 1)
    formats = {'data:image/png;base64':'PNG','data:image/gif;base64':'GIF',
               'data:image/jpeg;base64':'JPEG'}
    if header not in formats or (not wallpaper and formats[header]=='JPEG'):
        raise ValueError()
    try:
        raw = base64.b64decode(data, validate=True)
        if len(raw) > (1200000 if wallpaper else 256000):
            raise ValueError()
        with Image.open(BytesIO(raw), formats=[formats[header]]) as pic:
            if max(pic.size) > (2048 if wallpaper else 384):
                raise ValueError()
            for index in range(61):
                try:
                    pic.seek(index)
                except EOFError:
                    break
                if index >= (36 if wallpaper else 60) or pic.width*pic.height*(index+1)>(12000000 if wallpaper else 4500000):
                    raise ValueError()
                pic.load()
    except Exception as exc:
        raise ValueError('Invalid picture or image too large') from exc


def validate(style):
    upgrade(style)
    if style['theme'] not in ('Light','Dark','Glass'):
        raise ValueError()
    if not isinstance(style['rules'],dict) or set(style) != {'radial','triggers','gap','profiles','theme','installed','recorded','rules','background','accent','macros','tiles','assets','pages','wallpaper'}:
        raise ValueError()
    if type(style['gap'])!=int or not 0<=style['gap']<=18:
        raise ValueError()
    pages = style['pages']
    if (not isinstance(pages,list) or not 2<=len(pages)<=8 or pages[:2]!=['Work','Writing']
            or any(not isinstance(n,str) or not n.strip() or len(n)>20 for n in pages)
            or len(set(pages)) != len(pages)):
        raise ValueError()
    triggers.validate_rules(style['triggers'],pages)
    profiles=style['profiles']
    if not isinstance(profiles,dict) or len(profiles)>64:
        raise ValueError()
    for app,page in profiles.items():
        if not re.fullmatch(r'[a-z0-9_. -]{1,60}\.exe',app) or type(page)!=int or not 0<=page<len(pages):
            raise ValueError()
    assets = style['assets']
    if not isinstance(assets,dict) or len(assets)>433:
        raise ValueError()
    refs = set()
    if style['wallpaper']:
        refs.add(style['wallpaper'])
    for row in style['tiles']:
        cells=set()
        for t in row:
            if not isinstance(t['rect'],list) or len(t['rect'])!=4 or any(type(n) is not int for n in t['rect']):
                raise ValueError()
            x,y,w,h=t['rect']
            if not (0<=x and 0<=y and w>=3 and 3<=h<=10 and x+w<=12 and y+h<=96):
                raise ValueError()
            area={(a,b) for a in range(x,x+w) for b in range(y,y+h)}
            if cells.intersection(area):
                raise ValueError()
            cells.update(area)
            if not isinstance(t['channel'],str) or len(t['channel'])>100:
                raise ValueError()
            if type(t['radius'])!=int or not 0<=t['radius']<=60:
                raise ValueError()
            states=t.get('states',{})
            if not isinstance(states,dict) or not set(states)<={'active','inactive','pressed','enabled','disabled'}:
                raise ValueError()
            for value in states.values():
                if not isinstance(value,str) or not value:
                    raise ValueError()
                refs.add(value)
            if t.get('finish','flat') not in ('flat','fade','edge','stripe') or not re.fullmatch('#[a-fA-F0-9]{6}',t.get('tint','#ffffff')):
                raise ValueError()
            if (set(t)-{'states','finish','tint'} != {'radius','double','hold','rect','channel','icon','size','color','kind','target','animation','image','label'}
                    or t['kind'] not in ('Workspace','Clipboard','Touchpad','Keyboard','Proximity','Action','Displays','Mic level','Now playing','Alerts','Radial','Folder','CPU','RAM','GPU','Disk','Network','Overdue','Clock','Countdown','Master dial','Fader','Volume','Tasks','Calendar','Pomodoro','App audio','Battery')
                    or t['animation'] not in ('None','Glow','Float')
                    or type(t['target']) is not int or not 0<=t['target']<len(pages)
                    or not isinstance(t['label'],str) or len(t['label'])>24
                    or not isinstance(t['image'],str)):
                raise ValueError()
            if t['image']:
                refs.add(t['image'])
    if set(assets)!=refs or not isinstance(style['wallpaper'],str):
        raise ValueError()
    for key,value in assets.items():
        if not key.isalnum() or len(key)>48:
            raise ValueError()
        image(value, key==style['wallpaper'])
