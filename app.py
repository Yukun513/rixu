"""日序 · 本机个人习惯记录"""
import json
import os
import sqlite3
import webbrowser
from datetime import date
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from contextlib import closing

ROOT = Path(__file__).resolve().parent
DB = Path(os.environ.get('RIXU_DB', ROOT / 'rixu.db'))
from datetime import datetime, timedelta

WINDOWS = {'sleep': (1080, 360), 'wake': (240, 1080),
           'breakfast': (240, 630), 'lunch': (630, 930), 'dinner': (930, 1440)}


def setup():
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS days(day TEXT PRIMARY KEY, scores TEXT, note TEXT)')
        db.execute('CREATE TABLE IF NOT EXISTS journal(day TEXT PRIMARY KEY, body TEXT)')


def apply(db, p, now):
    if not isinstance(p, dict):
        raise ValueError
    today = now.date().isoformat()
    minute = now.hour * 60 + now.minute
    key = p.get('stamp')
    if key is not None:
        if not isinstance(key, str) or set(p) != {'stamp'}:
            raise ValueError
        start, end = WINDOWS[key]
        if not (start <= minute < end if start < end else minute >= start or minute < end):
            raise ValueError
        day = (now.date() - timedelta(days=int(key == 'sleep' and minute < 360))).isoformat()
    else:
        day = p['day']
        if (date.fromisoformat(day).isoformat() != day or not '1900-01-01' <= day <= today
                or set(p) != {'day', 'minutes', 'note'} or not isinstance(p['note'], str)
                or len(p['note']) > 500 or not isinstance(p['minutes'], dict)
                or not set(p['minutes']) <= {'sport', 'read', 'play'}
                or any(type(m) is not int or not 0 <= m <= 1440 for m in p['minutes'].values())):
            raise ValueError
    if db.execute('SELECT 1 FROM days WHERE day=?', (day,)).fetchone():
        raise ValueError
    row = db.execute('SELECT body FROM journal WHERE day=?', (day,)).fetchone()
    entry = json.loads(row[0]) if row else dict(events={}, minutes={}, note='')
    if key:
        if key in entry['events']:
            raise ValueError
        entry['events'][key] = dict(t=minute, ms=int(now.timestamp()*1000), state='desktop')
    else:
        entry.update(minutes=p['minutes'], note=p['note'])
    db.execute('INSERT OR REPLACE INTO journal VALUES(?,?)', (day, json.dumps(entry)))
    return day


def data(payload=None, now=None):
    with closing(sqlite3.connect(DB, timeout=10)) as db, db:
        db.execute('BEGIN IMMEDIATE' if payload is not None else 'BEGIN')
        now = now or datetime.now()
        saved = apply(db, payload, now) if payload is not None else None
        days = {d:dict(scores=json.loads(s), note=n, legacy=True)
                for d,s,n in db.execute('SELECT * FROM days')}
        days.update({d:json.loads(b) for d,b in db.execute('SELECT * FROM journal')})
        return dict(today=now.date().isoformat(), days=days, saved=saved)


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, mime='application/json'):
        if isinstance(body, dict):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Frame-Options', 'DENY')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get('Host') != self.server.addr:
            return self.send_error(403)
        if self.path == '/':
            return self.reply((ROOT/'index.html').read_bytes(), 'text/html')
        if self.path == '/data':
            return self.reply(data())
        self.send_error(404)

    def do_POST(self):
        if (self.path != '/data' or self.headers.get('Origin') != 'http://' + self.server.addr
                or self.headers.get('Content-Type') != 'application/json'):
            return self.send_error(403)
        try:
            size = int(self.headers['Content-Length'])
            if not 0 < size <= 16384:
                raise ValueError
            self.reply(data(json.loads(self.rfile.read(size))))
        except (ValueError, TypeError, KeyError):
            self.send_error(400)


if __name__ == '__main__':
    setup()
    with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
        server.addr = '127.0.0.1:' + str(server.server_port)
        url = 'http://' + server.addr
        print('Rixu', url, '  |  Ctrl+C to stop', flush=True)
        if not os.getenv('RIXU_TEST'):
            webbrowser.open(url)
        if os.getenv('RIXU_TEST') == 'check':
            raise SystemExit(0)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


