"""Small, explicit set of Windows display operations."""
import re

MOVES={'left':[91,16,37],'right':[91,16,39],'project':[91,80],
       'snap-left':[91,37],'snap-right':[91,39],'maximize':[91,38],'restore-down':[91,40] }


def apply(controls,body):
    if body in MOVES:
        if not controls.demo:
            controls.shortcut(MOVES[body])
        return {'project':'Projection menu','left':'Move window left','right':'Move window right',
                'snap-left':'Snap left','snap-right':'Snap right','maximize':'Maximize','restore-down':'Restore or minimize'}[body]
    if not re.fullmatch(r'brightness=(?:[1-9][0-9]|100)',body):
        raise ValueError()
    level=int(body.split('=')[1])
    if not controls.demo:
        try:
            from comtypes.client import CoGetObject
            service=CoGetObject(r'winmgmts:\\.\root\WMI',dynamic=True)
            monitors=service.ExecQuery('SELECT * FROM WmiMonitorBrightnessMethods WHERE Active = TRUE')
            changed=False
            for monitor in monitors:
                if monitor.WmiSetBrightness(0,level) in (0,None):
                    changed=True
            if not changed:
                return 'Brightness unavailable on this display'
        except Exception:
            return 'Brightness unavailable on this display'
    return f'Brightness {level}%'
