# FloworkOS — Completed Milestones

## Resolved Blocker Assessment — Not a Completed OS Feature

**FO-5.15.A — Slint public-ABI feasibility decision (2026-12-28):**
Inspected the installed Slint C++ SDK 1.19.1 public headers and shared library.
The public integration surface is C++; `extern "C"` declarations found in the
SDK are internal `cbindgen_private` interfaces, not a supported public C ABI
for UI creation, surfaces, properties, callbacks, event dispatch, and shutdown.
FlowCode FFI `#029` now has only a partial Linux x86-64 subset for
zero-argument `int` imports from `libc.so.6`; it does not supply a supported
Slint ABI or change the locked component boundary. Decision remains **NO-GO**
for the current Slint boundary; do not call private ABI symbols or add a
project-authored non-FlowCode shim. FO-5 and FO-6 stay blocked until Slint offers a suitable
supported API or the owner explicitly revises the contract. The existing
C++/NDJSON LinuxKMS work remains prototype evidence only.

The assessment is complete; it does not mark FO-5, FO-6, or any OS feature
complete.

## Completed Milestones

- [x] **Full Linux/QEMU build and console gate (2026-12-27):**
  `./scripts/build-and-test.sh` rebuilt Linux 7.4 kernel `#4`, initramfs,
  ext4 rootfs, and both creation/retention QEMU boot paths. The FlowCode
  initramfs/rootfs utilities passed mkdir, kernel-release, sync, mount,
  architecture-contract, callback-registry, WASM callback-removal, and
  console gates. The FlowCode PID 1 console remained interactive without
  launching a shell. Kernel/initramfs/rootfs artifacts:
  `d831070f...` (`bzImage`), `73171a2b...` (`initramfs.cpio.gz`), and
  `aaaf80cf...` (`rootfs.ext4`).

- [x] **Slint LinuxKMS input/QEMU gate (2026-12-27):**
  `./scripts/build-slint-prototype.sh` built the LinuxKMS prototype and
  `python3 ./scripts/test-slint-kms.py` verified 1024x768 rendering, USB
  keyboard Escape and USB tablet click with PS/2 disabled, missing-DRM
  recovery to the FlowCode console, live host output through inherited
  stdin/stdout/stderr, clean keyboard/tablet shutdown paths, and missing-
  keyboard recovery to the FlowCode console without a PID 1 kernel panic.
  Input setup failure does not mark Slint ready or launch the host. This remains a prototype
  host path and does not close FO-5 or the final FlowCode-controlled Slint
  boundary. Slint rootfs checksum:
  `7f442fd46fea2174a8bd665e67cf2a7c484af4ae42b9f4b9efa9cd841ad7643c`.

- [x] **FO-1.2 — WASM callback-map removal lifecycle slice:**
  `FlowCode/examples/wasm_selfhosted/closure_map_delete_lifecycle.flow` verifies
  closure-map registration, key presence, first removal, key absence, a
  second remove returning deletion status `0`, map length `0`, fallback
  invocation, and explicit-root collection/reclamation. `floworkos/scripts/test-wasm-callback-removal.py`
  executes the fixture through `bin/flow_wasm` and the Node WASM runner.
  Broader automatic rooting and the remaining `#025` ownership gates stay open.

- [x] **FO-1.1 — FlowCode callback registry lifecycle slice:**
  `examples/callback-registry.flow` registers a moved-capture closure in a
  FlowCode map, verifies dispatch, removes the callback, rejects repeated
  removal behavior through key-absence checks, and verifies missing-key
  behavior. `scripts/test-callback-registry.py` executes the fixture on native
  ELF64 and the FlowCode VM. This closes the bounded callback-registry sample
  only; it does not close first-class closure ownership, automatic rooting,
  WASM parity, or the remaining FO-1 gate.

- [x] **FO-0 — FloworkOS implementation contract:**
  `docs/ARCHITECT.md` locks Linux `x86_64`, DRM/KMS, evdev, Slint, and FlowCode
  as the implementation stack. It explicitly prohibits X11/X.Org, Wayland,
  external display servers/compositors, and project-owned C++/Rust/other-
  language hosts/adapters in the final path. It defines
  `ERR_UNSUPPORTED_CAP`, `ERR_DENIED`, `ERR_TIMEOUT`, and
  `ERR_RESOURCE_EXHAUSTED` plus bounded-handle and structured-error boundaries.
  `scripts/test-architecture-contract.py` verifies the contract tokens and
  negative-boundary statements.

## Verified GUI/Input Milestones

