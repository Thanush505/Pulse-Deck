"""Ordered page rules. Rules never dispatch commands."""
import re


def validate_rules(rules, pages):
    if not isinstance(rules,list) or len(rules)>16:
        raise ValueError()
    for rule in rules:
        if not isinstance(rule,dict) or set(rule)!={'when','value','page'}:
            raise ValueError()
        page,kind,value=rule['page'],rule['when'],rule['value']
        if type(page)!=int or not 0<=page<len(pages):
            raise ValueError()
        if kind=='hours':
            if not isinstance(value,str) or not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d-(?:[01]\d|2[0-3]):[0-5]\d',value) or value[:5]==value[6:]:
                raise ValueError()
        elif kind in ('cpu','ram','battery'):
            if type(value)!=int or not 1<=value<=100:
                raise ValueError()
        elif kind not in ('focus','break','charging') or value is not None:
            raise ValueError()


def choose(rules,metrics,focus,now,default):
    return resolve(rules,metrics,focus,now,default)[0]


def resolve(rules,metrics,focus,now,default):
    for rule in rules:
        kind,value=rule['when'],rule['value']
        if kind=='hours':
            start,end=value.split('-')
            match=start<=now<end if start<end else now>=start or now<end
        elif kind in ('cpu','ram'):
            match=metrics[kind]>=value
        elif kind=='battery':
            match=metrics.get('battery') is not None and metrics['battery']<=value
        elif kind=='charging':
            match=metrics.get('charging')
        else:
            match=focus['running'] and (focus['phase']=='Focus')==(kind=='focus')
        if match:
            return rule['page'],kind
    return default,None
