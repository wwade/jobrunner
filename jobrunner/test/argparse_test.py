from __future__ import absolute_import, division, print_function

import argparse
from contextlib import redirect_stdout
from io import StringIO
import unittest

from jobrunner.argparse import addArgumentParserBaseFlags, baseParsedArgsToArgList
from jobrunner.main import parseArgs


class TestDebugArgument(unittest.TestCase):
    def test_debug_flag_no_argument(self):
        """Test --debug without an argument uses default (True)"""
        parser = argparse.ArgumentParser()
        addArgumentParserBaseFlags(parser, "test-log")
        args = parser.parse_args(["--debug"])
        self.assertTrue(args.debug)

    def test_debug_flag_with_file(self):
        """Test --debug with a file path"""
        parser = argparse.ArgumentParser()
        addArgumentParserBaseFlags(parser, "test-log")
        args = parser.parse_args(["--debug", "/dev/stderr"])
        self.assertEqual("/dev/stderr", args.debug)

    def test_debug_flag_with_custom_file(self):
        """Test --debug with a custom file path"""
        parser = argparse.ArgumentParser()
        addArgumentParserBaseFlags(parser, "test-log")
        args = parser.parse_args(["--debug", "/tmp/my-debug.log"])
        self.assertEqual("/tmp/my-debug.log", args.debug)

    def test_no_debug_flag(self):
        """Test no --debug flag defaults to False"""
        parser = argparse.ArgumentParser()
        addArgumentParserBaseFlags(parser, "test-log")
        args = parser.parse_args([])
        self.assertFalse(args.debug)

    def test_baseParsedArgsToArgList_debug_true(self):
        """Test baseParsedArgsToArgList with debug=True"""
        parser = argparse.ArgumentParser()
        addArgumentParserBaseFlags(parser, "test-log")
        args = parser.parse_args(["--debug"])
        argv = ["--debug"]
        argList = baseParsedArgsToArgList(argv, args)
        self.assertIn("--debug", argList)
        # When debug is True, only --debug should be in the list
        self.assertEqual(["--debug"], argList)

    def test_baseParsedArgsToArgList_debug_with_file(self):
        """Test baseParsedArgsToArgList with debug=/path/to/file"""
        parser = argparse.ArgumentParser()
        addArgumentParserBaseFlags(parser, "test-log")
        args = parser.parse_args(["--debug", "/dev/stderr"])
        argv = ["--debug", "/dev/stderr"]
        argList = baseParsedArgsToArgList(argv, args)
        self.assertEqual(["--debug", "/dev/stderr"], argList)

    def test_baseParsedArgsToArgList_no_debug(self):
        """Test baseParsedArgsToArgList with no debug flag"""
        parser = argparse.ArgumentParser()
        addArgumentParserBaseFlags(parser, "test-log")
        args = parser.parse_args([])
        argv = []
        argList = baseParsedArgsToArgList(argv, args)
        self.assertEqual([], argList)


class TestJobReferenceHelp(unittest.TestCase):
    def test_help_distinguishes_job_references_from_new_keys(self):
        output = StringIO()
        with redirect_stdout(output), self.assertRaises(SystemExit) as error:
            parseArgs(["--help"])
        self.assertEqual(0, error.exception.code)
        help_text = " ".join(output.getvalue().split())

        self.assertIn("JOB_REF can be a full job key", help_text)
        self.assertIn(
            "substring of a current or recent job's command line", help_text
        )
        self.assertIn("-k KEY, --key KEY", help_text)
        self.assertIn("Assign an explicit key to the new job", help_text)
        self.assertIn("-b JOB_REF, --blocked-by JOB_REF", help_text)
        self.assertIn("-B JOB_REF, --blocked-by-success JOB_REF", help_text)
        self.assertIn("-s JOB_REF, --show JOB_REF", help_text)
        self.assertIn("--delete KEY", help_text)
        self.assertIn("Remove inactive job by its exact key", help_text)
