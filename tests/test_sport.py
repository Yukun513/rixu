from test_diary import app, datetime, tempfile, Path, unittest
import json


class Training(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        app.DB = Path(tmp.name)/'sport.db'
        app.setup()
        self.night = datetime(2026,12,16,5,59,59)
        self.day = '2026-12-15'

    def test_save_sections_without_double_count(self):
        app.data(dict(day=self.day,minutes={'sport':60},note='memo'),self.night)
        lift = dict(name='卧推',w=35,sets=[10,8],metric='weight_reps')
        plank = dict(name='平板支撑',w=0,sets=[90],metric='time')
        match = dict(name='羽毛球',minutes=30,kcal=150,avgHr=125,note='双打')
        for section,items in [('strength',[lift,plank]),('cardio',[match])]:
            app.data(dict(day=self.day,section=section,items=items),self.night)
        app.setup()
        row = app.data(now=self.night)['days'][self.day]
        self.assertEqual(row['minutes'],{'sport':60})
        self.assertEqual(row['strength'],[lift,plank])
        self.assertEqual(row['cardio'],[match])
        self.assertEqual(row['note'],'memo')

    def test_invalid_training(self):
        for section,item in [('strength',dict(name='推举',w=10,sets=[1]*13)),
                             ('strength',dict(name='平板支撑',w=30,sets=[30],metric='time')),
                             ('cardio',dict(name='跑步',minutes=-1)),
                             ('cardio',dict(name='羽毛球',minutes=15,avgHr=999)),
                             ('diet',{})]:
            self.assertRaises(ValueError,app.data,dict(day=self.day,section=section,items=[item]),self.night)

    def test_midnight_and_upgrade(self):
        action = dict(day=self.day,timer='start',key='sport')
        app.data(action,datetime(2026,12,15,23))
        app.data(dict(stamp='sleep'),datetime(2026,12,15,23,59))
        self.assertRaises(ValueError,app.data,dict(stamp='sleep'),self.night)
        app.data(dict(task='add',day=self.day,title='exercise'),self.night)
        with app.closing(app.sqlite3.connect(app.DB)) as db, db:
            row = json.loads(db.execute('SELECT body FROM journal').fetchone()[0])
            row['timers']['sport']['end'] -= 60000
            db.execute('UPDATE journal SET body=?',(json.dumps(row),))
        before = app.data(now=self.night)
        self.assertEqual(before['today'],self.day)
        end = datetime(2026,12,16,6)
        self.assertEqual(before['days'][self.day]['timers']['sport']['end'],int(end.timestamp()*1000))
        self.assertEqual(app.data(now=end)['today'],'2026-12-16')
        self.assertEqual(app.data(dict(stamp='wake'),end)['saved'],'2026-12-16')
        self.assertEqual(app.data(dict(stamp='sleep'),end.replace(hour=20))['saved'],'2026-12-16')

