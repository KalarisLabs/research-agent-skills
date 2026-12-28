"""Exercise the bulk RNA-seq command-line entry points without site packages."""

import subprocess
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "bulk-rnaseq" / "scripts"
CASES = {
    "build_counts_matrix.py": ["--from", "star", "--quant-dir", "example"],
    "validate_samplesheet.py": ["--samplesheet", "example.csv"],
}


def run_script(script, *args):
    # Ignore PYTHONPATH and skip site initialization, even when pandas is installed.
    return subprocess.run(
        [sys.executable, "-E", "-S", str(SCRIPTS / script), *args],
        capture_output=True,
        text=True,
        timeout=10,
    )


class BulkRNASeqHelpTests(unittest.TestCase):
    def test_help_without_pandas(self):
        for script in CASES:
            with self.subTest(script=script):
                result = run_script(script, "--help")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("--help", result.stdout)

    def test_missing_pandas_reports_install_command(self):
        for script, args in CASES.items():
            with self.subTest(script=script):
                result = run_script(script, *args)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("pip install pandas", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
