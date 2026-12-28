# FloworkOS Architecture Notes

## FO-0 — Locked implementation contract

The initial implementation stack is Linux `x86_64`, DRM/KMS, evdev, Slint
1.19.1, and FlowCode. The Linux kernel is the kernel and device/driver base.
FlowCode owns init, services, utilities, device integration, display/window
management, compositor behavior, and application state.

Slint is the only permitted GUI toolkit. FloworkOS does not use X11/X.Org,
Wayland, or another external display server/compositor. The current C++ Slint
host is transitional prototype code only; it is not an allowed final
FloworkOS component or OS boundary. Final Slint integration must be controlled
by FlowCode, and no project-owned C++/Rust/other-language host or adapter may
remain in the product path.

For FO-5, the selected implementation path is a pinned, project-maintained
Slint source fork with a generic callable C ABI implemented as part of the
Slint toolkit itself. This does not authorize a separate FloworkOS host,
adapter, or OS logic in another language. The ABI must expose only the
component/surface/property/event/lifecycle operations FlowCode needs; FlowCode
retains UI state, event policy, and operating-system behavior. The fork must
remain a Slint build, pass license/distribution review, and never rely on
private `cbindgen_private` symbols. FO-5 remains blocked until this ABI, the
typed FlowCode FFI caller, negative tests, and QEMU lifecycle acceptance pass.

Public status and error names are:

- `ERR_UNSUPPORTED_CAP`: the requested capability or platform operation is not
  available or is outside the compiled capability set.
- `ERR_DENIED`: an explicit capability, device, filesystem, process, network,
  UI, DRM, or input check rejected the operation.
- `ERR_TIMEOUT`: bounded waiting exceeded its deadline and the caller must
  handle partial/cleanup state explicitly.
- Resource exhaustion: allocation, descriptor, frame, queue, or other bounded
  resource limits are exhausted. FloworkOS APIs must report a structured
  `ERR_RESOURCE_EXHAUSTED` status rather than crossing a silent limit or
  returning a success-shaped fallback.

Negative operations must preserve the structured status and must not expose raw
ioctl values or unrestricted pointers as Safe Core APIs. Bounded handles and
explicit dimensions/formats are required for DRM buffers and device operations.

## FO-5 — Slint integration implementation blocker

The installed Slint C++ SDK 1.19.1 exposes a C++ public API. Its inline wrappers
call `extern "C"` declarations in internal `cbindgen_private` headers; these
do not constitute a supported public ABI for FloworkOS. Inspection of
`libslint_cpp.so` found no exported C++-mangled lifecycle functions for a
direct FlowCode call. The required path must cover component creation, surface
attachment, typed properties, input/event polling, and shutdown; no
FlowCode-controlled path through a supported callable API has been established.
This vanilla-SDK feasibility result is final unless new public API evidence
appears; do not repeat the same inspection.

FlowCode language-level FFI `#029` supports zero arguments or one integer
argument to imports from `libc.so.6`, with integer argument-type and exact
arity checks; its raw integer return word has no declared C return type. This
does not expose Slint's inline C++ API or provide
the strings, handles, and lifecycle operations needed by FO-5. The selected
path is to implement a generic public C ABI inside a pinned project-maintained
Slint fork, then add only the required typed FlowCode FFI operations. A
separate FloworkOS C/C++/Rust/other-language shim, calls to `cbindgen_private`,
or another GUI toolkit remain prohibited. The Slint ABI must own only toolkit
operations; FlowCode owns UI state and all OS behavior. Review
license/distribution terms before adopting the fork. FO-5 and the
Slint-dependent part of FO-6 remain blocked until the ABI, FlowCode caller,
negative tests, and QEMU lifecycle acceptance pass. Independent FlowCode work
such as FO-2/FO-3 can continue.

## Callback lifecycle slice

