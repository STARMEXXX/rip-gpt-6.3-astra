#!/usr/bin/env python3
"""rip: the strongest uncensored local AI your computer can run, through Ollama.

Run:  python3 rip.py            (guided setup)
      python3 rip.py --help     (all commands)
"""
import os
import sys

if sys.version_info < (3, 9):
    sys.stderr.write("rip needs Python 3.9 or newer (this is %d.%d).\n" % sys.version_info[:2])
    sys.exit(1)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rip.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
