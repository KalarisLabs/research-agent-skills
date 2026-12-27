"""Exercise the citation CLIs without third-party site packages."""

import subprocess
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "citation-management" / "scripts"
CASES = {
    "doi_to_bibtex.py": ["10.1234/example"],
    "extract_metadata.py": ["--doi", "10.1234/example"],
    "search_openalex.py": ["example"],
    "search_pubmed.py": ["example"],
    "validate_citations.py": ["example.bib"],
}


def run_script(script, *args):
    # Ignore PYTHONPATH and skip site initialization, even when CI has requests.
    return subprocess.run(
        [sys.executable, "-E", "-S", str(SCRIPTS / script), *args],
        capture_output=True,
        text=True,
        timeout=10,
    )


class CitationHelpTests(unittest.TestCase):
    def test_help_without_requests(self):
        for script in CASES:
            with self.subTest(script=script):
                result = run_script(script, "--help")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("--help", result.stdout)

    def test_missing_requests_reports_install_command(self):
        for script, args in CASES.items():
            with self.subTest(script=script):
                result = run_script(script, *args)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("pip install requests", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
