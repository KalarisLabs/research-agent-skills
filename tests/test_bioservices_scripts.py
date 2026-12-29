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


# Mirrors bioservices 1.16.1 UniProt validation: search() rejects "tab" and uses new column names;
# retrieve() for database="uniprot" expects txt/xml/rdf/gff/fasta/json and returns a truthy error on 404.
FAKE_UNIPROT = """
version = "1.16.1"
class HTTPResponseError:
    def __init__(self, msg):
        self.msg = msg
    def __repr__(self):
        return f"HTTPResponseError({self.msg})"
class UniProt:
    def __init__(self, verbose=False):
        pass
    def search(self, query, frmt="tsv", columns=None, limit=None):
        if frmt not in ["xlsx", "fasta", "json", "gff", "tsv"]:
            raise ValueError(
                f"Incorrect value provided ({frmt})    Correct values are ['xlsx', 'fasta', 'json', 'gff', 'tsv']"
            )
        if columns != "accession,gene_names,organism_name,length,protein_name":
            return None
        if query == "ZAP70_HUMAN":
            return (
                "Entry\\tGene Names\\tOrganism\\tLength\\tProtein names\\n"
                "P43403\\tZAP70 SRK\\tHomo sapiens (Human)\\t619\\tTyrosine-protein kinase ZAP-70"
            )
        return None
    def retrieve(self, uniprot_id, frmt="json", database="uniprot", include=False):
        if frmt not in ("txt", "xml", "rdf", "gff", "fasta", "json"):
            return HTTPResponseError("400: Bad Request")
        if frmt == "fasta":
            return ">sp|P43403|ZAP70_HUMAN\\nMPDPAAHLPFFYGSISRAEAEEHLKLAGM"
        if uniprot_id == "P43403" and frmt == "txt":
            return "ID   ZAP70_HUMAN             Reviewed;         619 AA.\\nAC   P43403;"
        return HTTPResponseError("404: Not Found")
    def mapping(self, fr, to, query):
        return {}
class KEGG:
    def get_pathway_by_gene(self, gene_id, organism):
        return []
class NCBIblast:
    pass
class QuickGO:
    def Annotation(self, protein, format="tsv"):
        return "GENE PRODUCT DB\\tGENE PRODUCT ID\\tSYMBOL\\tQUALIFIER\\tGO TERM\\tGO ASPECT\\tGO ID\\tGO NAME\\tASPECT"
"""


def test_protein_workflow_searches_uniprot_with_tsv_and_current_columns(tmp_path):
    script = SKILLS / "bioservices" / "scripts" / "protein_analysis_workflow.py"
    result = _run(tmp_path, script, "ZAP70_HUMAN", "--skip-blast", module=FAKE_UNIPROT)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "UniProt ID: P43403" in result.stdout
    assert "Gene names: ZAP70 SRK" in result.stdout
    assert "Organism: Homo sapiens (Human)" in result.stdout
    assert "Length: 619 aa" in result.stdout
    assert "Protein: Tyrosine-protein kinase ZAP-70" in result.stdout


def test_protein_workflow_direct_accession_uses_txt_and_rejects_error_objects(tmp_path):
    script = SKILLS / "bioservices" / "scripts" / "protein_analysis_workflow.py"
    ok = _run(tmp_path, script, "P43403", "--skip-blast", module=FAKE_UNIPROT)
    assert ok.returncode == 0, ok.stdout + ok.stderr
    assert "Found UniProt entry: P43403" in ok.stdout

    missing = _run(tmp_path, script, "O00000", "--skip-blast", module=FAKE_UNIPROT)
    assert missing.returncode == 1, missing.stdout + missing.stderr
    assert "Found UniProt entry: O00000" not in missing.stdout
    assert "No results found" in missing.stdout