FloworkOS callback registration is represented by FlowCode collection entries
whose values are concrete closure environments. A registry removes a callback
by key and verifies removal through `collections.contains_key`; dispatch uses
the retained closure only after registration is confirmed. Callback removal
must be explicit, and stale or missing keys must not invoke a success-shaped
fallback. Native ELF64 and VM parity are accepted for the bounded registry
fixture; automatic WASM rooting and complete closure ownership remain outside
this slice.

## Descriptor ownership

Network descriptors use explicit ownership until FlowCode provides a compatible
`Drop` contract. `net.tcp_listen`, `net.tcp_accept`, `net.tcp_connect`, and
`net.udp_bind` return or create caller-owned descriptor integers. Callers must
invoke `net.close(fd)` on every positive exit path and must treat negative,
repeated, or already closed descriptors as structured failures. Scope exit
must not be inferred to close descriptors. The existing TCP/UDP fixture closes
listener, accepted, connected, and bound descriptors and rejects negative,
closed, and missing-descriptor operations. Native Linux x86-64 also provides
`net.poll_readable(fd, timeout_ms) -> Result<int,#IoError>` for one descriptor:
timeouts are bounded to `1..=60000` ms, `0` means timeout, `1` means input,
hangup, or error readiness, and invalid descriptors/syscall errors are `Err`
(including interrupted `poll(2)` calls; no implicit retry). Unix-domain
sockets, nonblocking accept/read/write, and partial-I/O remain open.
`net.poll_readable_many(fds: list<int>, timeout_ms: int) ->
Result<int,#IoError>` polls 1–63 descriptors with the same timeout bounds and
returns a readiness bitmask keyed by input index; readiness includes input,
error, and hangup, while timeout is `Ok(0)`. Invalid lists/descriptors and
syscall failures return `Err`; `EINTR` is not retried. This is a native-host
primitive and is not FloworkOS QEMU acceptance evidence.

## FlowCode PID 1

The regular initramfs and ext4 images execute the FlowCode-built
`examples/floworkos-init.flow` directly as `/init`. It performs fixed-argv
startup checks through `sys.run_timeout` with a 30-second bound, reports
captured output and nonzero statuses, checks an expected failing mount selector,
and then runs the FlowCode console in the PID 1 process. The ext4 image is
identified by its `/var/lib/floworkos` directory; only that mode creates or
checks persistent state and syncs the root filesystem before opening the
console. The initramfs contains neither BusyBox nor a shell alias.

The console implementation is shared by `examples/console.flow` and PID 1
through `examples/console_service.flow`. `exit` syncs ext4 state and returns to
the prompt; it does not terminate PID 1 or launch a shell. If console input
ends, the FlowCode loop sleeps before retrying rather than spinning. The
Slint prototype now uses the native FlowCode `examples/slint-init.flow`
entrypoint as `/init-slint`; no BusyBox shell or applet alias is packaged.
The init launches the Slint host with `sys.run_inherit_timeout`, inheriting
stdin/stdout/stderr so host output is live, while enforcing a five-minute
timeout and reaping the child. After host success or failure, PID 1 returns to
the FlowCode console. The prototype remains outside the final
FlowCode-controlled Slint boundary until direct FlowCode control replaces the
temporary C++ host.

## FlowCode boot utilities

The initramfs and ext4 images provide `/bin/uname` as a symlink to the
FlowCode-built `/bin/floworkos-kernel-release`. The utility accepts `-r` and
reads `/proc/sys/kernel/osrelease`; FlowCode PID 1 adds the `Running Linux`
context to its standard release-only output. BusyBox no longer provides the
`uname` applet.

`/bin/floworkos-sync` is built from `examples/sync-filesystem.flow` and replaces
both rootfs boot-time BusyBox `sync` calls. It invokes
`fs.sync_filesystem("/")`, which flushes the filesystem containing the root
directory; success is silent and errors stop the FlowCode init path. Host
error-path checks and QEMU ext4 creation/retained-persistence boots pass. The
interactive console verifies syncing on exit while PID 1 remains active.

