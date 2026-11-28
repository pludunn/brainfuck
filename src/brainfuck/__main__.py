from typing import TextIO

import click

from . import compile as compile_brainfuck
from . import execute


@click.command(name="brainfuck", help="A simple Brainfuck interpreter and compiler.")
@click.option("--compile", "-c", "compile_enabled", is_flag=True, help="Compile the Brainfuck code to Python.")
@click.option("--file", "-f", type=click.File("r"), help="Path to the Brainfuck source file.", required=True)
@click.option("--output", "-o", type=click.File("w"), help="Path to the output file for compiled Python code. Cannot be used without --compile.", required=False)
def main(compile_enabled: bool, file: TextIO, output: TextIO | None = None) -> None:
    brainfuck_code = file.read()
    if compile_enabled:
        compiled_code = compile_brainfuck(brainfuck_code)
        if output is not None:
            output.write(compiled_code)
        else:
            raise click.UsageError("Output file must be specified when using --compile.")
    else:
        execute(brainfuck_code)

if __name__ == "__main__":
    main()
