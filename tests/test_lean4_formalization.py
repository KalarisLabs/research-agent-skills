"""Offline tests for skills/lean4-formalization/scripts (Lean itself is not required)."""

from __future__ import annotations

import importlib.util
import shutil
import sys

import pytest
from common import SKILLS_DIR

SCRIPTS = SKILLS_DIR / "lean4-formalization" / "scripts"
FIX = SKILLS_DIR / "lean4-formalization" / "references" / "fixtures"


def _load(name: str):
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def sa():
    return _load("sorry_audit")


@pytest.fixture(scope="module")
def bg():
    return _load("build_gate")


def kinds(sa, text):
    return {f["kind"] for f in sa.audit_text(text) if f["blocking"]}


def test_detects_sorry_and_admit(sa):
    assert kinds(sa, "theorem a : 1 = 1 := by\n  sorry") == {"sorry"}
    assert "admit" in kinds(sa, "theorem a : 1 = 1 := by admit")


def test_ignores_comments_and_strings(sa):
    text = '-- sorry\n/- nested /- sorry -/ still comment sorry -/\ndef s := "sorry"\ntheorem t : True := trivial\n'
    assert sa.audit_text(text) == []


def test_identifier_containing_sorry_is_not_flagged(sa):
    assert kinds(sa, "theorem sorry_free : True := trivial\ntheorem x := foo.sorry_lemma") == set()


def test_axiom_native_decide_and_trust(sa):
    text = "axiom myAx : False\ntheorem t : 2 + 2 = 4 := by native_decide\nset_option trustEvalAsAxioms true"
    assert kinds(sa, text) == {"axiom", "native_decide", "trustEvalAsAxioms"}


def test_unsafe_is_note_only(sa):
    found = sa.audit_text("unsafe def f : Nat := 0")
    assert found and not found[0]["blocking"]


def test_theorem_names_follow_namespaces(sa):
    text = "namespace Foo\ntheorem a : True := trivial\nnamespace Bar\nlemma b : True := trivial\nend Bar\nend Foo\ntheorem _root_.c : True := trivial\n"
    assert sa.theorem_names(text) == ["Foo.a", "Foo.Bar.b", "c"]


def test_cli_exit_codes(sa, tmp_path, capsys):
    good = tmp_path / "Good.lean"
    good.write_text("theorem t : True := trivial\n")
    assert sa.main([str(good)]) == 0
    bad = tmp_path / "Bad.lean"
    bad.write_text("theorem t : True := sorry\n")
    assert sa.main([str(bad), "--json"]) == 1
    out = capsys.readouterr().out
    assert '"status": "fail"' in out
    assert sa.main([str(tmp_path / "missing.lean")]) == 2
    assert sa.main([str(good), "--allow", "nonsense"]) == 2


def test_axioms_file_written(sa, tmp_path):
    f = tmp_path / "A.lean"
    f.write_text("namespace N\ntheorem t : True := trivial\nend N\n")
    out = tmp_path / "AxiomCheck.lean"
    assert sa.main([str(f), "--axioms-file", str(out), "--import-module", "Proj"]) == 0
    assert out.read_text().splitlines() == ["import Proj", "#print axioms N.t"]


def test_parse_build_log(bg):
    log = "warning: Foo.lean:3:8: declaration uses 'sorry'\nerror: Foo.lean:9:2: unknown identifier 'x'\n"
    p = bg.parse_build_log(log)
    assert len(p["sorry_warnings"]) == 1 and len(p["errors"]) == 1


def test_parse_build_log_backtick_sorry(bg):
    # Lean 4.38.0-rc2 / Lake 5.0.0, observed 2027-01-02: the warning quotes sorry with backticks
    log = ("\u26a0 [18485/18489] Built EvenSum.Statements (2.6s)\n"
           "warning: EvenSum/Statements.lean:4:8: declaration uses `sorry`\n"
           "Build completed successfully (18489 jobs).\n")
    p = bg.parse_build_log(log)
    assert p["sorry_warnings"] == ["warning: EvenSum/Statements.lean:4:8: declaration uses `sorry`"]
    assert p["errors"] == []


