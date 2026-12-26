# FloworkOS — Completed Milestones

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

- [x] **Stage 3 — BusyBox inventory and initial FlowCode utility migrations:**
  source audit separated guest runtime calls from host build/test tools.
  `/init`, `init-rootfs`, and `init-slint` have `#!/bin/busybox sh` entrypoints
  and use shell builtins such as `set -eu`, `echo`, `printf`, conditionals, and
  `exec`; all three call `mount -t proc proc /proc` and
  `mount -t sysfs sysfs /sys`. `init-rootfs` calls `/bin/busybox sync` twice
  around its persistence/console path; the Slint path mounts `tmpfs` with
  `mode=0755,nosuid,nodev` at `/run`. Unhandled mount and sync failures abort
  their init path under `set -e`. Host scripts use the host shell and host
  build/test tools; their `mkdir`, `cp`, `timeout`, and similar calls are not
  guest BusyBox applet invocations.

  The boot-time `mount` arguments are fixed (proc, sysfs, and in the Slint
  path tmpfs); success establishes kernel pseudo-filesystem mount points, while
  failure stops the init path. Each `sync` has no arguments and requests a
  filesystem flush without changing the directory tree; failure stops the ext4
  init path. The BusyBox shell is PID 1's script interpreter and later supplies
  the interactive fallback; a missing interpreter prevents init from starting.
  `ls` and `cat` are read-only interactive diagnostics whose status returns to
  the shell; `poweroff` and `reboot` are interactive system-state actions, not
  automated boot dependencies.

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
  recovery. BusyBox remains in the image for the other runtime dependencies.

  Replaced boot-time `uname -r` in the initramfs/ext4 paths with
  `examples/kernel-release.flow`, packaged as `/bin/floworkos-kernel-release`.
  It reads `/proc/sys/kernel/osrelease` using FlowCode, requires the exact `-r`
  argument, and prints the existing `Running Linux <release>` line. The host
  test passed the output check (**1/1**) and invalid-argument plus denied-read
  checks (**4/4**); QEMU boot tests compare the reported release with the
  built kernel's `kernel.release`. The BusyBox `uname` symlink remains only for
  interactive diagnostics. `sync`, init shells, `mount`, and the other
  diagnostic applets are still open.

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