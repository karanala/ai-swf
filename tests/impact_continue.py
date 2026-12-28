"""Reviewed impact restarts only an eligible, undrafted milestone."""
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agents.core.supervisor import Workflow


class ImpactContinuation(unittest.TestCase):
    def test_apply_resumes_paused_batch_and_preserves_gates(self):
        impact = {'i': 5}
        for pending, tries, stage, should_continue in (
            (None, 1, 6, True),
            ({'i': 6}, 1, 6, False),
            (None, 4, 6, False),
            (None, 1, None, False),
        ):
            with self.subTest(pending=pending, tries=tries, stage=stage):
                worker = Workflow.__new__(Workflow)
                worker.f = dict(impact=impact, pending=pending, attempts=0,
                                batch=dict(pause=True, tries=tries))
                worker.next = Mock(return_value=stage)
                worker.order = Mock(return_value=[5, 6])
                worker.apply = Mock(side_effect=lambda _: worker.f.pop('impact'))
                self.assertIs(worker.impact_command('applyChanges', {}), should_continue)
                worker.apply.assert_called_once_with(impact)
                self.assertEqual(worker.f['pending'], pending)
                self.assertEqual(worker.f['batch']['pause'], not should_continue)


if __name__ == '__main__':
    unittest.main()
