# coding=utf-8
"""Entry point for ``python -m swgoh_comlink.migrate``; the command line is defined in ``_cli``."""

import sys

from ._cli import main

__all__ = ["main"]

if __name__ == "__main__":
    sys.exit(main())
