"""Synthetic OEM graph and loopback model checks."""
import json,sys,runpy,unittest,tempfile
from unittest.mock import patch
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from agents.core.oem import review_chain,digest,safety_candidate
from agents.workers.decomposition_agent import DecompositionAgent
worker=DecompositionAgent()
def node(i,key,*ids):
    row=dict(level=worker.config['oem']['levels'][i],id=key,statement='The monitor shall report within 10 ms.',
             parent_ids=list(ids),asil='D',cal='CAL2',acceptance_criteria='Response within 10 ms')
    if i in (2,4):
        row.update(component='Monitor',interfaces=[dict(signal='x',direction='in',units='V',range='0..5',
                   update_rate='10 ms',default_sna='invalid',timeout_reaction='report')])
    if i==3:row.update(domain='software')
    if i==5:row.update(component='Monitor',unit='read',algorithm='sample',fault_reaction='report',
                        header='void read();',test_skeleton='check timeout')
    return row

class OEM(unittest.TestCase):
    def test_hierarchy(self):
        chain=[]
        for rows in [[node(0,'V')],[node(1,'R','V'),node(1,'T','V')],[node(2,'A','R','T')],
                     [node(3,'SW','A'),dict(node(3,'HW','A'),domain='hardware')],[node(4,'C','SW')],[node(5,'U','C')]]:
            parents,basis=review_chain(worker,chain)
            graph=worker.validate_layer(parents,rows,rows[0]['level'])
            self.assertEqual(len(graph['tests']),len(rows))
            chain.append(dict(graph=graph,review=dict(engineer='synthetic',reason='fixture',at='fixture',basis=digest([basis,graph]))))
        self.assertEqual(review_chain(worker,chain)[0][0]['id'],'U')
        chain[0]['graph']['nodes'][0]['statement']='changed'
        with self.assertRaises(ValueError):review_chain(worker,chain)

    def test_blocks(self):
        r=node(1,'R','V')
        for change in [dict(parent_ids=[]),dict(parent_ids=['X']),dict(asil='B'),dict(cal='reduced'),
                       dict(statement='The monitor shall be fast within 10 ms.'),dict(statement='The monitor shall report in 3 ms.'),
                       dict(statement='The monitor shall report and shall reset in 10 ms.'),dict(level='SWE.1')]:
            with self.assertRaises(ValueError):worker.validate_layer([node(0,'V')],[dict(r,**change)],'SYS.2')
        with self.assertRaises(ValueError):worker.validate_layer([r],[dict(node(2,'A','R'),interfaces=[])],'SYS.3')
        with self.assertRaises(ValueError):worker.validate_layer([r,node(1,'T','V')],[node(2,'A','R')],'SYS.3')
        with self.assertRaisesRegex(ValueError,'Independent'):
            safety_candidate('D',['B(D)','B(D)'],dict(spatial='ref',temporal='ref',communication='ref',common_cause='ref'))
        with self.assertRaisesRegex(ValueError,'Required'):safety_candidate('D',['B(D)','B(D)'],{})

    def test_local_dispatch(self):
        app=runpy.run_path(str(root/'prototype/local.py'))
        g=app['infer'].__globals__
        req=dict(mode='oem',project='fixture',parent_id='V')
        def api(route,payload,port):
            self.assertEqual(payload['model'],g['WRITER'])
            self.assertEqual(json.loads(payload['prompt'])['level'],'SYS.2')
            return dict(done_reason='stop',response=json.dumps(dict(nodes=[node(1,'R','V'),node(1,'T','V')])))
        with tempfile.TemporaryDirectory() as temp,patch('agents.core.oem.project_folder',return_value=Path(temp)),patch.dict(g,api=api,ready=lambda *args:(11434,g['WRITER'],None)):
            with self.assertRaises(ValueError):app['infer'](req)
            graph=worker.validate_layer([],[node(0,'V')],'SYS.1')
            review=dict(at='fixture',reason='fixture',engineer='fixture',basis=digest(['',graph]))
            (Path(temp)/'SYS.1.json').write_text(json.dumps(graph['nodes']))
            (Path(temp)/'SYS.1.review.json').write_text(json.dumps(dict(graph=graph,review=review)))
            self.assertEqual(len(app['infer'](req)['nodes']),2)
if __name__=='__main__':unittest.main()