`/bin/floworkos-mount` is built from `examples/mount.flow`. Its fixed selectors
mount `proc` at `/proc`, `sysfs` at `/sys`, or `tmpfs` at `/run`; the `/run`
mount uses `MS_NOSUID | MS_NODEV` and mode `0755`. Init scripts no longer call
the BusyBox `mount` applet, and the images do not expose a `/bin/mount` alias.
The utility accepts no arbitrary source, target, filesystem, flags, or data
from callers; invalid selectors and syscall failures return nonzero and stop
init. The underlying `fs.mount` primitive invokes Linux `mount(2)` and relies
on the kernel's `CAP_SYS_ADMIN` check; it does not provide path confinement or
validate caller-supplied NUL-free strings, flags, or data. A FlowCode fixture
checks an unavailable filesystem error, while QEMU boot and Slint tests verify
successful proc, sysfs, and `/run` mounts. BusyBox is absent from both the
initramfs and Slint ext4 image, and no BusyBox applet symlinks are packaged.

## GUI prototype and input path

The Phase 4 GUI prototype uses Slint 1.19.1 with the LinuxKMS backend and
software renderer. The host C++ executable remains a temporary Slint adapter;
FlowCode owns the task-counter state and the input-device bootstrap.

At startup, `rootfs/init-slint` uses `/bin/floworkos-mount` for `proc`,
`sysfs`, and a transient `tmpfs` at `/run`. It launches
`examples/slint-input-setup.flow` before the Slint host.
Before mounting the tmpfs, init runs `/bin/floworkos-mkdir -p /run`. This
FlowCode utility uses the existing `fs.create_dir_all` API and reports failures
with a nonzero status; it replaces the BusyBox `mkdir` invocation for this
mount point. Its host tests cover nested creation, idempotence, invalid
arguments, and filesystem errors, while the Slint QEMU regression verifies the
guest setup and tmpfs mount.

The separate `examples/slint-input-setup.flow` utility enumerates
`/sys/class/input`, identifies keyboard and tablet-named event devices from
their sysfs names, and writes the minimal per-device metadata that the
Slint-provided libinput backend reads from `/run/udev/data`. Tablet-named
devices receive libinput mouse metadata. No udev daemon or external display
server is used. Setup errors, including the absence of a keyboard, are reported
and return startup to the FlowCode console without marking Slint ready or
panicking PID 1. Input setup success is required before launching the Slint
host.

The standard initramfs and ext4 paths use FlowCode PID 1, and the Slint
prototype now uses a FlowCode `/init-slint` ELF instead of a BusyBox shell.
The QEMU acceptance suite verifies live LinuxKMS output at two boot modes,
USB keyboard Escape and tablet click with PS/2 disabled, nonzero Slint startup
recovery to the console, and missing-keyboard recovery without a kernel panic.
The regular ext4 console now syncs its filesystem and reaches the Linux guest
`Power down` path through FlowCode `sys.poweroff`; QEMU serial output and a
clean `e2fsck` verify that shutdown slice. This does not close the complete
release gate: input-driven UI redraw and runtime resizing remain unverified,
and the Slint host still violates the final FlowCode-only boundary described
in FO-5.

The QEMU regression disables the PS/2 controller. A loopback-only VNC client
sends Escape through the emulated USB HID keyboard; QMP sends absolute motion
and a separate button click through the active USB tablet. Separating motion
from the click lets the tablet's updated coordinates reach Linux evdev before
the button event. The tests verify both events reach Slint and that the app
closes cleanly. USB keyboard and tablet input present at boot are verified;
hotplug remains open.

## Display mode limitation

Slint LinuxKMS 1.19.1 selects a DRM mode while constructing its `DrmOutput`.
Its fullscreen window adapter reports the renderer's current size and does not
implement runtime `set_size`; changing the Slint window size therefore cannot
be treated as a KMS modeset. The current prototype verifies alternate modes
only at boot. Runtime mode changes remain open and must be provided by a
FlowCode-controlled FloworkOS display path rather than claimed from a UI resize.

The eventual display/window system and compositor remain FlowCode components;
Slint is only the permitted GUI toolkit.
