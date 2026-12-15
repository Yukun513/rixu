from test_diary import app, datetime, tempfile, Path, unittest
import sqlite3, base64

class Timers(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        app.DB=Path(self.tmp.name)/'temp.db'
        app.setup()

    def test_rollover(self):
        day='2026-12-31'
        start=dict(timer='start',day=day,key='read')
        stop=dict(start,timer='stop')
        app.data(start,datetime(2026,12,31,23,30))
        self.assertRaises(ValueError,app.data,start,datetime(2026,12,31,23,45))
        app.setup()
        r=app.data(stop,datetime(2027,1,1,0,30))
        spans=r['days'][day]['timers']['read']['spans']
        self.assertEqual(spans[0][1]-spans[0][0],3600000)
        app.data(start,datetime(2027,1,1,5))
        r=app.data(now=datetime(2027,1,1,6))
        t=r['days'][day]['timers']['read']
        self.assertEqual(t['end']-t['spans'][1][0],3600000)
        self.assertRaises(ValueError,app.data,stop,datetime(2027,1,1,6))
        self.assertRaises(ValueError,app.data,dict(day=day,minutes={'read':4},note=''),datetime(2027,1,1,9))
        self.assertRaises(ValueError,app.data,dict(start,day='2027-01-01'),datetime(2027,1,1,5,59))
        app.data(dict(start,day='2027-01-01'),datetime(2027,1,1,6))
    def test_photos(self):
        now=datetime(2026,2,2,12)
        app.data({'stamp':'lunch'},now)
        p=dict(memory='lunch',day='2026-02-02',id=None,text='青菜',photo=base64.b64encode(bytes([255,216,255,217])).decode())
        r=app.data(p,now)
        m=r['days'][p['day']]['memories'][0]
        self.assertRaises(ValueError,app.data,dict(p,memory='dinner'),now)
        app.data(dict(p,id=m['id'],text='米饭',photo=None),now)
        self.assertEqual(app.data(now=now)['days'][p['day']]['memories'][0]['photo'],m['photo'])
        r=app.data(dict(p,id=m['id'],text='',photo=''),now)
        self.assertIn('lunch',r['days'][p['day']]['events'])
        with app.closing(sqlite3.connect(app.DB)) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM pictures').fetchone()[0],0)
if __name__=='__main__':
    unittest.main()


