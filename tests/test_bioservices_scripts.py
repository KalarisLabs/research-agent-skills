"""The bioservices scripts must show their options without bioservices, and say how to install it when they need it."""

import os
import subprocess
import sys

import pytest
from script_inventory import SKILLS, help_testable

SCRIPTS = sorted((SKILLS / "bioservices" / "scripts").glob("*.py"))
ARGS = {
    "batch_id_converter": ["ids.txt", "--from", "uniprot", "--to", "kegg"],
    "compound_cross_reference": ["Aspirin"],
    "pathway_analysis": ["hsa", "out"],
    "protein_analysis_workflow": ["P43403", "--skip-blast"],
}


NOT_INSTALLED = "raise ImportError(\"No module named 'bioservices'\")\n"
# KEGG answers list/organism with HTTP 400. Releases before 1.16.1 then call split() on the error object.
KEGG_REJECTS_ORGANISM_LIST = """
version = "{version}"
class HTTPResponseError: pass
class KEGG:
    def find(self, database, query):
        return HTTPResponseError().split("\\n")
UniChem = ChEBI = ChEMBL = None
"""


def _run(tmp_path, script, *args, module=NOT_INSTALLED):
    # This module hides a bioservices that is installed here.
    (tmp_path / "bioservices.py").write_text(module, encoding="utf-8")
    env = {**os.environ, "PYTHONPATH": str(tmp_path), "PYTHONIOENCODING": "utf-8"}
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True, encoding="utf-8",
                          timeout=60, cwd=tmp_path, env=env)


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.stem)
def test_help_works_without_bioservices(tmp_path, script):
    assert help_testable(script)
    result = _run(tmp_path, script, "--help")
    assert result.returncode == 0, result.stderr
    assert "usage:" in result.stdout


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.stem)
def test_a_real_run_without_bioservices_says_how_to_install_it(tmp_path, script):
    result = _run(tmp_path, script, *ARGS[script.stem])
    assert result.returncode == 1
    assert "uv pip install bioservices" in result.stderr
    assert "Traceback" not in result.stderr


def test_compound_lookup_names_the_release_that_kegg_needs(tmp_path):
    script = SKILLS / "bioservices" / "scripts" / "compound_cross_reference.py"
    result = _run(tmp_path, script, "Geldanamycin", module=KEGG_REJECTS_ORGANISM_LIST.format(version="1.16.0"))
    assert result.returncode == 1
    assert "KEGG rejects the organism list request that bioservices 1.16.0 sends" in result.stdout
    assert "uv pip install bioservices==1.16.1" in result.stdout


def test_compound_lookup_does_not_blame_a_current_release(tmp_path):
    script = SKILLS / "bioservices" / "scripts" / "compound_cross_reference.py"
    result = _run(tmp_path, script, "Geldanamycin", module=KEGG_REJECTS_ORGANISM_LIST.format(version="1.16.1"))
    assert result.returncode == 1
    assert "'HTTPResponseError' object has no attribute 'split'" in result.stdout
    assert "Upgrade" not in result.stdout


# UniChem matches the ChEBI ID of a compound, not its KEGG ID. The calls are recorded in `calls`.
FAKE_SERVICES = """
version = "1.16.1"
calls = []
class KEGG:
    def find(self, database, query):
        return "cpd:C11222\\tGeldanamycin"
    def get(self, entry):
        return "ENTRY       C11222\\nNAME        Geldanamycin\\nDBLINKS     ChEBI: 5292\\n///"
class UniChem:
    def get_compounds(self, compound, source_type):
        calls.append((compound, source_type))
        if (compound, source_type) != ("CHEBI:5292", "chebi"):
            return {"compounds": [], "response": "Not found"}
        return {"compounds": [{"sources": [{"shortName": "drugbank", "compoundId": "DB02424"},
                                           {"shortName": "chembl", "compoundId": "CHEMBL278315"}]}]}
class ChEBI:
    def getCompleteEntity(self, chebi_id):
        return None
class ChEMBL:
    def get_molecule(self, chembl_id):
        return {"pref_name": "GELDANAMYCIN"}
"""


def test_compound_lookup_finds_the_chembl_id_through_the_chebi_id(tmp_path):
    script = SKILLS / "bioservices" / "scripts" / "compound_cross_reference.py"
    result = _run(tmp_path, script, "Geldanamycin", module=FAKE_SERVICES)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "ChEMBL ID: CHEMBL278315" in result.stdout
    assert "Mapping CHEBI:5292 to ChEMBL" in result.stdout
    assert "get_compound_id_from_kegg" not in result.stdout


def test_compound_lookup_says_when_the_kegg_entry_has_no_chebi_id(tmp_path):
    script = SKILLS / "bioservices" / "scripts" / "compound_cross_reference.py"
    module = FAKE_SERVICES.replace("DBLINKS     ChEBI: 5292\\n", "")
    result = _run(tmp_path, script, "Geldanamycin", module=module)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "No ChEBI ID in the KEGG entry" in result.stdout
    assert "ChEMBL ID:" not in result.stdout


def test_compound_lookup_tells_a_failed_unichem_request_from_a_missing_mapping(tmp_path):
    script = SKILLS / "bioservices" / "scripts" / "compound_cross_reference.py"
    failed = FAKE_SERVICES.replace(
        'return {"compounds": [{"sources"',
        'return {}\n        return {"compounds": [{"sources"',
    )
    result = _run(tmp_path, script, "Geldanamycin", module=failed)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "UniChem did not answer" in result.stdout
    assert "No ChEMBL mapping found" not in result.stdout

    missing = FAKE_SERVICES.replace("CHEMBL278315", "")
    result = _run(tmp_path, script, "Geldanamycin", module=missing.replace('"compoundId": ""', '"compoundId": ""'))
    assert "UniChem did not answer" not in result.stdout
    assert "No ChEMBL mapping found" in result.stdout