- [x] **FlowCode-managed USB keyboard and tablet input for Slint LinuxKMS:**
  `examples/slint-input-setup.flow` discovers Linux input event devices, writes
  the keyboard and tablet metadata consumed by Slint's libinput backend, and
  fails explicitly when input discovery or metadata creation fails. The Slint
  init path mounts `/run` as tmpfs, runs this FlowCode utility, and returns to
  the FlowCode console instead of starting Slint when no keyboard is found.
  `scripts/test-slint-kms.py` verifies clean boot/render and no-DRM recovery,
  mode `1024x768` at boot, USB keyboard Escape and USB tablet click reaching
  Slint with QEMU PS/2 disabled, clean app shutdown and return to the console,
  and the missing-keyboard failure path. Loopback-only VNC and QMP test
  injection exercise the emulated USB HID devices; the guest events pass
  through Linux evdev and libinput to Slint. Runtime display-mode changes and
  input hotplug remain open.

## Verified Userland Milestones

- [x] **FO-1 — Callback OS lifecycle slice:**
  `#025` closure support is complete and verified. `examples/callback-registry.flow`
  registers, retains, dispatches, removes, double-removes, and rejects missing
  callbacks under native ELF64 and FlowCode VM runners.
  `examples/wasm_selfhosted/closure_map_delete_lifecycle.flow` removes callback
  map entries, verifies first/second deletion status, fallback dispatch, and
  collection/reclamation lifecycle. The native/VM callback-registry runner and
  WASM callback-removal runner both pass. This closes bounded callback
  registration/removal; socket readiness callbacks and broader first-class
  ownership remain dependent on FO-2/FO-3.

- [x] **FO-2.1 — Explicit descriptor ownership policy:**
  Descriptor APIs require explicit `net.close(fd)` because source-level `Drop`
  is not implemented. TCP and UDP fixtures close listener, accepted, connected,
  and bound descriptors on positive exit paths and verify negative `close(-1)`
  and `recv(-1)` paths. `WAVE35_NET_OK` and `run_w35_checks` pass. This closes
  explicit cleanup policy only; Unix-domain sockets, nonblocking I/O, `poll`/
  `epoll`, partial-I/O, and bounded multi-client framing remain open.

- [x] **Stage 3 — FlowCode Slint init and BusyBox removal:**
  `examples/slint-init.flow` is compiled as the native FlowCode `/init-slint`
  entrypoint (`build/floworkos-slint-init`, 17,835 bytes). It mounts proc,
  sysfs, and `/run`, launches input setup, and only marks Slint ready when
  keyboard discovery succeeds. Setup failure is reported without terminating
  PID 1 and returns to the FlowCode console. Slint host launch uses
  `sys.run_inherit_timeout` to preserve live inherited stdio, bound execution,
  and reap the child before returning to the console. `build-rootfs.sh` and
  `build-slint-prototype.sh` remove `/bin/busybox` and shell/applet aliases
  before packaging. The Slint rootfs image
  `build/slint-rootfs.ext4` is 80 MiB and passed its absence checks. The
  complete QEMU suite passed default and 1024x768 rendering, missing-DRM
  fallback, USB keyboard Escape and USB tablet click with PS/2 disabled, and
  missing-keyboard recovery without a kernel panic.
  QEMU boot prints `FLOWORKOS_SLINT_INIT_FLOWCODE_PID1`,
  `FLOWORKOS_PSEUDOFS_MOUNTS_OK`, `FLOWORKOS_RUN_DIR_READY`,
  `FLOWORKOS_INPUT_SETUP_READY`, and `FLOWORKOS_SLINT_KMS_READY` on the
  successful path. The no-keyboard path reports
  `FLOWORKOS_INPUT_SETUP_EXIT_ERROR status=7` and does not start Slint.
  Final checksums: kernel `9e50bb07798632d0269b4b2d1064786748deda6ac16f4dc07dc881130ea760ac`,
  initramfs `bf54dfc30f22799b620d453610d7750f926843a159a8229b4a68a4fd6c2a8ad1`,
  rootfs `24a9ecdcac7ae8999d11b6cb64ba25fdc8a5573e7e93d2798a8b10ffe30c5ebb`,
  Slint rootfs `7f442fd46fea2174a8bd665e67cf2a7c484af4ae42b9f4b9efa9cd841ad7643c`,
  Slint init `0b6ec15155cca0462b9222957f10021e399d3702bc20ac529523fcfb064cce04`.

