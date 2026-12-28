"""scientific-slides warns when the OpenRouter key is typed on the command line, and only then."""

import importlib.util
import sys

from common import SKILLS_DIR

PATH = SKILLS_DIR / "scientific-slides" / "scripts" / "_nano_banana_common.py"


def load():
    spec = importlib.util.spec_from_file_location("slides_nano_banana_common", PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_key_from_the_option_warns_without_printing_it(monkeypatch, capsys):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    assert load().resolve_api_key("sk-secret") == "sk-secret"
    out = capsys.readouterr()
    assert "--api-key" in out.err
    assert "sk-secret" not in out.err + out.out


def test_key_from_the_environment_is_silent(monkeypatch, capsys):
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-secret")
    module = load()
    key = module.resolve_api_key(None)
    # The scripts pass the resolved key on to the client, which must stay silent too.
    assert module.OpenRouterImageClient(api_key=key).api_key == "sk-secret"
    assert capsys.readouterr().err == ""
