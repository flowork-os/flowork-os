#!/usr/bin/env python3
import subprocess
from pathlib import Path


root = Path(__file__).resolve().parent.parent
flow_root = root.parent / "FlowCode"
flowc = flow_root / "bin/flowc"
flow = flow_root / "bin/flow"
source = root / "examples/callback-registry.flow"
native = root / "build/callback-registry-native"
bytecode = root / "build/callback-registry.flowc"

if not flowc.is_file() or not flow.is_file():
    raise SystemExit("Build the FlowCode toolchain before testing callback registry.")

subprocess.run(
    [str(flow), "fmt", "--check", str(source)],
    cwd=flow_root,
    check=True,
    capture_output=True,
    text=True,
)
subprocess.run(
    [str(flow), "check", str(source)],
    cwd=flow_root,
    check=True,
    capture_output=True,
    text=True,
)

native_build = subprocess.run(
    [str(flowc), "build", str(source), "-o", str(native), "--native"],
    cwd=flow_root,
    capture_output=True,
    text=True,
)
if native_build.returncode != 0:
    raise SystemExit(native_build.stdout + native_build.stderr)

native_run = subprocess.run(
    [str(native)],
    cwd=flow_root,
    capture_output=True,
    text=True,
    timeout=10,
)
if native_run.returncode != 0:
    raise SystemExit(native_run.stdout + native_run.stderr)
if native_run.stdout != "false\n":
    raise SystemExit(f"Native callback registry mismatch: {native_run.stdout!r}")

bytecode_build = subprocess.run(
    [str(flow), "build", str(source), "-o", str(bytecode)],
    cwd=flow_root,
    capture_output=True,
    text=True,
)
if bytecode_build.returncode != 0:
    raise SystemExit(bytecode_build.stdout + bytecode_build.stderr)

vm_run = subprocess.run(
    [str(flow), "debug", "run", str(bytecode)],
    cwd=flow_root,
    capture_output=True,
    text=True,
    timeout=10,
)
if vm_run.returncode != 0:
    raise SystemExit(vm_run.stdout + vm_run.stderr)
if vm_run.stdout != "false\n":
    raise SystemExit(f"VM callback registry mismatch: {vm_run.stdout!r}")

print("FloworkOS callback registry native/VM lifecycle: PASS")