- [x] **Stage 3 — BusyBox inventory and initial FlowCode utility migrations:**
  source audit separated guest runtime calls from host build/test tools.
  `/init`, `init-rootfs`, and `init-slint` have `#!/bin/busybox sh` entrypoints
  and use shell builtins such as `set -eu`, `echo`, `printf`, conditionals, and
  `exec`. The initial inventory found BusyBox mount calls for `proc` and
  `sysfs` in all three scripts, a BusyBox `sync` pair in `init-rootfs`, and a
  `tmpfs` mount with `mode=0755,nosuid,nodev` at `/run` in the Slint path.
  These mount and sync operations have since been migrated to FlowCode below.
  Host scripts use the host shell and host build/test tools; their `mkdir`,
  `cp`, `timeout`, and similar calls are not guest BusyBox applet invocations.

  The boot-time mount arguments were fixed (proc, sysfs, and in the Slint
  path tmpfs); success establishes kernel pseudo-filesystem mount points, while
  failure stops the init path. Each `sync` had no arguments and requested a
  filesystem flush without changing the directory tree; failure stops the ext4
  init path.

  At this inventory baseline, the BusyBox shell was PID 1's script interpreter
  and supplied the interactive fallback. The standard initramfs/ext4 paths have
  since moved PID 1 to FlowCode; the separate Slint path still uses the shell.
  At this stage, `ls`, `cat`, `poweroff`, and `reboot` were still BusyBox
  symlink candidates; the aliases are removed from the ext4 image below.

  Replaced the Slint path's `BusyBox mkdir -p /run` with
  `examples/mkdir.flow`, built as `/bin/floworkos-mkdir`. It reuses
  `fs.create_dir_all`, accepts the exact `-p DIRECTORY` contract used by init,
  is silent on success, and returns a nonzero status with an error on invalid
  arguments or filesystem failure. Baseline BusyBox `mkdir -p` checks confirmed
  nested create/repeat both return `0` silently and a child beneath a regular
  file returns `1` with stderr; the FlowCode replacement preserves those
  success/failure status and output properties. `scripts/test-flowcode-mkdir.py`
  passed nested-create/idempotence checks (**2/2**) and invalid-argument/
  filesystem failure checks (**4/4**). The Slint QEMU suite verified runtime
  `/run` preparation, LinuxKMS rendering at default and 1024x768 modes, no-DRM
  recovery, USB keyboard/tablet input, clean shutdown, and missing-keyboard
  recovery. BusyBox has since been removed from both the regular and Slint
  ext4 images.

  Replaced boot-time `uname -r` in the initramfs/ext4 paths with
  `examples/kernel-release.flow`, packaged as `/bin/floworkos-kernel-release`
  and exposed as `/bin/uname` through a symlink. It reads
  `/proc/sys/kernel/osrelease` using FlowCode and emits only the release, while
  boot scripts preserve the `Running Linux <release>` log line. The host test
  `python3 scripts/test-flowcode-kernel-release.py` passed exact output
  (**1/1**) and invalid-argument/denied-read checks (**4/4**). Image-manifest
  checks confirmed both `/bin/uname` links target the FlowCode utility and
  neither uses BusyBox. QEMU `scripts/test-boot.sh` passed on initramfs; ext4
  boot passed both creation and retained-persistence runs, with the reported
  release matching the built kernel's `kernel.release`. The BusyBox `uname`
  applet has been removed from both images.

  Replaced both `init-rootfs` BusyBox `sync` calls with
  `examples/sync-filesystem.flow`, packaged as `/bin/floworkos-sync`. It calls
  `fs.sync_filesystem("/")`, syncing the filesystem containing the root
  directory; success is silent and failures return a nonzero status. The host
  test verifies success, rejected arguments, and confinement failure. Conformance
  additionally covers file/missing-path errors and bounded FIFO rejection.
  QEMU ext4 boots pass both first-write and retained-persistence runs. FlowCode
  PID 1 syncs before opening its console and on the `exit` command; the console
  test verifies PID 1 remains interactive rather than returning to a shell.

  Replaced the `proc`, `sysfs`, and Slint `/run` BusyBox mounts with
  `examples/mount.flow`, packaged as `/bin/floworkos-mount`. The utility accepts
  only `proc`, `sysfs`, and `run`, mapping them to fixed kernel mount arguments;
  `/run` receives `MS_NOSUID | MS_NODEV` with mode `0755`. Invalid selectors
  are rejected and failed syscalls return nonzero. The image no longer exposes
  `/bin/mount`, and neither the regular nor Slint image retains BusyBox.
  `scripts/test-flowcode-mount.py` passes **3/3** invalid-argument cases.
  `examples/phase2/fs-mount.flow` provides an unavailable-filesystem
  error probe. Initramfs and ext4 QEMU boots confirm proc/sysfs mounts and the
  expected syscall-error path; ext4 creation/retained-persistence, console,
  and Slint LinuxKMS `/run` tmpfs/input regressions pass. The general
  `fs.mount` primitive uses Linux `mount(2)`; the kernel's `CAP_SYS_ADMIN` is
  the privilege boundary, while the FloworkOS utility deliberately does not
  accept arbitrary mount parameters.

  Added `examples/floworkos-init.flow` as the direct `/init` executable for
  both regular boot images and extracted the interactive console loop into
  `examples/console_service.flow`. Startup uses bounded `sys.run_timeout`
  calls, checks process results and captured diagnostics, handles a deliberately
  invalid mount selector with the expected nonzero status, reads the kernel
  release, and runs the existing FlowCode filesystem probes. Ext4 mode adds
  persistence checks and filesystem sync; `exit` syncs and returns to the
  prompt so PID 1 never returns to a shell. The generated initramfs no longer
  includes BusyBox or `/bin/sh`; the ext4 image retains BusyBox only for the
  separately selected Slint init path. QEMU initramfs/ext4
  boots, persistence creation/retention, and interactive console checks passed.

  Removed the unused BusyBox `sh`, `ls`, `cat`, `poweroff`, and `reboot`
  symlinks from the ext4 image. The regular PID 1 FlowCode console does not
  depend on a shell or these applets. The Slint `/init-slint` path now uses a
  native FlowCode ELF. The ext4 boot tests reject BusyBox and these aliases.
  Guest shutdown remains open for a FlowCode
  implementation.

  The all-in-one `scripts/build-and-test.sh` could not rebuild the unchanged
  kernel because Flex is absent in the host environment. All userspace build,
  host utility, QEMU boot, persistence, console, DRM, and Slint tests were run
  against the existing verified kernel image.

