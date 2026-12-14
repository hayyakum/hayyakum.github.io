#!/usr/bin/env python3
"""Make every «أضفه للتقويم» button work on iPhone.

Google's calendar link (calendar.google.com/calendar/render?action=TEMPLATE...) opens
Google's marketing page on iPhone when the guest is not signed in to Google in that
browser, or inside WhatsApp's in-app browser. So for each page this script:

  1. writes invite.ics next to the page (a standard calendar file: title, time in UTC,
     place, map link, and a reminder one day before). iPhone/iPad/Mac open it with the
     native "Add to Calendar" sheet;
  2. points the button at invite.ics, keeps the Google link in data-gcal, and adds a tiny
     script that switches back to Google only on Android (where it opens the Calendar app).

Run it after building or editing an invitation:
    python3 tools/add-ics.py rashid-rawaa/index.html        # one page
    python3 tools/add-ics.py                                  # every page in the repo
Optional: --loc "قاعة الزاهية، دبي" sets the place when the Google link has none.
It is safe to run again: pages already converted are refreshed, not duplicated.
"""
import re, sys, os, glob, html, argparse
from urllib.parse import urlsplit, parse_qs
from datetime import datetime, timezone

GCAL = re.compile(r'href="(https://calendar\.google\.com/calendar/render\?[^"]+)"')
DONE = re.compile(r'href="invite\.ics" data-gcal="([^"]+)"')
MAPS = re.compile(r'href="(https://www\.google\.com/maps/[^"]+|https://maps\.app\.goo\.gl/[^"]+|https://goo\.gl/maps/[^"]+)"')
SCRIPT = ('<script>/* calendar: invite.ics everywhere, Google Calendar only on Android */'
          'if(/Android/i.test(navigator.userAgent))document.querySelectorAll("a[data-gcal]")'
          '.forEach(a=>a.href=a.dataset.gcal)</script>')

def esc(t):
    return t.replace('\\', '\\\\').replace(';', r'\;').replace(',', r'\,').replace('\n', r'\n')

def fold(line):
    out, cur = [], b''
    for ch in line:
        c = ch.encode('utf-8')
        if len(cur) + len(c) > (75 if not out else 74):
            out.append(cur); cur = b''
        cur += c
    out.append(cur)
    return b'\r\n '.join(out).decode('utf-8')

def ics(summary, start, end, location, url, uid, stamp):
    rows = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Hayyakum//Invitation//AR', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
            'BEGIN:VEVENT', 'UID:' + uid, 'DTSTAMP:' + stamp, 'DTSTART:' + start, 'DTEND:' + end, 'SUMMARY:' + esc(summary)]
    if location: rows.append('LOCATION:' + esc(location))
    if url:
        rows.append('URL:' + url)
        rows.append('DESCRIPTION:' + esc('الموقع على الخريطة: ' + url))
    rows += ['BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + esc(summary), 'TRIGGER:-P1D', 'END:VALARM',
             'END:VEVENT', 'END:VCALENDAR']
    return '\r\n'.join(fold(r) for r in rows) + '\r\n'

def convert(path, loc=None):
    page = open(path, encoding='utf-8').read()
    m = DONE.search(page) or GCAL.search(page)
    if not m: return False
    gurl = html.unescape(m.group(1))
    q = parse_qs(urlsplit(gurl).query)
    summary = q.get('text', ['دعوة'])[0]
    start, end = q['dates'][0].split('/')
    location = q.get('location', [loc or ''])[0] or (loc or '')
    mp = MAPS.search(page); mapurl = html.unescape(mp.group(1)) if mp else ''
    d = os.path.dirname(os.path.abspath(path))
    slug = os.path.relpath(d, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(os.sep, '-')
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    old = os.path.join(d, 'invite.ics')
    if os.path.exists(old):                       # keep the stamp (and a place set earlier) so re-runs don't churn the file
        prev = open(old, encoding='utf-8').read().replace('\r\n ', '')
        s = re.search(r'DTSTAMP:(\S+)', prev); stamp = s.group(1) if s else stamp
        l = re.search(r'LOCATION:(.+)', prev)
        if not location and l: location = l.group(1).strip().replace(r'\,', ',').replace(r'\;', ';')
    with open(old, 'w', encoding='utf-8', newline='') as f:
        f.write(ics(summary, start, end, location, mapurl, f'{slug}-{start}@hayyakum.net', stamp))
    # every Google calendar link on the page -> invite.ics (+ Google kept for Android)
    page = GCAL.sub(lambda g: f'href="invite.ics" data-gcal="{g.group(1)}"', page)
    if 'a[data-gcal]' not in page:
        page = page.replace('</body>', SCRIPT + '\n</body>', 1)
    open(path, 'w', encoding='utf-8').write(page)
    return True

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('pages', nargs='*'); ap.add_argument('--loc')
    a = ap.parse_args()
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pages = a.pages or sorted(set(glob.glob(os.path.join(root, '*/index.html')) + glob.glob(os.path.join(root, 'n/**/index.html'), recursive=True)))
    for p in pages:
        if convert(p, a.loc): print('calendar ->', os.path.relpath(p, root))
