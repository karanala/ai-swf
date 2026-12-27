"""Verify the local delivery paths without starting services or using project data."""
from pathlib import Path
import runpy
import unittest

ROOT=Path(__file__).resolve().parents[1]
AGENTS=ROOT/'agents'

class AgentLayout(unittest.TestCase):
    def test_entrypoints(self):
        for launcher,worker,fn in [
            ('prototype/local.py','runtime.py','infer'),
            ('prototype/cpp17.py','cpp17.py','prepare'),
            ('prototype/recovery.py','core/scheduler.py','eligible'),
            ('tools/artifact_agent.py','artifact_agent.py','tick'),
            ('replay/features.py','features.py','publish'),
            ('replay/sync_runtime.py','sync_runtime.py','ensure')
        ]:
            exports=runpy.run_path(str(ROOT/launcher))
            self.assertEqual(Path(exports[fn].__code__.co_filename),AGENTS/worker)
        runtime=runpy.run_path(str(ROOT/'prototype/local.py'))
        self.assertEqual(runtime['ROOT'],ROOT/'prototype')
        self.assertIn('{requirement_id}',runtime['CPP']['TEMPLATE'])
        self.assertTrue(runtime['SKILL'].strip())

    def test_worker_registry(self):
        runpy.run_path(str(AGENTS/'workflow.py'))
        from agents.core.registry import WORKERS, STAGES, BY_STAGE
        self.assertEqual(set(STAGES),set(BY_STAGE))
        self.assertEqual(len(WORKERS),12)
        for name,worker in WORKERS.items():
            self.assertEqual(type(worker).__module__,'agents.workers.'+name+'_agent')
            self.assertTrue((ROOT/'tests'/('agent_'+name+'.py')).is_file())
            self.assertTrue(worker.config['local'])
            with self.assertRaises(ValueError):
                worker.invoke({},approve=lambda:True)
        worker=WORKERS['requirements']
        payload=dict(workspace=True,mode='generate',target=dict(id='S'),kind='requirements',
                     sources=[dict(id='A')],instruction='Draft',variant=0)
        for result in (dict(text='draft'),dict(model='fake',text='draft',approved=True)):
            with self.assertRaises(ValueError):
                worker.invoke(dict(stage=0,payload=payload),infer=lambda _:result)

    def test_embedded_ui(self):
        bundle=runpy.run_path(str(AGENTS/'bundle.py'))
        page=bundle['PAGE'].read_text()
        self.assertEqual(bundle['build'](page),page)
        changed=page.replace('function submitWorkflow(args)', 'function staleAdapter(args)',1)
        self.assertNotEqual(changed,page)
        self.assertEqual(bundle['build'](changed),page)
        with self.assertRaises(ValueError):
            bundle['build']('missing bundle')

if __name__=='__main__':
    unittest.main()
