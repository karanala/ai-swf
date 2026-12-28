"""Synthetic Classic AUTOSAR C policy and coding regressions."""
import json,runpy,sys,unittest,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from agents import autosar_c as c
from agents.core.policy_engine import PolicyEngine,policy_system

class AutosarC(unittest.TestCase):
 def test_policy_context_layer_limits(self):
  self.assertEqual(c.layer_for('src/swc/lighting.c'),'APPLICATION_SWC')
  self.assertEqual(c.layer_for('src/bsw/can/Can.c'),'BSW')
  self.assertEqual(c.layer_for('src/cdd/Sensor_Hw.c'),'CDD')
  with self.assertRaises(ValueError):c.check_paths(['src/swc/a.c','src/bsw/b.c'])
  for path in ['generated/rte/Rte.h','src/unknown/x.c','/tmp/x.c','src/swc/../bsw/x.c']:
   with self.assertRaises(ValueError):c.check_paths([path])
  p=PolicyEngine('classic-autosar-c')
  self.assertEqual(p.get_metadata()['policy_id'],'classic-autosar-unified-c-policy')
  self.assertIn('MISRA C:2023',policy_system('',p,'code'))
 def test_c11_contract_and_compiler(self):
  req={'coding':{'requirement_id':'SWR-0042','requirement':'The controller shall set output.'}}
  contract,paths,layer=c.prepare(req)
  self.assertEqual(layer,'APPLICATION_SWC');self.assertTrue(paths[0].endswith('.c'))
  source='/* @req SWR-0042 */\n#include "Std_Types.h"\nvoid Swc_Run(void) { int active = 1; (void)active; }\n'
  with self.assertRaises(ValueError):c.validate_source(source,'SWR-0042',layer,paths)
  source='/* @req SWR-0042 */\n#include <stdint.h>\ntypedef uint8_t uint8;\nvoid Swc_Run(void) { uint8 active = 1U; (void)active; }\n'
  self.assertTrue(c.validate_source(source,'SWR-0042',layer,paths))
  self.assertTrue(c.compile_source(source))
  result=c.finish({'source':source,'deviation_proposals':[]},'SWR-0042',layer,paths)
  self.assertEqual(result['language'],'c11');self.assertEqual(result['misra_status'],'NOT_VERIFIED')
  self.assertIn('+++ b/'+paths[0],result['patch']['unified_diff'])
 def test_feature_watcher_ignores_backup_without_touching(self):
  m=runpy.run_path(str(root/'agents/features.py'))
  with tempfile.TemporaryDirectory() as td:
   folder=Path(td);(folder/'source.json').write_text('{}');backup=folder/'source.json.bak';backup.write_text('preserve me')
   self.assertEqual(set(m['inventory'](folder)),{'source.json'})
   self.assertEqual(backup.read_text(),'preserve me')
 def test_cplusplus_path_preserved(self):
  cpp=runpy.run_path(str(root/'agents/cpp17.py'))
  req={'coding':{'requirement_id':'SWR-42','number':42,'requirement':'Echo','revision':'SW@1'},'sources':[{'id':'LLD-42','text':'Return input.'}]}
  _,path,_=cpp['prepare'](req)
  self.assertEqual(path,'code/unit/0042.cpp')

if __name__=='__main__':unittest.main()
