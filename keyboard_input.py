"""Modifiers are latched on the phone. Every PC chord releases within one request."""
from exchange import type_text, checked

KEYS={c:ord(c) for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'}
KEYS.update({'F'+str(i):111+i for i in range(1,13)})
KEYS.update({'Num'+str(i):96+i for i in range(10)})
KEYS.update(dict(Tab=9,Esc=27,Space=32,Enter=13,Back=8,Del=46,Home=36,End=35,Up=38,
                 Down=40,Left=37,Right=39,PgUp=33,PgDn=34,Insert=45,Mute=173,VolUp=175,
                 VolDown=174,Next=176,Prev=177,Play=179,Stop=178,Plus=107,Minus=109,
                 Divide=111,Times=106,Decimal=110))
KEYS.update(dict(zip(';=,-./\x60[\\]\'',[186,187,188,189,190,191,192,219,220,221,222])))
MODS=dict(Ctrl=17,Alt=18,Win=91,Shift=16)


def keyboard(controls,r):
    if r.get('op')=='type':
        value=checked(r['text'],True)
        if not controls.demo:
            type_text(value)
    elif r.get('op')=='key':
        mods=r['mods']
        if not isinstance(mods,list) or len(mods)>4 or len(set(mods))!=len(mods):
            raise ValueError()
        combo=[MODS[k] for k in mods]+[KEYS[r['key']]]
        if not controls.demo:
            controls.shortcut(combo)
    else:
        raise ValueError()
    return dict(ok=True)
