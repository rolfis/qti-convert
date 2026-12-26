import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class CommandLineTests(unittest.TestCase):
    def convert(self, *args):
        return subprocess.run(
            [sys.executable, 'src/main.py', *args],
            cwd=Path(__file__).resolve().parent,
            capture_output=True,
        )

    def test_valid_manifest(self):
        result = self.convert('cases/imsmanifest.xml')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)['assessment'])

    def test_failed_conversions(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            invalid = root / 'invalid.xml'
            invalid.write_text('<manifest>', encoding='utf-8')
            for args in [
                (root / 'missing.xml',),
                (invalid,),
                ('cases/imsmanifest.xml', '-o', root),
                ('cases/imsmanifest.xml', '-f', 'pdf'),
                ('cases/imsmanifest.xml', '-f', 'unknown'),
            ]:
                with self.subTest(args=args):
                    result = self.convert(*args)
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertNotIn(b'Traceback', result.stderr)
