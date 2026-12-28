"""scientific-schematics warns when the OpenRouter key is typed on the command line, and only then."""

import importlib.util
import sys
from types import SimpleNamespace

import pytest
from common import SKILLS_DIR

SCRIPTS = SKILLS_DIR / "scientific-schematics" / "scripts"


class Generator:
    def __init__(self, **kwargs):
        pass

    def generate_iterative(self, **kwargs):
        return {"success": False}


def run(monkeypatch, name, *args):
    # The script exits at import without requests, which the test environment does not install.
    monkeypatch.setitem(sys.modules, "requests", SimpleNamespace())
    spec = importlib.util.spec_from_file_location(f"schematics_{name}", SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # Nothing may reach the network: stop before the request is made.
    if name == "generate_schematic":
        monkeypatch.setattr(module.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=0))
    else:
        monkeypatch.setattr(module, "ScientificSchematicGenerator", Generator)
    monkeypatch.setattr(sys, "argv", [name, "a diagram", "-o", "out.png", *args])
    with pytest.raises(SystemExit):
        module.main()


@pytest.mark.parametrize("name", ["generate_schematic", "generate_schematic_ai"])
def test_key_from_the_option_warns_without_printing_it(monkeypatch, capsys, name):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    run(monkeypatch, name, "--api-key", "sk-secret")
    out = capsys.readouterr()
    assert "Warning: --api-key" in out.err
    assert "sk-secret" not in out.err + out.out


def test_a_bad_option_does_not_hide_the_warning(monkeypatch, capsys):
    run(monkeypatch, "generate_schematic", "--api-key", "sk-secret", "--iterations", "9")
    assert "Warning: --api-key" in capsys.readouterr().err


@pytest.mark.parametrize("name", ["generate_schematic", "generate_schematic_ai"])
def test_key_from_the_environment_is_silent(monkeypatch, capsys, name):
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-secret")
    run(monkeypatch, name)
    assert "Warning: --api-key" not in capsys.readouterr().err