## Verified Boot and Integration Foundations

- [x] **Stage 0 — Reproducible MVP specification:** locked QEMU `q35` + TCG,
  direct Linux boot, 1 GiB RAM, 2 CPUs, gzip initramfs, pinned kernel/config
  and build-tool versions (Linux 7.4.0, QEMU 10.2.1, BusyBox 1.37.0), minimum
  rootfs contents, and visible serial failure reporting. DRM/KMS is the
  temporary direct-display prototype path without
  X11/X.Org; it is not the final FloworkOS display architecture.
- [x] **Stage 1 — Minimal Linux boot:** built the pinned Linux x86-64 kernel
  and initramfs with `/init`, temporary BusyBox, serial console, and required
  virtual filesystem mounts. QEMU boots to serial, prints kernel/FlowCode
  markers, exposes failures, and accepts host-driven stop. Guest-initiated
  `poweroff` remains unverified.
- [x] **Stage 2 — Initial FlowCode execution:** compiled static FlowCode ELF
  programs into the guest image; verified serial output, exit status, fixture
  file read, and missing-file error behavior. Host syscall tracing confirmed
  the tested `openat2` (`RESOLVE_BENEATH`), read, close, and write paths.
  Reproduction steps and tests are in the image workflow.
- [x] **Stage 3 — Persistent ext4 baseline and FlowCode console:** established
  the v0 directory layout, initramfs/ext4 image workflow, virtio-blk/ext4 boot,
  persistent marker creation and validation across two boots, and clean ext4
  recovery with `e2fsck`. The serial FlowCode console accepts `help`,
  `version`, `kernel`, and `exit`; the build/test workflow reproduces the image
  and persistence checks. This closes only the baseline, not the remaining
  BusyBox migration in the open roadmap.
- [x] **Stage 4 — Slint LinuxKMS prototype evidence:** enabled QEMU Bochs DRM
  without X.Org, rendered the temporary fullscreen Slint C++ 1.19.1 prototype
  at 1280x800 and at 1024x768 selected at boot, and connected the UI to a
  FlowCode task-counter worker through the prototype host/NDJSON boundary.
  The transitional native adapter was kept to worker lifecycle, NDJSON,
  response validation, and callback/property binding; task state remained in
  the FlowCode worker. QEMU UI tests sent three pointer clicks and Escape,
  checked five worker responses (`total=2`, `done=1`), and verified clean
  application shutdown. With PS/2 disabled, USB keyboard and tablet events
  passed through evdev/libinput to Slint; missing DRM recovered to the FlowCode
  console, as did a missing-keyboard boot. This is prototype evidence only:
  runtime display-mode changes and the FlowCode-only Slint integration
  boundary remain open; the C++ host is not permitted in the final FloworkOS
  path.