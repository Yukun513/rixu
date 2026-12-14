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
DEFAULT = ['早睡', '早起', '运动', '专注', '阅读', '健康饮食']


def setup():
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS days(day TEXT PRIMARY KEY, scores TEXT, note TEXT)')
        db.execute('CREATE TABLE IF NOT EXISTS settings(id INTEGER PRIMARY KEY, names TEXT)')
        db.execute('INSERT OR IGNORE INTO settings VALUES(1,?)', (json.dumps(DEFAULT),))


def data(payload=None):
    with closing(sqlite3.connect(DB)) as db, db:
        today = date.today().isoformat()
        if payload is not None:
            if not isinstance(payload, dict):
                raise ValueError
            if 'names' in payload:
                names = payload['names']
                if (not isinstance(names, list) or not 3 <= len(names) <= 8
                        or not all(isinstance(n, str) and n == n.strip() and 1 <= len(n) <= 6 for n in names)
                        or len(set(names)) != len(names)):
                    raise ValueError
                db.execute('UPDATE settings SET names=? WHERE id=1', (json.dumps(names),))
            else:
                day, scores, note = (payload[k] for k in ('day','scores','note'))
                if (date.fromisoformat(day).isoformat() != day or not '1900-01-01' <= day <= today
                        or not isinstance(note, str) or len(note) > 500
                        or not isinstance(scores, dict) or not 3 <= len(scores) <= 8
                        or not all(1 <= len(k.strip()) <= 6 and type(v) is int and 0 <= v <= 10
                                   for k,v in scores.items())):
                    raise ValueError
                db.execute('INSERT OR REPLACE INTO days VALUES(?,?,?)', (day,json.dumps(scores),note))
        return dict(today=today, names=json.loads(db.execute('SELECT names FROM settings').fetchone()[0]),
                    days={d:dict(scores=json.loads(s),note=n) for d,s,n in db.execute('SELECT * FROM days ORDER BY day')})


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

