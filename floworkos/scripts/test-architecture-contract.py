#!/usr/bin/env python3
from pathlib import Path


root = Path(__file__).resolve().parent.parent
architect = (root / "docs" / "ARCHITECT.md").read_text(encoding="utf-8")
roadmap = (root.parent / "roadmap.md").read_text(encoding="utf-8")

required_architecture = (
    "Linux `x86_64`",
    "DRM/KMS",
    "evdev",
    "Slint",
    "FlowCode",
)
required_errors = (
    "ERR_UNSUPPORTED_CAP",
    "ERR_DENIED",
    "ERR_TIMEOUT",
    "ERR_RESOURCE_EXHAUSTED",
)

for token in required_architecture:
    if token not in architect:
        raise SystemExit(f"Missing locked stack token: {token}")
for token in required_errors:
    if token not in architect:
        raise SystemExit(f"Missing error contract: {token}")
for forbidden in ("X11/X.Org", "Wayland", "external display server/compositor"):
    if forbidden not in architect:
        raise SystemExit(f"Missing forbidden-boundary statement: {forbidden}")
if "no project-owned C++/Rust/other-language host or adapter" not in architect:
    raise SystemExit("Missing prohibited host/adapter boundary")
if "FO-0 —" not in roadmap and "FO-0 — Kunci kontrak" not in roadmap:
    print("FO-0 roadmap entry is closed")
