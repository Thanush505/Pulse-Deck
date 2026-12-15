"""Icon packs contain only named image data, never filesystem entries."""
import design


def check(entries):
    if not isinstance(entries,list) or not 1<=len(entries)<=80:
        raise ValueError()
    result=[]
    for item in entries:
        name=item['name']
        if not isinstance(name,str) or not name.isprintable() or not 1<=len(name)<=60 or any(c in name for c in ('/','\\','..')):
            raise ValueError()
        design.image(item['image'],False)
        result.append(dict(name=name,image=item['image']))
    return result
