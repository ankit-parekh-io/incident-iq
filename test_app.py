import unittest
from unittest.mock import patch
import app
class Tests(unittest.TestCase):
    def setUp(self):
        app.LOCAL=True
        app.cache.clear()
    def test_approval(self):
        app.handle(0)
        self.assertFalse(app.handle(6)['source'])
        app.handle(0,True)
        self.assertEqual(app.handle(6)['source']['agent'],'Mira')
        self.assertFalse(app.handle(7)['source'])
    def test_batch(self):
        rows=[app.handle(i,i<6) for i in range(36)]
        self.assertEqual(sum(bool(r['source']) for r in rows),30)
    @patch('app.subprocess.run')
    def test_cli_contract(self,run):
        app.LOCAL=False
        run.return_value.returncode=0
        run.return_value.stdout='{"results":{"memory":[]}}'
        app.handle(0,True)
        note=run.call_args.args[0][2]
        self.assertEqual(run.call_args.args[0][1],'add_memory')
        run.return_value.returncode=0
        run.return_value.stdout=app.json.dumps({'results':{'memory':[{'memory':note}]}})
        self.assertEqual(app.handle(6)['source']['id'],401)
        self.assertEqual(run.call_args.args[0][1],'search')
