#!/usr/bin/env python3
"""ZKBioTime -> attendance dashboard sync.  Python 3.8+, no extra packages.

Reads punches from the ZKBioTime API on this PC, keeps each employee's FIRST and LAST punch of
every day, and sends them to the dashboard.  Run every 10 minutes with Windows Task Scheduler.

  python zk_sync.py --discover   shows what ZKBioTime returns (no data is sent)
  python zk_sync.py --dry-run    shows the rows that would be sent (no data is sent)
  python zk_sync.py              sends the last DAYS days to the dashboard
  python zk_sync.py --days 90    same, but for the last 90 days (use once at the start to fill 3 months)
"""
import configparser, json, os, sys, urllib.request, urllib.error, urllib.parse
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
cfg = configparser.ConfigParser()
if not cfg.read(os.path.join(HERE, 'zk_sync.ini'), encoding='utf-8'):
    sys.exit('zk_sync.ini not found next to this script. Copy zk_sync.ini.example to zk_sync.ini and fill it in.')
Z, D = cfg['zkbiotime'], cfg['dashboard']
BASE = Z['url'].rstrip('/')
DAYS = int(cfg.get('options', 'days', fallback='3'))
if '--days' in sys.argv: DAYS = int(sys.argv[sys.argv.index('--days') + 1])   # e.g. --days 90 for the first fill
LOG = os.path.join(HERE, 'zk_sync.log')

def log(m):
    line = datetime.now().strftime('%Y-%m-%d %H:%M:%S ') + m
    print(line)
    try:
        with open(LOG, 'a', encoding='utf-8') as f: f.write(line + '\n')
        if os.path.getsize(LOG) > 500000: os.replace(LOG, LOG + '.old')
    except OSError: pass

def call(url, data=None, headers=None, timeout=60):
    h = {'Content-Type': 'application/json', 'Accept': 'application/json'}; h.update(headers or {})
    req = urllib.request.Request(url, json.dumps(data).encode() if data is not None else None, h)
    with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read().decode('utf-8'))

def token():
    r = call(BASE + '/jwt-api-token-auth/', {'username': Z['username'], 'password': Z['password']})
    return r['token']

def punches(tok, start, end):
    out, url = [], BASE + '/iclock/api/transactions/?' + urllib.parse.urlencode(
        {'start_time': start.strftime('%Y-%m-%d %H:%M:%S'), 'end_time': end.strftime('%Y-%m-%d %H:%M:%S'), 'page_size': 1000})
    while url:
        r = call(url, headers={'Authorization': 'JWT ' + tok})
        out += r.get('data', r.get('results', []))
        url = r.get('next')
    return out

def pick(rec, *keys):
    for k in keys:
        v = rec.get(k)
        if isinstance(v, dict): v = v.get('dept_name') or v.get('name')
        if v not in (None, ''): return str(v).strip()
    return ''

def rows_from(recs):
    by = {}
    for r in recs:
        t = pick(r, 'punch_time', 'check_time')
        eid = pick(r, 'emp_code', 'employee_code', 'emp')
        if not t or not eid: continue
        try: dt = datetime.strptime(t[:19], '%Y-%m-%d %H:%M:%S')
        except ValueError: continue
        name = (pick(r, 'first_name') + ' ' + pick(r, 'last_name')).strip() or pick(r, 'emp_name', 'name') or eid
        by.setdefault((eid, dt.date()), {'name': name, 'dept': pick(r, 'department', 'dept_name') or 'General', 'p': []})['p'].append(dt)
    rows = []
    for (eid, d), v in sorted(by.items(), key=lambda x: (x[0][1], x[0][0])):
        v['p'].sort()
        first, last = v['p'][0], v['p'][-1]
        # A single punch means "came in, not out yet": the Out time stays empty.
        rows.append([eid, v['name'], v['dept'], d.isoformat(), first.strftime('%H:%M'), last.strftime('%H:%M') if last != first else ''])
    return rows

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    now = datetime.now()
    start = (now - timedelta(days=DAYS - 1)).replace(hour=0, minute=0, second=0, microsecond=0)
    try:
        recs = punches(token(), start, now)
    except (urllib.error.URLError, KeyError, ValueError) as e:
        log('ZKBioTime error: %s' % e); sys.exit(1)
    if mode == '--discover':
        print('Punches received:', len(recs))
        if recs: print(json.dumps(recs[0], indent=2, ensure_ascii=False))
        return
    rows = rows_from(recs)
    if mode == '--dry-run':
        for r in rows[:40]: print(r)
        print(len(rows), 'rows from', len(recs), 'punches'); return
    if not rows: log('No punches in the last %d days.' % DAYS); return
    try:
        r = call(D['url'].rstrip('/') + '/sync.php', {'rows': rows}, {'X-Sync-Key': D['key']}, 120)
    except urllib.error.HTTPError as e:
        if e.code == 403: log('Auto-sync is switched OFF in the admin panel. Nothing sent.'); return
        log('Dashboard refused (%s): %s' % (e.code, e.read().decode('utf-8', 'ignore')[:200])); sys.exit(1)
    except (urllib.error.URLError, ValueError) as e:
        log('Dashboard not reachable: %s' % e); sys.exit(1)
    log('Sent %d rows, %s changed, dashboard now has %s.' % (len(rows), r.get('changed'), r.get('total')))

if __name__ == '__main__':
    main()
