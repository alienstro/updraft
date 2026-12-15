"""cli: the updraft command. Owned by the cli-shots part."""

from updraft.cli.confirm import TerminalConfirmer
from updraft.cli.main import main

__all__ = ["TerminalConfirmer", "main"]
