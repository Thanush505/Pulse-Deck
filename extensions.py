"""Load declarative, PC-owner-defined action packs. No network-supplied code."""
import json
import re
from pathlib import Path
from controls import actions

MODS = {'ctrl': 17, 'alt': 18, 'shift': 16, 'win': 91}
KEYS = {chr(k).lower(): k for k in [*range(65, 91), *range(48, 58)]}
KEYS.update({f'f{i}': 111 + i for i in range(1, 13)})
KEYS.update(tab=9, space=32, left=37, up=38, right=39, down=40)


def chord(text):
    *mods, key = text.lower().split('+')
    if (not mods or len(set(mods)) != len(mods) or key not in KEYS
            or any(m not in MODS for m in mods)):
        raise ValueError(f'Invalid shortcut {text}')
    return [MODS[m] for m in mods] + [KEYS[key]]


def targets(step):
    if type(step) is int:
        return ()
    if isinstance(step,str):
        return (step,)
    if (not isinstance(step,dict) or set(step)!={'app','yes','no'}
            or not all(isinstance(x,str) for x in step.values())
            or not re.fullmatch(r'[a-z0-9_. -]{1,60}\.exe',step['app'])):
        raise ValueError('Invalid decision')
    return step['yes'],step['no']


class Packs:
    def __init__(self, directory=Path(__file__).with_name('plugins'), extra=None, rules=None, recorded=None):
        self.guards={}
        self.rules=rules or {}
        self.shortcuts, self.macros, self.profiles = {}, {}, {}
        self.names = list(actions)
        for path in sorted(directory.glob('*.json')):
            data = json.loads(path.read_text(encoding='utf-8-sig'))
            if set(data) - {'shortcuts', 'macros', 'profiles'}:
                raise ValueError(f'Unknown field in {path}')
            for field, target in [('shortcuts', self.shortcuts), ('macros', self.macros)]:
                for label, value in data.get(field, {}).items():
                    if label in self.names or not re.fullmatch(r'[\w][\w &-]{0,23}', label) or label == 'state':
                        raise ValueError(f'Invalid or duplicate label: {label}')
                    self.names.append(label)
                    target[label] = chord(value) if field == 'shortcuts' else value
            for exe, profile in data.get('profiles', {}).items():
                if profile not in ('Work', 'Writing'):
                    raise ValueError(f'Invalid profile for {exe}')
                self.profiles[exe.lower()] = int(profile == 'Writing')
        for label,combination in (recorded or {}).items():
            if (label in self.names or label in ('state','__proto__') or not re.fullmatch(r'[\w][\w &-]{0,23}',label)
                    or not isinstance(combination,str) or len(combination)>64):
                raise ValueError()
            self.shortcuts[label]=chord(combination)
            self.names.append(label)
        for label, steps in (extra or {}).items():
            if label in self.names or not re.fullmatch(r'[\w][\w &-]{0,23}', label) or label == 'state':
                raise ValueError('Invalid macro name')
            self.names.append(label)
            self.macros[label] = steps
        for label, steps in self.macros.items():
            if not isinstance(steps, list) or not 1 <= len(steps) <= 12:
                raise ValueError(f'Invalid macro {label}')
            delays = [x for x in steps if type(x) is int]
            if (len(delays) == len(steps) or sum(delays) > 2000
                    or any(x < 0 for x in delays)
                    or any(a not in actions + list(self.shortcuts) for x in steps for a in targets(x))):
                raise ValueError(f'Invalid steps in {label}')

        for name,rule in self.rules.items():
            if name not in (extra or {}) or not isinstance(rule,dict) or set(rule) not in ({'app','repeat'},{'app','repeat','otherwise'},{'app','repeat','otherwise','guard'}):
                raise ValueError()
            if rule.get('otherwise','') not in ['']+actions+list(self.shortcuts):
                raise ValueError()
            app,repeat=rule['app'],rule['repeat']
            if type(repeat) is not int or not 1<=repeat<=5 or not isinstance(app,str):
                raise ValueError()
            if app and not re.fullmatch(r'[a-z0-9_. -]{1,60}\.exe',app):
                raise ValueError()
            if 'guard' in rule and (rule['guard'] is not True or not app):
                raise ValueError()
            steps=self.macros[name]
            if len(steps)*repeat>24 or sum(x for x in steps if type(x) is int)*repeat>2000:
                raise ValueError()
            if repeat>1 and any(a.startswith(('OBS ','Spotify ')) for x in steps for a in targets(x)):
                raise ValueError()
