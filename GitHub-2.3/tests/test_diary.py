import tempfile
import unittest
from datetime import datetime
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import app

class DiaryTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        app.DB=Path(self.tmp.name)/'test.db'
        app.setup()

    def test_meal_estimate(self):
        now = datetime(2026,1,1,12)
        day = '2026-01-01'
        app.data(dict(stamp='lunch'),now)
        memo = dict(day=day,memory='lunch',text='rice',photo=None,id=None)
        item = app.data(memo,now)['days'][day]['memories'][0]
        result = dict(low=100,total=120,high=150,detail='rice')
        request = dict(day=day,energy='lunch',source=[[item['id'],'rice','']],result=result)
        self.assertRaises(ValueError,app.data,dict(request,energy='breakfast'),now)
        self.assertRaises(ValueError,app.data,dict(request,result=dict(result,total=500)),now)
        app.data(request,now)
        self.assertEqual(app.data()['days'][day]['energy']['lunch'],result)
        app.data(dict(memo,id=item['id'],text='rice and eggs'),now)
        self.assertNotIn('lunch',app.data()['days'][day]['energy'])
        self.assertRaises(ValueError,app.data,request,now)

    def test_midnight(self):
        now=datetime(2026,1,1,0,0)
        result=app.data({'stamp':'sleep'},now)
        self.assertEqual(result['saved'],'2025-12-31')
        self.assertRaises(ValueError,app.data,{'stamp':'sleep'},now)
        self.assertRaises(ValueError,app.data,{'stamp':'wake'},now)
        self.assertRaises(ValueError,app.data,{'stamp':'breakfast'},now)

    def test_immutable(self):
        now=datetime(2026,2,1,8)
        for k in ['wake','breakfast']:
            app.data({'stamp':k},now)
            self.assertRaises(ValueError,app.data,{'stamp':k},now)
        self.assertRaises(ValueError,app.data,{'stamp':'lunch','day':'2026-01-01'},now)
        self.assertRaises(ValueError,app.data,{'stamp':'wake','t':420},now)
        self.assertRaises(ValueError,app.data,{'day':'2026-01-01','scores':{},'note':''},now)
        x={'day':'2026-02-01','minutes':{'play':0},'note':''}
        r=app.data(x,now)['days'][x['day']]
        self.assertEqual(r['events']['wake']['t'],480)
        self.assertEqual(r['minutes']['play'],0)
        for bad in [-1,1441,True,1.3]:
            self.assertRaises(ValueError,app.data,dict(x,minutes={'sport':bad}),now)

if __name__=='__main__':
    unittest.main()

