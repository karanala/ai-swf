import json
import shutil
import tempfile
import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from agents import coding_config as cc
from agents import cpp17
from agents.core.policy_engine import PolicyEngine, policy_system, policy_for

class ConfigurationTests(unittest.TestCase):
    def test_default_and_overrides(self):
        self.assertEqual(cc.resolve().standard, 23)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'coding.json'
            path.write_text(json.dumps(dict(default_cpp_standard=23, compiler='/usr/bin/clang++', project_overrides={'a':{'standard':17},'b':{'standard':20}})))
            with patch.object(cc,'CONFIG_PATH',path):
                with ThreadPoolExecutor(max_workers=3) as pool:
                    self.assertEqual(list(pool.map(lambda p:cc.resolve(p).standard,['a','b','c']*10)),[17,20,23]*10)
                with self.assertRaises(ValueError):
                    cc.resolve('c',PolicyEngine('misra_cpp2023'))
    def test_mapped_extensions(self):
        policy=PolicyEngine('misra_cpp2023')
        mapping=json.loads((cc.CONFIG_PATH.parent.parent/'policies/project_policies.json').read_text())
        for uid, name in mapping.items():
            if name != "misra_cpp2023":
                continue
            config=cc.resolve(uid,policy)
            self.assertEqual(config.standard,23)
            self.assertIn('not MISRA compliance',policy_system('',policy,'code',config))
    def test_autosar_mapping(self):
        uid = '7102f2ba-31f7-47c2-ae9d-add565c1e7c5'
        self.assertNotIn(uid,json.loads(cc.CONFIG_PATH.read_text())['project_overrides'])
        config = cc.resolve(uid,policy_for(uid))
        self.assertEqual((config.language, config.flag, config.compiler), ('C11', '-std=c11', '/usr/bin/clang'))
        cc.check_compiler(config)

    def test_prompt(self):
        req=dict(coding=dict(requirement_id='SWR-0042',number=42,requirement='Echo input'),sources=[dict(id='LLD-0042',text='Return input')])
        for n in cc.SUPPORTED:
            config=cc.CodingConfig(n,'/usr/bin/clang++')
            prompt,_,_=cpp17.prepare(req,config)
            self.assertIn(config.flag,prompt)
            self.assertIn(config.language,prompt)
            self.assertNotIn('{cpp_',prompt)
    @unittest.skipUnless(shutil.which('clang++'),'Clang unavailable')
    def test_compile(self):
        source='#include <cstdint>\n// @req SWR-0042\n[[nodiscard]] std::int32_t echo(std::int32_t value) { return value; }\n'
        for n in cc.SUPPORTED:
            config=cc.CodingConfig(n,shutil.which('clang++'))
            cc.check_compiler(config)
            result=cpp17.finish(json.dumps(dict(source=source,deviation_proposals=[])),'code/unit/0042.cpp','SWR-0042','',config)
            self.assertEqual(result['language'],config.artifact_language)
