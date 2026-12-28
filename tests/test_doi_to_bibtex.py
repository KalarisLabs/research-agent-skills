"""doi_to_bibtex.py must accept a DOI however it is written. No network."""

import importlib.util
from types import SimpleNamespace

import pytest
from script_inventory import SKILLS

SCRIPT = SKILLS / "citation-management" / "scripts" / "doi_to_bibtex.py"


def _requested_url(doi):
    spec = importlib.util.spec_from_file_location("doi_to_bibtex", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    urls = []

    def get(url, **_):
        urls.append(url)
        return SimpleNamespace(status_code=200, text="@article{x}")

    # Skip __init__, which needs requests.
    converter = object.__new__(module.DOIConverter)
    converter.session = SimpleNamespace(get=get)
    assert converter.doi_to_bibtex(doi)
    return urls


@pytest.mark.parametrize("prefix", [
    "",
    "doi.org/",
    "dx.doi.org/",
    "https://doi.org/",
    "http://doi.org/",
    "https://dx.doi.org/",
    "http://dx.doi.org/",
    "HTTPS://DOI.ORG/",
    "doi:",
    "DOI: ",
])
def test_every_way_of_writing_a_doi(prefix):
    assert _requested_url(f" {prefix}10.1038/nature12373 ") == ["https://doi.org/10.1038/nature12373"]


def test_a_prefix_inside_the_doi_is_kept():
    assert _requested_url("https://doi.org/10.1234/doi:5") == ["https://doi.org/10.1234/doi:5"]
