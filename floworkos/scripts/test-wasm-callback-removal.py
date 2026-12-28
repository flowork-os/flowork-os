#!/usr/bin/env python3
import subprocess
import json
from pathlib import Path


root = Path(__file__).resolve().parent.parent
flow_root = root.parent / "FlowCode"
compiler = flow_root / "bin/flow_wasm"
runner = flow_root / "examples/wasm_selfhosted/run.mjs"
source = flow_root / "examples/wasm_selfhosted/closure_map_delete_lifecycle.flow"
output = root / "build/closure-map-delete-lifecycle.wasm"
output.parent.mkdir(parents=True, exist_ok=True)

if not compiler.is_file() or not runner.is_file():
    raise SystemExit("Build the FlowCode WASM toolchain before testing callback removal.")

build = subprocess.run(
    [str(compiler), str(source), str(output)],
    cwd=flow_root,
    capture_output=True,
    text=True,
)
if build.returncode != 0:
    raise SystemExit(build.stdout + build.stderr)

run = subprocess.run(
    ["node", str(runner), str(output)],
    cwd=flow_root,
    capture_output=True,
    text=True,
    timeout=15,
)
if run.returncode != 0:
    raise SystemExit(run.stdout + run.stderr)
try:
    envelope = json.loads(run.stdout)
except json.JSONDecodeError as error:
    raise SystemExit(f"WASM runner returned invalid JSON: {run.stdout!r}") from error
actual = envelope.get("out")
expected = ["1", "1", "0", "0", "0", "15", "15"]
if actual != expected:
    raise SystemExit(
        f"WASM callback map removal mismatch: expected={expected!r} "
        f"actual={actual!r}"
    )

print("WASM callback map removal lifecycle: PASS")
