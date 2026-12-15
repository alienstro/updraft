# Contributing to Updraft

## Setup

```
git clone <your fork>
cd updraft
make app && make test
```

## Safety rules

1. Tests stay offline. No test may open a network connection or need a key.
2. Dry run stays the default. Live actions need an explicit flag and a confirmation.
3. No vendor SDKs where a thin HTTP client works.
4. No telemetry, of any kind.
5. Dependencies use exact version pins, each with a one-line reason.
6. No secrets in code, tests, fixtures or history. Use fake sample data only.
7. Live macOS code lives in `macos.py` files and is marked `MAC-LIVE`.

## How to add a model provider

1. Add the provider in `src/updraft/core/providers.py`, using a thin HTTP client.
2. Make `make_model` return it for the provider's prefix (for example `name:model`).
3. Add a test that uses a mock transport, so it stays offline.
4. Add a row for it in the README table.
