"""Unit and CLI tests for validate_python_version.py."""

import argparse
import io
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPT_PATH = os.path.join(SCRIPT_DIR, "validate_python_version.py")
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import validate_python_version as vpv  # noqa: E402


class TestParseVersion(unittest.TestCase):
    """Tests for parse_version and version_str."""

    def test_valid_versions(self):
        cases = {
            "3": (3, 0, 0),
            "3.8": (3, 8, 0),
            "3.11.6": (3, 11, 6),
            " 3.9 ": (3, 9, 0),
            "0": (0, 0, 0),
            "0.0.0": (0, 0, 0),
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(vpv.parse_version(raw), expected)

    def test_invalid_versions(self):
        invalid = [
            "",
            "   ",
            "3.",
            ".8",
            "3..8",
            "3.a",
            "-3.8",
            "+3.8",
            "3.8rc1",
            "3.\u00b2",
            "3.11.6.1",
        ]
        for raw in invalid:
            with self.subTest(raw=raw):
                with self.assertRaises(argparse.ArgumentTypeError):
                    vpv.parse_version(raw)

    def test_version_str(self):
        self.assertEqual(vpv.version_str((3, 15, 0)), "3.15.0")


class TestMainLogic(unittest.TestCase):
    """Unit tests for main() with controlled sys.version_info."""

    def _run_main(self, argv, version_tuple=(3, 11, 6)):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with patch.object(sys, "version_info", version_tuple), patch.object(
            sys, "argv", ["validate_python_version.py"] + argv
        ), redirect_stdout(stdout), redirect_stderr(stderr):
            rc = vpv.main()
        return rc, stdout.getvalue().strip(), stderr.getvalue().strip()

    def test_no_constraints_prints_version(self):
        rc, out, err = self._run_main([], (3, 11, 6))
        self.assertEqual(rc, 0)
        self.assertEqual(out, "3.11.6")
        self.assertEqual(err, "")

    def test_exact_match_and_mismatch(self):
        rc, out, err = self._run_main(["--exact", "3.11.6"], (3, 11, 6))
        self.assertEqual(rc, 0)
        self.assertIn("OK: Python 3.11.6 satisfies exactly 3.11.6", out)
        self.assertEqual(err, "")

        rc, out, err = self._run_main(["--exact", "3.12"], (3, 11, 6))
        self.assertEqual(rc, 1)
        self.assertEqual(out, "")
        self.assertIn("FAIL: Python 3.11.6 does not satisfy exactly 3.12.0", err)

    def test_exact_zero_version_not_ignored(self):
        rc, out, err = self._run_main(["--exact", "0.0.0"], (3, 11, 6))
        self.assertEqual(rc, 1)
        self.assertEqual(out, "")
        self.assertIn("FAIL: Python 3.11.6 does not satisfy exactly 0.0.0", err)

    def test_min_and_max_inclusive_boundaries(self):
        for ver, expected_rc in [
            ((3, 8, 9), 1),
            ((3, 9, 0), 0),
            ((3, 10, 5), 0),
            ((3, 12, 0), 0),
            ((3, 12, 1), 1),
        ]:
            with self.subTest(ver=ver):
                rc, _, _ = self._run_main(["--min", "3.9", "--max", "3.12"], ver)
                self.assertEqual(rc, expected_rc)

    def test_min_only_and_max_only(self):
        rc, out, _ = self._run_main(["--min", "3.8"], (3, 8, 0))
        self.assertEqual(rc, 0)
        self.assertIn(">= 3.8.0", out)

        rc, _, err = self._run_main(["--max", "3.10"], (3, 11, 0))
        self.assertEqual(rc, 1)
        self.assertIn("<= 3.10.0", err)

    def test_conflicting_flags_and_invalid_range(self):
        rc, _, err = self._run_main(["--exact", "3.11.6", "--min", "3.8"])
        self.assertEqual(rc, 2)
        self.assertIn("Cannot combine --exact with --min/--max", err)

        rc, _, err = self._run_main(["--exact", "3.11.6", "--max", "3.12"])
        self.assertEqual(rc, 2)
        self.assertIn("Cannot combine --exact with --min/--max", err)

        rc, _, err = self._run_main(["--min", "3.12", "--max", "3.9"])
        self.assertEqual(rc, 2)
        self.assertIn("Invalid range", err)


class TestCLISubprocess(unittest.TestCase):
    """End-to-end CLI tests executing the script as a subprocess."""

    def _exec(self, *args):
        return subprocess.run(
            [sys.executable, SCRIPT_PATH, *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_shebang_on_first_line(self):
        with open(SCRIPT_PATH, "r", encoding="utf-8") as fh:
            first_line = fh.readline().rstrip("\r\n")
        self.assertEqual(first_line, "#!/usr/bin/env python")

    def test_cli_current_interpreter(self):
        cur = "{}.{}.{}".format(*sys.version_info[:3])
        higher = "{}.0.0".format(sys.version_info[0] + 1)
        lower = "{}.0.0".format(max(0, sys.version_info[0] - 1))

        res = self._exec()
        self.assertEqual(res.returncode, 0)
        self.assertEqual(res.stdout.strip(), cur)

        res = self._exec("--exact", cur)
        self.assertEqual(res.returncode, 0)
        self.assertIn("OK:", res.stdout)

        res = self._exec("--exact", higher)
        self.assertEqual(res.returncode, 1)
        self.assertIn("FAIL:", res.stderr)

        res = self._exec("--min", lower, "--max", higher)
        self.assertEqual(res.returncode, 0)

        res = self._exec("--min", higher)
        self.assertEqual(res.returncode, 1)

        res = self._exec("--max", lower)
        self.assertEqual(res.returncode, 1)

        res = self._exec("--min", higher, "--max", lower)
        self.assertEqual(res.returncode, 2)

        res = self._exec("--exact", cur, "--min", lower)
        self.assertEqual(res.returncode, 2)

        res = self._exec("--min", "3.11.6.1")
        self.assertEqual(res.returncode, 2)
        self.assertIn("Invalid version", res.stderr)

        res = self._exec("--exact", "3.\u00b2")
        self.assertEqual(res.returncode, 2)
        self.assertIn("Invalid version", res.stderr)


if __name__ == "__main__":
    unittest.main()
