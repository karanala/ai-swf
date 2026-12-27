"""Synthetic loopback routing tests. No network or model calls."""
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch,Mock

app=runpy.run_path(str(Path(__file__).resolve().parents[1]/'prototype/local.py'))
g=app['infer'].__globals__
writer,reviewer=g['WRITER'],g['REVIEWER']
model=dict(name=writer,digest=g['PINS'][writer],context_length=8192)

class Runtime(unittest.TestCase):
    def test_agent_monitor(self):
        history=[]
        def api(route,payload=None,port=None):
            if route in ('ps','tags'):return dict(models=[dict(model,size=4096)])
            self.assertEqual(route,'generate')
            live=g['agent_snapshot']()
            self.assertEqual(live['active']['target'],'SYS-0042')
            self.assertEqual(live['active']['status'],'Generating')
            self.assertEqual(live['models'][0]['size'],4096)
            return dict(response='The system shall export text.',done_reason='stop',prompt_eval_count=150,eval_count=17)
        with patch.dict(g,api=api,recent_jobs=history,observer_status=lambda:'Inactive'):
            g['monitored_infer'](dict(mode='generate',kind='requirements',workspace=True,
                target=dict(id='SYS-0042',text='private example')))
            snapshot=g['agent_snapshot']()
            self.assertIsNone(snapshot['active'])
            self.assertEqual(snapshot['history'][0]['tokens'],17)
            self.assertEqual(snapshot['history'][0]['model'],writer)
            self.assertNotIn('private example',str(snapshot))
            self.assertNotIn('shall export',str(snapshot))
            for _ in range(51):
                with self.assertRaises(ValueError):
                    g['monitored_infer'](dict(kind='invalid',mode='generate'))
            self.assertEqual(len(history),50)
            self.assertEqual(history[0]['status'],'Held')
            self.assertIsNone(g['agent_snapshot']()['active'])

    def test_shared_generation(self):
        for mode in ('generate','ask'):
            calls=[]
            def api(route,payload=None,port=None):
                self.assertEqual(port,11434)
                calls.append(route)
                if route in ('ps','tags'):return dict(models=[model])
                self.assertEqual(payload['model'],writer)
                self.assertNotIn('keep_alive',payload)
                self.assertEqual(payload['options']['num_ctx'],8192)
                return dict(response='The system shall export text.',done_reason='stop',prompt_eval_count=150)
            with patch.dict(g,api=api):
                result=g['infer'](dict(mode=mode,kind='requirements',workspace=True))
                self.assertEqual(result['model'],writer)
                self.assertEqual(calls,['ps','tags','generate'])

    def test_protected_identity(self):
        for loaded,installed in [([dict(model,digest='changed')],model),
            ([model],dict(model,remote_host='external')),([],dict(model,digest='changed')),
            ([dict(model,name='unknown')],model),([model,model],model)]:
            def api(route,port):return dict(models=loaded if route=='ps' else [installed])
            with patch.dict(g,api=api),self.assertRaises(ValueError):
                g['ready'](writer,'generate')
        with patch.dict(g,api=Mock(return_value=dict(models=[model]))),self.assertRaises(ValueError):
            g['ready'](reviewer,'review')

    def test_private_only_on_refusal(self):
        def api(route,port):
            if port==11434:raise ConnectionRefusedError()
            return dict(models=[model])
        private=Mock(return_value=[])
        with patch.dict(g,api=api,private_runtime=private):
            self.assertEqual(g['ready'](writer,'generate'),(11439,writer,None))
        with patch.dict(g,api=Mock(side_effect=TimeoutError),private_runtime=private),self.assertRaises(TimeoutError):
            g['ready'](writer,'generate')
        private.assert_called_once()

    def test_boot_does_not_require_inference(self):
        server=Mock()
        with patch.dict(g,ThreadingHTTPServer=Mock(return_value=unittest.mock.MagicMock(__enter__=Mock(return_value=server))),
                        Vault=Mock(),Recovery=Mock(),recovery=None,SYNC={'ensure':Mock()},ready=Mock(side_effect=AssertionError),
                        api=Mock(side_effect=AssertionError),subprocess=Mock(),process=None,vault=None):
            g['main']()
            server.serve_forever.assert_called_once()
            self.assertFalse(any('ollama' in str(c) for c in g['subprocess'].Popen.call_args_list))

if __name__=='__main__':unittest.main()
