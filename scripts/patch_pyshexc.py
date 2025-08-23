#!/usr/bin/env python3
import fileinput
import sys
from pathlib import Path


def main():
    # Locate your virtualenv's site-packages
    venv = Path(sys.prefix)
    lexer_file = (
        venv
        / "lib"
        / f"python{sys.version_info.major}.{sys.version_info.minor}"
        / "site-packages"
        / "pyshexc/parser/ShExDocLexer.py"
    )

    if not lexer_file.exists():
        print(f"File not found: {lexer_file}")
        sys.exit(1)

    # Apply the patch
    for line in fileinput.input(lexer_file, inplace=True):
        print(
            line.replace("from typing.io import TextIO", "from typing import TextIO"),
            end="",
        )

    print("Patched ShExDocLexer.py successfully ✅")


if __name__ == "__main__":
    main()
