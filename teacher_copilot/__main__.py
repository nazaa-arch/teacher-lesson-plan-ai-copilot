"""Module entrypoint for `python -m teacher_copilot`."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
