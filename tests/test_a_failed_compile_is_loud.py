"""A LaTeX run that produced nothing must not look like a one-page document.

The bug this pins, found by reading the code rather than by a failure:

`compile_resume()` and `compile_letter()` called `subprocess.run` with neither
`check=True` nor any inspection of `.returncode`, and nothing removed the target
PDF before the run. So an aborted recompile left the PREVIOUS run's PDF sitting
on disk, `_pages()` read it as one page, `fit()` reported clean, and every
downstream check ran against a document that did not correspond to its own
.tex: the text-layer extraction, the claims audit, the letter audit, all of it.

The failure is silent by construction. The file exists, it is a valid PDF, and
it is the wrong one. The candidate would have attached last application's
resume to this application.

`_pages()` makes it worse rather than better: it returns 9 when it cannot read
a PDF at all, which reads as "too long", so a genuinely missing document would
have been trimmed against rather than reported.

LaTeX is not installed in the cloud containers this repo runs in, so these
stub the engine rather than invoking it. That is the right level anyway: what
is under test is the contract between the compile step and its callers, not
whether lualatex works.
"""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import fit_to_page as F  # noqa: E402


class _Result:
    def __init__(self, returncode=0, stdout=b""):
        self.returncode, self.stdout, self.stderr = returncode, stdout, b""


class TheCompileStepRefusesToGuess(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.pdf = os.path.join(self.tmp.name, "out.pdf")

    def _run(self, engine_writes_pdf, stdout=b"", passes=1):
        def fake(cmd, cwd=None, capture_output=False, **kw):
            if engine_writes_pdf:
                with open(self.pdf, "wb") as fh:
                    fh.write(b"%PDF-1.4\n")
            return _Result(0, stdout)
        with mock.patch.object(F.subprocess, "run", side_effect=fake), \
                mock.patch.object(F, "_pages", return_value=1):
            return F._compile("lualatex", "x.tex", self.tmp.name, self.pdf, passes)

    def test_a_run_that_produces_a_pdf_returns_its_page_count(self):
        self.assertEqual(1, self._run(engine_writes_pdf=True))

    def test_a_run_that_produces_nothing_raises(self):
        with self.assertRaises(F.CompileFailed):
            self._run(engine_writes_pdf=False)

    def test_the_stale_pdf_is_out_of_the_way_during_the_run(self):
        """The exact shape of the bug: a previous PDF read as a failed run's result. It is
        moved aside while LaTeX runs, so its absence afterwards is the failure, and the run
        raises; then it is put back, because deleting it lost the only PDF a computer with
        no LaTeX had (the earlier one goes only once a new one is made)."""
        with open(self.pdf, "wb") as fh:
            fh.write(b"%PDF-1.4\n% last application's resume\n")
        seen = []

        def fake(cmd, cwd=None, capture_output=False, **kw):
            seen.append(os.path.exists(self.pdf))
            return _Result(0, b"")
        with mock.patch.object(F.subprocess, "run", side_effect=fake):
            with self.assertRaises(F.CompileFailed):
                F._compile("lualatex", "x.tex", self.tmp.name, self.pdf)
        self.assertEqual([False], seen, "LaTeX ran with the previous PDF in place")
        with open(self.pdf, "rb") as fh:
            self.assertIn(b"last application's resume", fh.read())

    def test_a_new_pdf_replaces_the_earlier_one(self):
        with open(self.pdf, "wb") as fh:
            fh.write(b"%PDF-1.4\n% last application's resume\n")
        self.assertEqual(1, self._run(engine_writes_pdf=True))
        with open(self.pdf, "rb") as fh:
            self.assertNotIn(b"last application's resume", fh.read())
        self.assertEqual(["out.pdf"], os.listdir(self.tmp.name))

    def test_the_error_carries_the_latex_error_line(self):
        log = b"This is LuaTeX\n! Undefined control sequence.\nl.42 \\nosuch\n"
        with self.assertRaises(F.CompileFailed) as caught:
            self._run(engine_writes_pdf=False, stdout=log)
        self.assertIn("Undefined control sequence", str(caught.exception))

    def test_a_missing_pdf_is_never_reported_as_a_page_count(self):
        """`_pages` returns 9 for an unreadable PDF; that must not escape."""
        def fake(cmd, cwd=None, capture_output=False, **kw):
            return _Result(0, b"")
        with mock.patch.object(F.subprocess, "run", side_effect=fake):
            with self.assertRaises(F.CompileFailed):
                F._compile("lualatex", "x.tex", self.tmp.name, self.pdf)

    def test_every_pass_runs_and_the_check_is_after_the_last(self):
        calls = []

        def fake(cmd, cwd=None, capture_output=False, **kw):
            calls.append(cmd)
            with open(self.pdf, "wb") as fh:
                fh.write(b"%PDF-1.4\n")
            return _Result(0, b"")
        with mock.patch.object(F.subprocess, "run", side_effect=fake), \
                mock.patch.object(F, "_pages", return_value=1):
            F._compile("lualatex", "x.tex", self.tmp.name, self.pdf, passes=2)
        self.assertEqual(2, len(calls))


class BothEntryPointsGoThroughIt(unittest.TestCase):
    """A second compile path that skipped the check is the whole bug again."""

    def test_neither_entry_point_calls_subprocess_directly(self):
        # compile_resume and compile_letter must delegate to _compile, which is where
        # the failure check lives: with the engine producing nothing, each one fails
        # loudly, and each runs its own engine.
        engines = []

        def nothing(cmd, cwd=None, capture_output=False, **kw):
            engines.append(cmd[0])
            return _Result(0, b"")
        with mock.patch.object(F.subprocess, "run", side_effect=nothing), \
                mock.patch.object(F, "resume_pdf", return_value="/nonexistent/r.pdf"), \
                mock.patch.object(F, "letter_pdf", return_value="/nonexistent/l.pdf"):
            with self.assertRaises(F.CompileFailed):
                F.compile_resume("Acme")
            with self.assertRaises(F.CompileFailed):
                F.compile_letter("Acme")
        self.assertEqual(["lualatex", "xelatex"], engines)


if __name__ == "__main__":
    unittest.main()


class AFailedCompileStillSavesWhatWasFitted(unittest.TestCase):
    """A compile that failed partway through a batch exited before the save, so the drafts
    already fitted and compiled no longer matched drafts.json."""

    def test_the_fitted_drafts_are_saved_and_the_failed_one_is_kept_as_it_came(self):
        import json
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "drafts.json")
        apps = [{"abbr": "WL", "company": "Wexmoor Lending", "general": True},
                {"abbr": "OF", "company": "Ottergate Foods", "general": True}]
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(apps, fh)

        def fake_fit(a):
            a["trimmed"] = True
            if a["abbr"] == "OF":
                raise F.CompileFailed("no document came out")
            return (1, 40), 0

        with mock.patch.object(F, "fit", side_effect=fake_fit), \
                mock.patch.object(F.R, "check_batch"), \
                mock.patch.object(F.docpaths, "has_letter", return_value=False):
            self.assertEqual(F.main([path]), 1)
        with open(path, encoding="utf-8") as fh:
            saved = json.load(fh)
        self.assertTrue(saved[0].get("trimmed"))
        self.assertNotIn("trimmed", saved[1])
