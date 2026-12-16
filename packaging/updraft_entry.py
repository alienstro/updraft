"""Entry script for the standalone `updraft` binary (see docs/adr/0001-release-binaries.md)."""
import sys

from updraft.cli.main import main

if __name__ == "__main__":
    sys.exit(main())
