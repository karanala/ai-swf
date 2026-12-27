"""Exercise local output handling with a synthetic model transport."""
import runpy,unittest
from pathlib import Path
from unittest.mock import patch

root=Path(__file__).resolve().parents[1]
infer=runpy.run_path(str(root/'prototype/local.py'))['infer']
files=runpy.run_path(str(root/'prototype/vault.py'))['project_files']

class Diagram(unittest.TestCase):
    def draft(self,value,fmt='diagram'):
        def api(route,payload=None,port=None):
            if route=='ps':return {'models':[]}
            self.assertEqual(route,'generate')
            self.assertIn('plain text' if fmt=='text' else 'PlantUML',payload['system'])
            return dict(response=value,prompt_eval_count=50,done_reason='stop')
        with patch.dict(infer.__globals__,ready=lambda model,mode:(11439,model,None),api=api):
            return infer(dict(kind='design',mode='generate',workspace=True,designFormat=fmt,target={},sources=[]))

    def test_skill_feedback(self):
        def api(route,payload=None,port=None):
            if route=='ps':return {'models':[]}
            self.assertIn('Choose one PlantUML grammar',payload['system'])
            self.assertIn('Repair attempt 4 of 4',payload['system'])
            self.assertIn('Syntax error line 5',payload['prompt'])
            self.assertNotIn('kroki.io',payload['system'])
            return dict(response='@startuml\nA -> B\n@enduml',prompt_eval_count=30,done_reason='stop')
        with patch.dict(infer.__globals__,ready=lambda model,mode:(11439,model,None),api=api):
            req=dict(kind='design',mode='generate',workspace=True,target={},sources=[],
                     diagramRepair=dict(number=4,diagnostic='Syntax error line 5'))
            self.assertIn('A -> B',infer(req)['text'])
            req['diagramRepair']['number']=5
            with self.assertRaises(ValueError):infer(req)

    def test_wrapper(self):
        src='@startuml\ncomponent Core\n@enduml'
        self.assertEqual(self.draft('Here is the design\n'+src+'\nEnd.')['text'],src)
        for invalid in ('@startuml\n@enduml',src+'\n'+src,'@startuml\ncomponent Missing'):
            with self.assertRaisesRegex(ValueError,'diagram'):self.draft(invalid)
        for unsafe in ('!include local.txt','[[https://invalid]]','<img:asset>','%load_json("x")'):
            for fmt in ('diagram','text'):
                with self.assertRaises(ValueError):self.draft('@startuml\n'+unsafe+'\n@enduml',fmt)

    def test_text(self):
        row=self.draft('Core owns input validation.','text')
        self.assertEqual(row['designFormat'],'text')
        with self.assertRaises(ValueError):self.draft('@startuml\nA -> B\n@enduml','text')
        paths=files(dict(project={},pipeline=dict(history=[],approved={},item='Input',batch=dict(i=11,rows=[
            dict(row,id='A'),dict(id='B',text='@startuml\nA -> B\n@enduml')]))))
        self.assertTrue(any(k.endswith('/0001.md') for k in paths))
        self.assertTrue(any(k.endswith('/0002.puml') for k in paths))

if __name__=='__main__':unittest.main()