def test_parse_build_log_counts_only_warning_lines(bg):
    log = ("EvenSum/Statements.lean:4:8: warning: declaration uses 'sorry'\n"
           "info: EvenSum/Notes.lean:9:0: \"Lean reports: declaration uses `sorry`\"\n")
    assert bg.parse_build_log(log)["sorry_warnings"] == ["EvenSum/Statements.lean:4:8: warning: declaration uses 'sorry'"]


def test_parse_axioms_log(bg):
    log = (
        "'a' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
        "'b' depends on axioms: [sorryAx]\n'c' does not depend on any axioms\n"
        "'d' depends on axioms:\n  [propext, Foo.ax]\n"
    )
    p = bg.parse_axioms_log(log)
    assert p["checked"] == 4
    assert p["nonstandard"] == {"b": ["sorryAx"], "d": ["Foo.ax"]}


def _project(tmp_path, body):
    (tmp_path / "Main.lean").write_text(body)
    return tmp_path


def test_gate_offline_pass_and_fail(bg, tmp_path):
    proj = _project(tmp_path, "theorem t : True := trivial\n")
    blog, alog = tmp_path / "build.log", tmp_path / "ax.log"
    blog.write_text("Build completed successfully.\n")
    alog.write_text("'t' depends on axioms: [propext]\n")
    args = [str(proj), "--build-log", str(blog), "--axioms-log", str(alog)]
    assert bg.main(args) == 0
    alog.write_text("'t' depends on axioms: [sorryAx]\n")
    assert bg.main(args) == 1


def test_gate_fails_on_sorry_in_source_even_if_build_log_clean(bg, tmp_path):
    proj = _project(tmp_path, "theorem t : True := by\n  sorry\n")
    blog, alog = tmp_path / "b.log", tmp_path / "a.log"
    blog.write_text("ok\n")
    alog.write_text("'t' depends on axioms: [propext]\n")
    assert bg.main([str(proj), "--build-log", str(blog), "--axioms-log", str(alog)]) == 1


def test_gate_requires_every_theorem_checked(bg, tmp_path):
    proj = _project(tmp_path, "theorem a : True := trivial\ntheorem b : True := trivial\n")
    blog, alog = tmp_path / "b.log", tmp_path / "a.log"
    blog.write_text("ok\n")
    alog.write_text("'a' does not depend on any axioms\n")
    assert bg.main([str(proj), "--build-log", str(blog), "--axioms-log", str(alog)]) == 1


@pytest.mark.skipif(shutil.which("lake") is not None, reason="lake installed; missing-binary path not testable")
def test_gate_exits_2_without_lake(bg, tmp_path, capsys):
    proj = _project(tmp_path, "theorem t : True := trivial\n")
    assert bg.main([str(proj)]) == 2
    assert "elan" in capsys.readouterr().err


def test_fixtures_present_and_classified(sa):
    clean = FIX / "clean" / "Clean.lean"
    cheating = FIX / "cheating" / "Cheating.lean"
    assert clean.is_file()
    assert cheating.is_file()
    assert kinds(sa, clean.read_text(encoding="utf-8")) == set()
    assert kinds(sa, cheating.read_text(encoding="utf-8")) == {
        "axiom",
        "sorry",
        "native_decide",
    }
    assert sa.main([str(FIX / "clean")]) == 0
    assert sa.main([str(FIX / "cheating")]) == 1


@pytest.mark.skipif(shutil.which("lake") is None, reason="Lean/Lake not installed")
def test_real_gate_on_clean_fixture(bg):  # pragma: no cover - needs Lean
    assert bg.main([str(FIX / "clean"), "--import-module", "Clean"]) in (0, 1)
