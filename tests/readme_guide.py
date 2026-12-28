"""Check local references and supported entry points in the setup guide."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ReadmeGuide(unittest.TestCase):
    def test_local_references(self):
        for path in (ROOT / 'README.md', ROOT / 'prototype/README.md'):
            guide = path.read_text()
            for link in re.findall(r'\]\(([^\s)]+)\)', guide):
                if '://' in link:
                    continue
                target, _, anchor = link.partition('#')
                resolved = path.parent / target if target else path
                self.assertTrue(resolved.exists(), link)
                if anchor and resolved.suffix == '.md':
                    headings = re.findall(r'^#+ (.*)$', resolved.read_text(), re.M)
                    slugs = [re.sub(r'[^\w -]', '', heading.lower()).replace(' ', '-') for heading in headings]
                    self.assertIn(anchor, slugs, link)

    def test_architecture_navigation(self):
        guide = (ROOT / 'README.md').read_text()
        for section in ('Repository structure', 'Feature guide', 'Command and generation sequence',
                        'Source, revisions and traceability', 'Persistence and restart flow'):
            self.assertRegex(guide, r'(?m)^#+ ' + re.escape(section) + r'$')
        self.assertIn('sequenceDiagram', guide)

    def test_worked_example(self):
        guide = (ROOT / 'README.md').read_text()
        example = guide.split('## Worked example:', 1)[1].split('## Feature guide', 1)[0]
        for artifact in ('source/item.txt', 'requirements/stakeholder/0001.md',
                         'design/detailed/0001.puml', 'code/unit/0001.cpp',
                         'tests/system/0001.md', 'trace/links.json'):
            self.assertIn(artifact, example)
        self.assertIn('fullThreshold{10U}', example)
        self.assertIn('fullThreshold{12U}', example)
        for label in ('Downstream revalidation', 'project dropdown', 'Pause and save revision',
                      'Edit an intermediate artifact and continue', 'draft awaiting approval'):
            self.assertIn(label, example)

    def test_documented_commands(self):
        guide = (ROOT / 'README.md').read_text()
        blocks = re.findall(r'```sh\n([\s\S]*?)```', guide)
        commands = '\n'.join(blocks)
        for entry in re.findall(r'(?:python3|python|node) [^\n]*?([\w/]+\.(?:py|cjs))', commands):
            self.assertTrue((ROOT / entry).is_file(), entry)
        self.assertIn('python3 -I -B prototype/local.py', commands)
        self.assertIn('python3 -I -B replay/verify.py', commands)


if __name__ == '__main__':
    unittest.main()
