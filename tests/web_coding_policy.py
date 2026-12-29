"""Check web routing and proposal validation without invoking Ollama."""
import json
import runpy
import sys
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from agents.coding_config import pending_web_stack, resolve
from agents.core.policy_engine import policy_for

UBER = '9a7e96d5-f41e-4387-8935-25c0eb28552f'
AAD = 'a6e1f535-f0ce-4dd9-86b9-2d0e72b7bba2'
BCM = '7102f2ba-31f7-47c2-ae9d-add565c1e7c5'


class WebCodingPolicy(unittest.TestCase):
    def test_native_erasable_syntax(self):
        from agents.web_typescript import finish
        cases = [('export const x: number = 1;', True),
                 ('enum X { A }', False), ('const x = <div/>;', False),
                 ('class X { constructor(public x: number) {} }', False),
                 ('export const x: number = ;', False),
                 ('throw new Error("must not execute");', True)]
        for code, valid in cases:
            with self.subTest(code=code):
                draft = dict(source='// @req SWR-0042\n' + code, deviation_proposals=[])
                if valid:
                    self.assertEqual(finish(draft, 'code/unit/0042.ts', 'SWR-0042')['language'], 'typescript')
                else:
                    with self.assertRaisesRegex(ValueError, 'rejected'):
                        finish(draft, 'code/unit/0042.ts', 'SWR-0042')

    def test_truncated_typescript_retries_with_more_output_space(self):
        runtime = runpy.run_path(str(ROOT / 'prototype/local.py'))
        request = dict(kind='code', mode='generate', workspace=True, target=dict(id='C-01'),
                       coding=dict(requirement_id='SWR-0042', number=42, requirement='Display status.'),
                       sources=[dict(id='LLD-0042', text='Node.js status helper')])
        model = runtime['WRITER']
        limits = []
        approved_context = dict(approved=request['coding'], design=request['sources'])
        always_truncated = False
        def api(route, payload=None, port=None):
            if route in ('ps', 'tags'):
                return dict(models=[dict(name=model, digest=runtime['PINS'][model])])
            limits.append(payload['options']['num_predict'])
            prompt = json.JSONDecoder().raw_decode(payload['prompt'])[0]
            for key, value in approved_context.items():
                self.assertEqual(prompt[key], value)
            self.assertNotIn('UNSAVED PARTIAL OUTPUT', payload['prompt'])
            if always_truncated or len(limits) == 1:
                return dict(done_reason='length', response='UNSAVED PARTIAL OUTPUT')
            return dict(done_reason='stop', prompt_eval_count=100, response=json.dumps(
                dict(lines=['// @req SWR-0042', 'export const status: string = "ready";'])))
        with patch.dict(runtime['infer'].__globals__, api=api):
            proposal = runtime['infer'](request, policy_for(UBER), UBER)
        self.assertEqual(limits, [4096, 8192])
        self.assertNotIn('UNSAVED PARTIAL OUTPUT', json.dumps(proposal))
        always_truncated = True
        limits.clear()
        with patch.dict(runtime['infer'].__globals__, api=api):
            with self.assertRaises(runtime['OutputTruncated']):
                runtime['infer'](request, policy_for(UBER), UBER)
        self.assertEqual(limits, [4096, 8192, 16384])
        self.assertEqual(proposal['language'], 'typescript')
        self.assertIn('unified_diff', proposal['patch'])
        self.assertNotIn('approved', proposal)

    def test_project_routing(self):
        policy = policy_for(UBER)
        self.assertEqual(policy.path.stem, 'uber-web-typescript')
        self.assertIsNone(pending_web_stack(UBER))
        runtime = runpy.run_path(str(ROOT / 'prototype/local.py'))
        for frontend in (False, True):
            design = 'React status component' if frontend else 'Node.js ride status helper'
            request = dict(kind='code', mode='validateCode', workspace=True,
                           coding=dict(requirement_id='SWR-0042', number=42, requirement='Display status.'),
                           sources=[dict(id='LLD-0042', text=design)],
                           source='// @req SWR-0042\nexport const status: string = "ready";')
            out = runtime['infer'](request, policy, UBER)
            self.assertEqual(out['language'], 'typescript')
            self.assertIn('b/code/unit/0042.ts', out['patch']['unified_diff'])
            self.assertNotIn('approved', out)
            request.update(mode='generate', target=dict(id='C-01'), instruction='')
            model = runtime['WRITER']
            def api(route, payload=None, port=None):
                if route in ('ps', 'tags'):
                    return dict(models=[dict(name=model, digest=runtime['PINS'][model])])
                self.assertIn('lines', payload['format']['properties'])
                return dict(done_reason='stop', prompt_eval_count=100, response=json.dumps(
                    dict(lines=request['source'].splitlines())))
            with patch.dict(runtime['infer'].__globals__, api=api):
                proposal = runtime['infer'](request, policy, UBER)
            self.assertEqual(proposal['language'], 'typescript')
            self.assertIn('unified_diff', proposal['patch'])
            self.assertNotIn('approved', proposal)
            request['mode'] = 'validateCode'

            with self.assertRaises(ValueError):
                runtime['infer'](dict(request, source='export const x: string = ;'), policy, UBER)
        for uid, language, policy in [(AAD, 'C++23', 'misra_cpp2023'), (BCM, 'C11', 'classic-autosar-c')]:
            self.assertIsNone(pending_web_stack(uid))
            active = policy_for(uid)
            self.assertEqual(active.path.stem, policy)
            self.assertEqual(resolve(uid, active).language, language)


if __name__ == '__main__':
    unittest.main()