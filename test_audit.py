from audit import audit
from pathlib import Path
import json, unittest
class Checks(unittest.TestCase):
    def setUp(self):
        self.d=json.loads(Path(__file__).with_name('example.json').read_text('utf8'))
        self.a,self.b=self.d['items']
    def run_all(self):
        return list(audit(**self.d))
    def test_shared(self):
        a,b=self.run_all()
        self.assertEqual(a['decision'],'pending')
        self.assertEqual(b['decision'],'C')
        self.assertEqual(a['pages'],[1,2])
        self.assertFalse(a['image_ready'])
    def test_broken(self):
        self.d['contexts']={}
        self.a['image_ok']=False
        self.assertEqual(self.run_all()[1]['errors'],['context','image'])
    def test_cycle(self):
        self.b['parent']='demo-2'
        self.assertIn('cycle',self.run_all()[0]['errors'])
    def test_missing(self):
        self.b['parent']='unknown'
        self.assertIn('parent',self.run_all()[1]['errors'])
    def test_double(self):
        self.d['items'].append(self.a)
        with self.assertRaises(ValueError):self.run_all()
    def test_approval(self):
        r=self.d['reviews']['demo-2']
        r.update(decision='A')
        with self.assertRaises(ValueError):self.run_all()
        r.update(prompt='每箱装 6 个杯子，3 箱共几个杯子？')
        self.assertFalse(self.run_all()[1]['text_ready'])
        r.update(answer_checked=True)
        self.assertTrue(self.run_all()[1]['text_ready'])
        self.assertFalse(self.run_all()[1]['image_ready'])
        r.update(decision='B')
        self.assertFalse(self.run_all()[1]['image_ready'])
if __name__=='__main__':unittest.main()
