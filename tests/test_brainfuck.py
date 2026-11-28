import io
import runpy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from click.testing import CliRunner

from brainfuck import compile as compile_brainfuck
from brainfuck import execute
from brainfuck.__main__ import main


class BrainfuckTests(unittest.TestCase):
    def test_nested_loops_execute_correctly(self) -> None:
        program = "++[>++[>++++++++++<-]<-]>>+++++++++."
        output = io.StringIO()
        with patch("brainfuck.stdout", output):
            execute(program)
        self.assertEqual(output.getvalue(), "1")

    def test_compiled_nested_loops_match_interpreter(self) -> None:
        program = "++[>++[>++++++++++<-]<-]>>+++++++++."
        output = io.StringIO()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "program.py"
            path.write_text(compile_brainfuck(program))
            with patch("sys.stdout", output):
                runpy.run_path(str(path))
        self.assertEqual(output.getvalue(), "1")

    def test_empty_loop_compiles_to_valid_python(self) -> None:
        compile(compile_brainfuck("[]"), "<brainfuck>", "exec")

    def test_cli_compiles_program_to_python(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "program.bf"
            output = Path(directory) / "program.py"
            source.write_text("+.")
            result = CliRunner().invoke(
                main, ["--compile", "--file", str(source), "--output", str(output)]
            )
            self.assertEqual(result.exit_code, 0, result.output)
            self.assertIn("stdout.write", output.read_text())

    def test_eof_input_is_zero(self) -> None:
        output = io.StringIO()
        with (
            patch("brainfuck.stdin", io.StringIO("")),
            patch("brainfuck.stdout", output),
        ):
            execute(",.")
        self.assertEqual(output.getvalue(), "\0")

    def test_unmatched_brackets_are_rejected(self) -> None:
        for program in ("]", "["):
            with self.subTest(program=program), self.assertRaises(ValueError):
                execute(program)
            with self.subTest(program=program), self.assertRaises(ValueError):
                compile_brainfuck(program)


if __name__ == "__main__":
    unittest.main()
