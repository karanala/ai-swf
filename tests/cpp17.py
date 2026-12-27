"""Offline C++23 stage tests with legacy checkpoint IDs, using real Clang and a synthetic model."""
import json,runpy,unittest
from pathlib import Path
from unittest.mock import patch
root=Path(__file__).resolve().parents[1]
runtime=runpy.run_path(str(root/'prototype/local.py'))
agent=runpy.run_path(str(root/'tools/artifact_agent.py'))
cpp=runtime['CPP']
rid='SWR-0042'
path='code/unit/0042.cpp'
source='#include <cstdint>\n// @req SWR-0042\n[[nodiscard]] std::int32_t echo(std::int32_t value) { return value; }\n'

class Cpp(unittest.TestCase):
    def test_manual_revision(self):
        req=dict(workspace=True,mode='validateCode',kind='code',coding=dict(requirement_id=rid,
            number=42,requirement='Preserve the sample value.'),previous='// old source\n',source=source,
            sources=[dict(id='LLD-0042',text='Return the input unchanged.')])
        result=runtime['infer'](req)
        self.assertEqual(result['text'],source)
        self.assertIn('-// old source',result['patch']['unified_diff'])
        with self.assertRaises(ValueError):
            runtime['infer'](dict(req,source=source.replace(rid,'SWR-9999')))

    def test_draft_gate(self):
        req=dict(workspace=True,mode='generate',kind='code',coding=dict(requirement_id=rid,
            number=42,requirement='Preserve the sample value.',revision='SWR-01@G5'),
            sources=[dict(id='LLD-01@G8/LLD-0042',text='Return the input unchanged.')])
        model=runtime['CODER']
        self.assertEqual(model,'qwen2.5-coder:14b')
        deviation=dict(rule_id='review',location=path+':3',justification='Review this synthetic example.')
        def api(route,payload=None,port=None):
            if route in ('ps','tags'):return dict(models=[dict(name=model,digest=runtime['PINS'][model])])
            self.assertEqual(payload['model'],model)
            self.assertIn('safety_cpp23_patch_generator',payload['system'])
            self.assertIn('-std=c++23',payload['system'])
            self.assertIn('// @req '+rid,payload['system'])
            self.assertNotIn('allowed_files',payload['system'])
            self.assertIn(path,payload['prompt'])
            self.assertEqual(payload['format'],cpp['SCHEMA'])
            return dict(done_reason='stop',prompt_eval_count=180,response=json.dumps(dict(source=source,deviation_proposals=[deviation])))
        with patch.dict(runtime['infer'].__globals__,api=api):
            row=runtime['infer'](req)
        self.assertEqual(set(row['patch']),{'unified_diff','deviation_proposals'})
        self.assertEqual(row['patch']['deviation_proposals'],[deviation])
        self.assertTrue(row['patch']['unified_diff'].startswith('--- /dev/null\n+++ b/'+path))
        change=cpp['finish'](json.dumps(dict(source=source,deviation_proposals=[])),path,rid,'// previous')
        self.assertIn('-// previous\n',change['patch']['unified_diff'])
        row.update(id='C-01',i=6)
        # A real batch uses the same ordinal for the target and Git path.
        rows=[dict(row,id='C-%04d'%n,text=source.replace('0042',f'{n:04d}'),
                   patch=dict(row['patch'],unified_diff=row['patch']['unified_diff'].replace('0042',f'{n:04d}')))
              for n in range(1,43)]
        batch=dict(project={},pipeline=dict(item='',history=[],approved={},batch=dict(i=6,rows=rows)))
        self.assertEqual(agent['select'](batch),{})
        batch['pipeline'].pop('batch')
        batch['pipeline']['approved']['6']=dict(id='C-01',register=rows)
        self.assertEqual(agent['select'](batch)[path],source.encode())
        self.assertEqual(len(agent['select'](batch)),42)
        saved=dict(project={},pipeline=dict(item='',history=[],approved={},pending=row))
        self.assertEqual(agent['select'](saved),{})
        saved['pipeline'].update(approved={'6':row},pending=None)
        files=agent['V']['project_files'](saved)
        self.assertIn('code/unit/0001.patch.json',files)
        self.assertEqual(agent['select'](saved),{'code/unit/0001.cpp':source.encode()})

    def test_invalid(self):
        for bad in [source.replace(rid,'SWR-9999'), source.replace('[[nodiscard]]',''),
                    source.replace('value;','0;'),source.replace('return value;', 'return echo(value);'),
                    source.replace('return value;', 'return ;'),source+'// NOLINT\n',
                    source+'void another() {}\n',source+'#include "/private/data"\n',
                    source+'void* data = malloc(1);',source+'std::vector<int> x;']:
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                cpp['inspect'](bad,rid)
        for data in [dict(source=source,deviation_proposals=[],path='tests/foo'),
                     dict(source=source,deviation_proposals=[dict(rule_id='x',location='reqs/a:1',justification='x')])]:
            with self.assertRaises(ValueError):cpp['finish'](json.dumps(data),path,rid,'')
    def test_nested_patch(self):
        def result(dest):
            diff='--- /dev/null\n+++ b/'+dest+'\n@@ -0,0 +1,11 @@\n'+''.join('+'+l for l in source.splitlines(True))
            return cpp['finish'](json.dumps(dict(source=diff,deviation_proposals=[])),path,rid,'')
        out=result(path)
        self.assertEqual(out['text'],source)
        self.assertIn('@@ -0,0 +1,3 @@',out['patch']['unified_diff'])
        with self.assertRaises(ValueError):result('tests/other.cpp')
    def test_fixed_array(self):
        cpp['inspect']('#include <array>\n'+source.replace('return value;', 'std::array<std::int32_t, 1> box{value}; return box[0];'),rid)
if __name__=='__main__':unittest.main()
