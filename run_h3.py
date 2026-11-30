#!/usr/bin/env python3
"""Local H3 entry point for the active Studio production."""
import sys
from run_pipeline import main

if __name__ == "__main__":
    raise SystemExit(main(["--engine", "h3", *sys.argv[1:]]))
