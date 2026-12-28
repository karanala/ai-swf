import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PythonRuntimeTests(unittest.TestCase):

    def test_configured_interpreter(self):
        interpreter = os.environ.get(
            "TN_PYTHON", sys.executable
        )

        self.assertTrue(Path(interpreter).is_file())

        result = subprocess.check_output(
            [
                interpreter, "-I", "-B", "-c",
                "import sys; print(sys.version_info[:2])"
            ],
            text=True
        ).strip()

        self.assertEqual(
            result,
            str(tuple(sys.version_info[:2]))
        )

    def test_no_hardcoded_system_python(self):
        files = [
            "agents/artifact_agent.py",
            "replay/ui_fixture.cjs",
            "tests/git_workspace.cjs",
            "tests/resume.cjs"
        ]

        for name in files:
            with self.subTest(file=name):
                text = (ROOT / name).read_text()
                self.assertNotIn(
                    "'/usr/bin/python3'", text
                )

    def test_configurable_interpreter(self):
        files = [
            "agents/artifact_agent.py",
            "replay/ui_fixture.cjs",
            "tests/git_workspace.cjs",
            "tests/resume.cjs"
        ]

        for name in files:
            with self.subTest(file=name):
                text = (ROOT / name).read_text()
                self.assertIn("TN_PYTHON", text)


if __name__ == "__main__":
    unittest.main()
