from test_diary import app, datetime, tempfile, Path, unittest
from unittest.mock import patch
import json, sys


class Providers(unittest.TestCase):
    @unittest.skipUnless(sys.platform=='win32','Windows DPAPI')
    def test_vault_isolation(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(app,'DB',Path(directory)/'tmp.db'):
            app.setup()
            app.vault('save','dummy-deepseek')
            for provider in ('zhipu','google','openai'):
                app.vault('save','dummy-'+provider,provider)
            app.vault('select',provider='zhipu')
            app.vault('clear',provider='google')
            self.assertEqual(app.vault('status')['active'],'zhipu')
            self.assertEqual(app.vault('load',provider='google'),'')
            self.assertEqual(app.vault('load'),'dummy-deepseek')
            self.assertEqual(app.vault('load',provider='openai'),'dummy-openai')
            self.assertNotIn(b'dummy-',app.DB.read_bytes())

    def test_routes_and_no_fallback(self):
        for provider,(_,model,host,path) in app.PROVIDERS.items():
            with self.subTest(provider=provider), patch.object(app.http.client,'HTTPSConnection') as connect:
                conn=connect.return_value
                conn.getresponse.return_value.status=429
                token='Bearer dummy-'+provider
                payload=json.dumps(dict(model=model)).encode()
                self.assertEqual(app.analyze(token,payload,provider),dict(status=429))
                connect.assert_called_once_with(host,timeout=45)
                conn.request.assert_called_once_with('POST',path,payload,
                    {'Authorization':token,'Content-Type':'application/json'})
                conn.close.assert_called_once()

    def test_invalid_model(self):
        with patch.object(app.http.client,'HTTPSConnection') as connect:
            self.assertRaises(ValueError,app.analyze,'Bearer dummy-123',b'{"model":"deepseek-flash"}','google')
            connect.assert_not_called()

