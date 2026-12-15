from test_diary import app,datetime,tempfile,Path,unittest

class Plans(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        app.DB=Path(tmp.name)/'plans.db'
        app.setup()
        self.now=datetime(2028,3,1,11)
    def send(self,action,day='2028-02-29',**kwargs):
        return app.data(dict(task=action,day=day,**kwargs),self.now)
    def test_day_isolation(self):
        stamp=app.data({'stamp':'lunch'},self.now)['days']
        task=self.send('add',title=' 阅读 ')['plans']['2028-02-29'][0]
        self.assertEqual(task['title'],'阅读')
        self.assertRaises(ValueError,self.send,'delete',day='2028-03-01',id=task['id'])
        self.send('check',id=task['id'],done=True)
        app.setup()
        edited=self.send('edit',id=task['id'],title='看两页')
        self.assertTrue(edited['plans']['2028-02-29'][0]['done'])
        self.assertEqual(edited['days'],stamp)
        self.assertFalse(self.send('check',id=task['id'],done=False)['plans']['2028-02-29'][0]['done'])
        self.assertFalse(self.send('delete',id=task['id'])['plans'])
    def test_validation(self):
        for day,title in [('2028-03-02','明天'),('2027-02-29','日期'),('2028-02-29',' '),('2028-02-29','x'*201)]:
            self.assertRaises(ValueError,self.send,'add',day=day,title=title)
        self.assertFalse(app.data(now=self.now)['days'])

