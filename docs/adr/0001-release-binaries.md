---
title: Release standalone binaries and a wheel from a tag
status: accepted
date: 2026-12-16
issue: none (owner request in chat, run u4)
---

# 0001: Release standalone binaries and a wheel from a tag

## Context

The owner asked for a Linux and a macOS version of Updraft, built and released by CI.
Updraft is a pure-Python CLI. Most users do not want to set up a Python environment first.
GitHub refuses the macOS runner while this repository is private.

## Decision

- A pushed tag `v*` runs `.github/workflows/release.yml`.
- The workflow builds a universal wheel and a source archive, and one-file PyInstaller binaries
  for `linux-x86_64` (on Ubuntu 22.04, for an older glibc) and `macos-arm64`.
- Each binary must pass an offline smoke test (`updraft demo`) before the release.
- The release needs the wheel and the Linux binary. The macOS binary is attached only when its
  job passes, so a refused macOS runner does not block the release.
- The annotated tag message holds the release title and notes.
- Releases are pre-releases while Updraft is a preview. The binaries are not signed.

## Consequences

- Users can run Updraft without Python. macOS users can install the wheel with `pipx`.
- An unsigned macOS binary needs `xattr -d com.apple.quarantine` once.
- Intel Macs get no binary; they use the wheel.
- The tag must match `version` in `pyproject.toml`, or the workflow stops.

## Other options considered

- Wheel only: simplest, but it needs Python on the machine.
- Signed and notarized macOS app: the right end state, but it needs an Apple Developer account.
- Homebrew tap: useful later, after signed binaries exist.
