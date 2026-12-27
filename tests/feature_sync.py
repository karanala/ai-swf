"""Offline regression for the publisher. Exercise a new record without running nested builds."""
import json
from pathlib import Path
import runpy
import unittest

root=Path(__file__).resolve().parents[1]
engine=runpy.run_path(str(root/'replay/features.py'))
prepare=engine['prepare']
manifest=json.loads((root/'replay/manifest.json').read_text())
source=engine['inventory'](root)

class FeatureSync(unittest.TestCase):
    def setUp(self):
        self.code='F-%04d'%(1+len(manifest['features']))
        self.key='features/'+self.code+'.json'
        self.row={'id':self.code,'title':'Synthetic fixture','architecture':'Local isolation',
                  'story':'Expose the isolated record','acceptance':'Verify the record',
                  'steps':['Build isolated copy','Check result'],'cloud':'Restore isolation',
                  'files':['prototype/synthetic.js'],'tests':['tests/synthetic.cjs']}
        self.src={**source,'prototype/synthetic.js':b'export const input=1;',
                  'tests/synthetic.cjs':b'require("assert").ok(true)'}

    def fixture(self):
        return {**self.src,self.key:json.dumps(self.row).encode()}

    def test_complete(self):
        a,name=prepare(self.fixture(),manifest)
        self.assertEqual((a,name),prepare(self.fixture(),manifest))
        for key in [*engine['VIEWS'],engine['QUEUE']]:
            self.assertIn(self.code.encode(),a[key])
        lock=json.loads(a.pop(engine['LOCK']))
        self.assertEqual(lock['files'],engine['index'](a))
        self.assertEqual(lock['features'][-1],self.code)
        self.assertNotEqual(name,manifest['snapshot'])

    def test_missing_record(self):
        with self.assertRaises(ValueError):
            prepare(self.src,manifest)

    def test_no_test(self):
        del self.src['tests/synthetic.cjs']
        with self.assertRaises(ValueError):
            prepare(self.fixture(),manifest)

    def test_undeclared_change(self):
        self.src['prototype/extra.js']=b'unknown'
        with self.assertRaises(ValueError):
            prepare(self.fixture(),manifest)

    def test_stale_document(self):
        self.src['docs/02-architecture.md']+=b'undocumented'
        with self.assertRaises(ValueError):
            prepare(self.fixture(),manifest)

    def test_missing_cloud_impact(self):
        self.row['cloud']=''
        with self.assertRaises(ValueError):
            prepare(self.fixture(),manifest)

    def test_previous_record_is_immutable(self):
        self.src['features/F-0001.json']+=b' '
        with self.assertRaises(ValueError):
            prepare(self.fixture(),manifest)

if __name__=='__main__':
    unittest.main()
