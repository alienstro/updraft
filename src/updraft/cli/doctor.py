"""`updraft doctor`: permissions, keys and the model spec, with plain fixes."""

from __future__ import annotations

import os
import platform
import sys

DEFAULT_MODEL = "anthropic:claude-sonnet-5-5"
KEY_VARS = ["ANTHROPIC_API_KEY", "OPENAI_API_KEY", "UPDRAFT_API_KEY", "UPDRAFT_BASE_URL"]


def model_spec(arg: str | None = None) -> str:
    return arg or os.environ.get("UPDRAFT_MODEL") or DEFAULT_MODEL


def run_doctor() -> int:
    print("Updraft doctor")
    print("OS: %s %s" % (platform.system(), platform.release()))
    print("Python: %s" % sys.version.split()[0])
    print("")
    print("Permissions")
    try:
        from updraft.act import default_permission_probe

        for st in default_permission_probe().check():
            state = "unknown" if st.granted is None else ("granted" if st.granted else "missing")
            print("  %s: %s. %s" % (st.name, state, st.fix))
    except Exception as e:  # doctor never fails
        print("  Could not check permissions: %s" % e)
    print("")
    print("Keys (only set or missing, never the value)")
    for var in KEY_VARS:
        print("  %s: %s" % (var, "set" if os.environ.get(var) else "missing"))
    print("")
    spec = model_spec()
    print("Model: %s" % spec)
    try:
        from updraft.core import make_model

        make_model(spec)
        print("  The model spec parses.")
    except Exception as e:
        print("  The model spec does not parse: %s" % e)
    return 0
