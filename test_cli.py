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

    def test_missing_or_malformed_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = root / 'imsmanifest.xml'
            manifest.write_text(
                '<manifest xmlns="http://www.imsglobal.org/xsd/imsccv1p1/imscp_v1p1">'
                '<resources><resource identifier="quiz" type="imsqti_xmlv1p2"/>'
                '</resources></manifest>', encoding='utf-8'
            )
            quiz = root / 'quiz'
            quiz.mkdir()
            (quiz / 'quiz.xml').write_text('<questestinterop/>', encoding='utf-8')
            metadata = quiz / 'assessment_meta.xml'
            for state in ('missing', 'malformed'):
                if state == 'malformed':
                    metadata.write_text('<quiz>', encoding='utf-8')
                for fmt in ('json', 'docx'):
                    with self.subTest(state=state, fmt=fmt):
                        output = root / f'{state}.{fmt}'
                        result = self.convert(manifest, '-f', fmt, '-o', output)
                        self.assertEqual(result.returncode, 1, result.stderr)
                        self.assertNotIn(b'Traceback', result.stderr)
                        self.assertFalse(output.exists())
