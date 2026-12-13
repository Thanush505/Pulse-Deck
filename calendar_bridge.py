"""User-initiated calendar import. Only public Google IDs or local ICS text."""
from datetime import datetime, date, timedelta, time
from urllib.parse import quote
import re

from aiohttp import ClientSession, ClientTimeout
from icalendar import Calendar
import recurring_ical_events


async def public_calendar(identifier):
    if not isinstance(identifier, str) or not re.fullmatch(r'[\w.+#-]{1,160}@[\w.-]{1,100}', identifier):
        raise ValueError('Enter a public calendar ID')
    url = 'https://calendar.google.com/calendar/ical/' + quote(identifier, safe='') + '/public/basic.ics'
    async with ClientSession(timeout=ClientTimeout(total=12)) as client:
        async with client.get(url, allow_redirects=False) as result:
            if result.status != 200:
                raise ValueError('Calendar unavailable')
            data=bytearray()
            async for chunk in result.content.iter_chunked(65536):
                data.extend(chunk)
                if len(data)>2000000:
                    raise ValueError('Calendar too large')
            return bytes(data)


def upcoming(text, today=None):
    today=today or date.today()
    if not isinstance(text,(bytes,str)) or len(text)>2000000:
        raise ValueError()
    cal=Calendar.from_ical(text)
    if cal.name!='VCALENDAR':
        raise ValueError()
    # Limit expansion to ordinary calendar frequencies.
    for event in cal.walk('VEVENT'):
        if 'RRULE' in event:
            rule=event['RRULE']
            if rule['FREQ'][0] not in ('DAILY','WEEKLY','MONTHLY','YEARLY') or any(k in rule for k in ('BYHOUR','BYMINUTE','BYSECOND')):
                raise ValueError()
    end=today+timedelta(days=60)
    rows=set()
    for event in recurring_ical_events.of(cal).between(today,end):
        if str(event.get('STATUS','')).upper()=='CANCELLED':
            continue
        start=event.decoded('DTSTART')
        if not isinstance(start,datetime):
            start=datetime.combine(start,time.min)
        elif start.tzinfo:
            start=start.astimezone()
        if today<=start.date()<end:
            title=str(event.get('SUMMARY') or 'Calendar event').strip()[:90]
            rows.add((start.strftime('%Y-%m-%dT%H:%M'),title or 'Calendar event'))
    return [dict(due=d,title=t) for d,t in sorted(rows)[:64]]


def import_items(planner, entries):
    if not isinstance(entries,list) or len(entries)>64:
        raise ValueError()
    existing={(r['due'],r['title']) for r in planner.items() if r['kind']=='Event'}
    before=len(existing)
    values=[]
    for row in entries:
        title,due=row['title'],row['due']
        if (not isinstance(title,str) or not title.strip() or len(title)>90
                or not isinstance(due,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d',due)):
            raise ValueError()
        datetime.fromisoformat(due)
        if (due,title) not in existing:
            existing.add((due,title))
            values.append((title,due))
    if len(planner.items())+len(values)>64:
        raise ValueError()
    with planner.db:
        planner.db.executemany("INSERT INTO agenda(kind,title,due,done) VALUES('Event',?,?,0)",values)
    return len(existing)-before
