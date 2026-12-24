"""The scripts must run from a clone on any machine. No network, no keys."""

import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
KEY_NAMES = ("DEEPSEEK_API_KEY", "TYPESAFE_API_KEY", "DEEPINFRA_API_KEY",
             "MOTHQUANTUM_API_KEY")


def run(*argv, **extra):
    env = {k: v for k, v in os.environ.items() if k not in KEY_NAMES}
    env["COT_KEYS_FILE"] = str(ROOT / "no-such-key-file")
    env.update(extra)
    return subprocess.run([sys.executable, *argv], capture_output=True,
                          text=True, env=env, cwd=tempfile.gettempdir(), timeout=60)


class Portable(unittest.TestCase):
    def test_help_needs_no_keys(self):
        proc = run(str(ROOT / "cot_decompose.py"), "--help")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("--resume", proc.stdout)

    def test_missing_keys_are_named_without_a_traceback(self):
        proc = run(str(ROOT / "cot_decompose.py"), "a prompt")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("MOTHQUANTUM_API_KEY", proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)

    def test_viewer_renders_a_committed_run(self):
        with tempfile.TemporaryDirectory() as out:
            proc = run(str(ROOT / "tools" / "build_cot_viewer.py"), COT_VIEW_DIR=out)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("<svg", (pathlib.Path(out) / "index.html").read_text())


if __name__ == "__main__":
    unittest.main()
