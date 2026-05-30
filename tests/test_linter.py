"""Unit tests for the OpenSCAD SublimeLinter regex.

These run without Sublime Text by stubbing the `SublimeLinter.lint` import,
then exercising the linter's *real* regex (imported from linter.py) against
sample `openscad` output. SublimeLinter compiles linter regexes with no flags
(re_flags = 0), so we compile the same way here.

This covers the most failure-prone part of the linter — turning OpenSCAD's
stderr into (severity, line, message). A full in-Sublime integration test could
be added later via UnitTesting + a headless-Sublime CI job.
"""
import importlib.util
import os
import re
import sys
import types
import unittest


def _load_openscad_linter():
    # Stub SublimeLinter so linter.py can be imported outside Sublime Text.
    sl = types.ModuleType("SublimeLinter")
    sl_lint = types.ModuleType("SublimeLinter.lint")

    class Linter:  # minimal stand-in for SublimeLinter.lint.Linter
        pass

    sl_lint.Linter = Linter
    sys.modules.setdefault("SublimeLinter", sl)
    sys.modules.setdefault("SublimeLinter.lint", sl_lint)

    path = os.path.join(os.path.dirname(__file__), os.pardir, "linter.py")
    spec = importlib.util.spec_from_file_location("openscad_linter_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.Openscad


class OpenscadRegexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.Openscad = _load_openscad_linter()
        # SublimeLinter compiles with re_flags = 0 — match that exactly.
        cls.rx = re.compile(cls.Openscad.regex)

    def _groups(self, line):
        match = self.rx.match(line)
        self.assertIsNotNone(match, "regex failed to match: %r" % line)
        return match.groupdict()

    def test_overwritten_variable_warns_on_the_overwrite_line(self):
        g = self._groups(
            'WARNING: "outer" was assigned on line 27 but was overwritten '
            "in file part.scad, line 29"
        )
        self.assertEqual(g["warning"], "WARNING")
        self.assertIsNone(g["error"])
        self.assertEqual(g["line"], "29")

    def test_unknown_variable_warns(self):
        g = self._groups(
            'WARNING: Ignoring unknown variable "foo" in file part.scad, line 3'
        )
        self.assertEqual(g["warning"], "WARNING")
        self.assertEqual(g["line"], "3")

    def test_parser_error_is_an_error(self):
        g = self._groups("ERROR: Parser error: syntax error in file part.scad, line 2")
        self.assertEqual(g["error"], "ERROR")
        self.assertEqual(g["line"], "2")

    def test_message_excludes_the_in_file_suffix(self):
        g = self._groups(
            'WARNING: Ignoring unknown variable "foo" in file part.scad, line 3'
        )
        self.assertEqual(g["message"], 'Ignoring unknown variable "foo"')

    def test_non_diagnostic_lines_do_not_match(self):
        for noise in (
            "Compiling design (CSG Tree generation)...",
            "group() {",
            "Geometries in cache: 3",
            "",
        ):
            self.assertIsNone(self.rx.match(noise), "should not match: %r" % noise)


if __name__ == "__main__":
    unittest.main()
