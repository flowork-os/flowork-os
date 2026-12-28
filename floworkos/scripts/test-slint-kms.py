#!/usr/bin/env python3
import json
import os
import signal
import socket
import struct
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path

root = Path(__file__).resolve().parent.parent
build = root / "build"
kernel = build / "kernel/arch/x86/boot/bzImage"
rootfs = build / "slint-rootfs.ext4"
qemu = os.environ.get("QEMU", "qemu-system-x86_64")
qemu_data_dir = os.environ.get("QEMU_DATA_DIR")
qemu_bios = os.environ.get("QEMU_BIOS")
qemu_vga_rom = os.environ.get("QEMU_VGA_ROM")
library_path = os.environ.get("LD_LIBRARY_PATH")

if not kernel.is_file() or not rootfs.is_file():
    raise SystemExit("Run scripts/build-slint-prototype.sh before testing Slint KMS.")

env = os.environ.copy()
if library_path:
    env["LD_LIBRARY_PATH"] = library_path


def run_guest(name: str, with_drm: bool, mode: tuple[int, int] | None = None) -> None:
    guest_log = build / f"qemu-slint-{name}.log"
    args = [
        qemu,
        "-machine", "q35,accel=tcg",
    ]
    if with_drm:
        args.append("-nodefaults")
    args += [
        "-m", "1024",
        "-smp", "2",
        "-kernel", str(kernel),
        "-drive", f"file={rootfs},format=raw,if=virtio",
        "-append", "console=ttyS0,115200 root=/dev/vda rootfstype=ext4 rw rootwait init=/init-slint loglevel=7",
    ]
    if with_drm:
        display = "bochs-display"
        if mode:
            display += f",xres={mode[0]},yres={mode[1]}"
        if qemu_vga_rom:
            display += f",romfile={qemu_vga_rom}"
        args += ["-device", display]
        vga = "VGA"
        if mode:
            vga += f",xres={mode[0]},yres={mode[1]}"
        args += ["-device", vga]
    else:
        args += ["-vga", "none"]
    args += [
        "-device", "qemu-xhci,id=xhci",
        "-device", "usb-kbd,id=keyboard,bus=xhci.0",
        "-device", "usb-tablet,id=tablet,bus=xhci.0",
        "-display", "none",
        "-serial", f"file:{guest_log}",
        "-monitor", "none",
        "-no-reboot",
        "-no-shutdown",
    ]
    if qemu_data_dir:
        args[1:1] = ["-L", qemu_data_dir]
    if qemu_bios:
        args[1:1] = ["-bios", qemu_bios]

    guest_log.write_text("")
    proc = subprocess.Popen(args, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    def read_log() -> str:
        return guest_log.read_text(errors="replace")

    def wait_for_output(needles: tuple[str, ...], timeout: float) -> str:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            output = read_log()
            if any(needle in output for needle in needles):
                return output
            if proc.poll() is not None:
                stderr = proc.stderr.read().decode(errors="replace")
                raise RuntimeError(f"QEMU exited early: {stderr}\n{output}")
            time.sleep(0.1)
        raise TimeoutError(f"Guest did not produce {needles!r}:\n{read_log()[-4000:]}")

    try:
        output = wait_for_output(("FLOWORKOS_SLINT_KMS_READY",), 30)
        output = wait_for_output(("FLOWORKOS_PSEUDOFS_MOUNTS_OK",), 15)
        output = wait_for_output(
            ("FLOWORKOS_RUN_DIR_READY", "FLOWORKOS_RUN_DIR_SETUP_ERROR"),
            15,
        )
        if "FLOWORKOS_RUN_DIR_SETUP_ERROR" in output:
            raise RuntimeError(f"FlowCode could not prepare /run:\n{output[-4000:]}")
        if with_drm:
            output = wait_for_output(("FLOWORKOS_INPUT_SETUP_READY",), 15)
            if "Initialized bochs-drm" not in output:
                output = wait_for_output(("Initialized bochs-drm",), 5)
            output = wait_for_output(("Software renderer",), 30)
            render_marker = f"Rendering at {mode[0]}x{mode[1]}" if mode else "Rendering at "
            output = wait_for_output(
                (render_marker, "FLOWORKOS_SLINT_KMS_EXIT_ERROR"),
                15,
            )
            if "FLOWORKOS_SLINT_KMS_EXIT_ERROR" in output:
                raise RuntimeError(f"Slint KMS app exited with an error:\n{output[-4000:]}")
            for marker in ("input: QEMU QEMU USB Keyboard", "input: QEMU QEMU USB Tablet"):
                if marker not in output:
                    raise RuntimeError(f"QEMU guest did not enumerate input device {marker!r}.")
            if mode:
                print(f"Slint LinuxKMS rendered at {mode[0]}x{mode[1]}.")
            else:
                print("Slint LinuxKMS rendered with the FlowCode worker and QEMU input devices.")
        else:
            output = wait_for_output(("FLOWORKOS_INPUT_SETUP_READY",), 15)
            output = wait_for_output(("FLOWORKOS_SLINT_KMS_EXIT_ERROR",), 30)
            output = wait_for_output(("FLOWORKOS_CONSOLE_READY",), 10)
            if "FLOWORKOS_SLINT_KMS_EXIT_OK" in output:
                raise RuntimeError("Slint unexpectedly started without a DRM device.")
            print("Slint DRM failure reported and guest returned to the FlowCode console.")
    finally:
        if proc.poll() is None:
            os.kill(proc.pid, signal.SIGTERM)
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                os.kill(proc.pid, signal.SIGKILL)
                proc.wait()

        fsck = subprocess.run(["e2fsck", "-p", str(rootfs)], capture_output=True, text=True)
        if fsck.returncode > 1:
            raise SystemExit(fsck.stdout + fsck.stderr)


def recv_exact(connection: socket.socket, length: int) -> bytes:
    data = bytearray()
    while len(data) < length:
        chunk = connection.recv(length - len(data))
        if not chunk:
            raise RuntimeError("QEMU VNC connection closed during handshake.")
        data.extend(chunk)
    return bytes(data)


@contextmanager
def vnc_connection(display: int):
    port = 5900 + display
    connection = socket.create_connection(("127.0.0.1", port), timeout=5)
    try:
        connection.settimeout(5)
        version = recv_exact(connection, 12)
        if not version.startswith(b"RFB "):
            raise RuntimeError(f"Unexpected QEMU VNC greeting: {version!r}")
        connection.sendall(b"RFB 003.008\n")
        security_types = recv_exact(connection, 1)[0]
        offered = recv_exact(connection, security_types)
        if 1 not in offered:
            raise RuntimeError(f"QEMU VNC does not offer unauthenticated access: {offered!r}")
        connection.sendall(b"\x01")
        if struct.unpack(">I", recv_exact(connection, 4))[0] != 0:
            raise RuntimeError("QEMU VNC security handshake failed.")
        connection.sendall(b"\x01")
        width, height = struct.unpack(">HH", recv_exact(connection, 4))
        recv_exact(connection, 16)
        name_length = struct.unpack(">I", recv_exact(connection, 4))[0]
        recv_exact(connection, name_length)
        yield connection, width, height
    finally:
        connection.close()


def send_vnc_escape(display: int) -> None:
    with vnc_connection(display) as (connection, width, height):
        connection.sendall(struct.pack(">BBHHHH", 3, 0, 0, 0, width, height))
        time.sleep(0.25)
        for down in (1, 0):
            connection.sendall(struct.pack(">BBHI", 4, down, 0, 0xFF1B))
            time.sleep(0.1)


def qmp_command(stream, name: str, arguments: dict | None = None):
    request = {"execute": name}
    if arguments is not None:
        request["arguments"] = arguments
    stream.write((json.dumps(request) + "\r\n").encode())
    while True:
        line = stream.readline()
        if not line:
            raise RuntimeError(f"QEMU QMP closed while waiting for {name}.")
        response = json.loads(line)
        if "error" in response:
            raise RuntimeError(f"QEMU QMP {name} failed: {response['error']}")
        if "return" in response:
            return response["return"]


def send_qmp_usb_tablet_click(qmp_path: Path) -> None:
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
        connection.settimeout(5)
        connection.connect(str(qmp_path))
        with connection.makefile("rwb", buffering=0) as stream:
            greeting_line = stream.readline()
            if not greeting_line:
                raise RuntimeError("QEMU QMP closed before sending its greeting.")
            greeting = json.loads(greeting_line)
            if "QMP" not in greeting:
                raise RuntimeError(f"Unexpected QEMU QMP greeting: {greeting!r}")
            qmp_command(stream, "qmp_capabilities")
            mice = qmp_command(stream, "query-mice")
            if not any(
                mouse.get("current") and mouse.get("absolute")
                and "Tablet" in mouse.get("name", "")
                for mouse in mice
            ):
                raise RuntimeError(f"QEMU has no active absolute USB tablet: {mice!r}")

            qmp_command(stream, "input-send-event", {
                "events": [
                    {"type": "abs", "data": {"axis": "x", "value": 16384}},
                    {"type": "abs", "data": {"axis": "y", "value": 16384}},
                ],
            })
            time.sleep(0.2)
            qmp_command(stream, "input-send-event", {
                "events": [{"type": "btn", "data": {"button": "left", "down": True}}],
            })
            time.sleep(0.1)
            qmp_command(stream, "input-send-event", {
                "events": [{"type": "btn", "data": {"button": "left", "down": False}}],
            })


def run_usb_input_guest(
    include_usb_keyboard: bool = True,
    close_with_pointer: bool = False,
) -> None:
    if close_with_pointer and not include_usb_keyboard:
        raise ValueError("The pointer test needs the keyboard present for the current startup check.")
    suffix = (
        "usb-pointer"
        if close_with_pointer
        else "usb-input" if include_usb_keyboard
        else "usb-input-missing"
    )
    guest_log = build / f"qemu-slint-{suffix}.log"
    qmp_path = (
        build / f"qemu-slint-usb-pointer-{os.getpid()}.sock"
        if close_with_pointer
        else None
    )
    display = None
    if include_usb_keyboard and not close_with_pointer:
        for candidate in range(90, 100):
            probe = socket.socket()
            try:
                probe.bind(("127.0.0.1", 5900 + candidate))
                display = candidate
                break
            except OSError:
                continue
            finally:
                probe.close()
        if display is None:
            raise RuntimeError("No free loopback QEMU VNC port is available.")
    if qmp_path is not None and qmp_path.exists():
        raise RuntimeError(f"Refusing to replace existing QEMU QMP socket: {qmp_path}")

    args = [
        qemu,
        "-machine", "q35,accel=tcg,i8042=off",
        "-nodefaults",
        "-m", "1024",
        "-smp", "2",
        "-kernel", str(kernel),
        "-drive", f"file={rootfs},format=raw,if=virtio",
        "-append", "console=ttyS0,115200 root=/dev/vda rootfstype=ext4 rw rootwait init=/init-slint loglevel=7",
        "-device", f"bochs-display,xres=1280,yres=800,romfile={qemu_vga_rom}" if qemu_vga_rom else "bochs-display,xres=1280,yres=800",
        "-device", "VGA",
        "-device", "qemu-xhci,id=xhci",
    ]
    if include_usb_keyboard:
        args += ["-device", "usb-tablet,id=tablet,bus=xhci.0"]
        args += ["-device", "usb-kbd,id=keyboard,bus=xhci.0"]
    else:
        args += ["-device", "usb-tablet,id=tablet,bus=xhci.0"]
    args += [
        "-display", f"vnc=127.0.0.1:{display}" if display is not None else "none",
        "-serial", f"file:{guest_log}",
        "-monitor", "none",
        "-snapshot",
        "-no-reboot",
        "-no-shutdown",
    ]
    if qemu_data_dir:
        args[1:1] = ["-L", qemu_data_dir]
    if qemu_bios:
        args[1:1] = ["-bios", qemu_bios]
    if qmp_path is not None:
        args += ["-qmp", f"unix:{qmp_path},server=on,wait=off"]

    guest_log.write_text("")
    proc = subprocess.Popen(args, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    def read_log() -> str:
        return guest_log.read_text(errors="replace")

    def wait_for_output(needles: tuple[str, ...], timeout: float) -> str:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            output = read_log()
            if all(needle in output for needle in needles):
                return output
            if proc.poll() is not None:
                stderr = proc.stderr.read().decode(errors="replace")
                raise RuntimeError(f"QEMU exited early: {stderr}\n{output[-4000:]}")
            time.sleep(0.1)
        raise TimeoutError(f"Guest did not produce {needles!r}:\n{read_log()[-4000:]}")

    try:
        if include_usb_keyboard:
            ready_marker = (
                "FLOWORKOS_INPUT_SETUP_READY keyboards=1 pointers=1"
                if close_with_pointer
                else "FLOWORKOS_INPUT_SETUP_READY keyboards=1"
            )
            output = wait_for_output((ready_marker,), 30)
            output = wait_for_output(("Rendering at 1280x800",), 30)
            if "AT Translated Set 2 keyboard" in output:
                raise RuntimeError("PS/2 keyboard was present in the USB-only input test.")
            if "input: QEMU QEMU USB Keyboard" not in output:
                output = wait_for_output(("input: QEMU QEMU USB Keyboard",), 5)
            if close_with_pointer:
                if "input: QEMU QEMU USB Tablet" not in output:
                    output = wait_for_output(("input: QEMU QEMU USB Tablet",), 5)
                if qmp_path is None:
                    raise RuntimeError("USB pointer test has no QEMU QMP socket.")
                send_qmp_usb_tablet_click(qmp_path)
            else:
                send_vnc_escape(display)
            output = wait_for_output(
                ("FLOWORKOS_CONSOLE_READY",),
                20,
            )
            if "FLOWORKOS_SLINT_KMS_EXIT_ERROR" in output:
                raise RuntimeError(f"Slint failed after USB input:\n{output[-4000:]}")
            if close_with_pointer:
                print("Slint received a USB tablet click with PS/2 disabled and returned cleanly to FlowCode.")
            else:
                print("Slint received USB keyboard Escape with PS/2 disabled and returned cleanly to FlowCode.")
        else:
            output = wait_for_output(
                ("FLOWORKOS_INPUT_SETUP_FAILED: no Linux keyboard input devices found",
                 "FLOWORKOS_INPUT_SETUP_EXIT_ERROR status=7",
                 "FLOWORKOS_CONSOLE_READY"),
                30,
            )
            if "Rendering at " in output or "FLOWORKOS_SLINT_KMS_EXIT_OK" in output:
                raise RuntimeError("Slint started despite the missing USB keyboard.")
            if "FLOWORKOS_SLINT_KMS_READY" in output:
                raise RuntimeError("Slint was marked ready despite the missing USB keyboard.")
            if "Kernel panic" in output:
                raise RuntimeError("PID 1 panicked after input setup failed.")
            print("Missing USB keyboard is reported and startup safely returns to FlowCode.")
    finally:
        if proc.poll() is None:
            os.kill(proc.pid, signal.SIGTERM)
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                os.kill(proc.pid, signal.SIGKILL)
                proc.wait()

        fsck = subprocess.run(["e2fsck", "-p", str(rootfs)], capture_output=True, text=True)
        if fsck.returncode > 1:
            raise SystemExit(fsck.stdout + fsck.stderr)
        if qmp_path is not None:
            qmp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    test_case = os.environ.get("FLOWORKOS_TEST_CASE")
    if test_case == "usb-pointer":
        run_usb_input_guest(close_with_pointer=True)
    elif test_case:
        raise SystemExit(f"Unknown FloworkOS test case: {test_case}")
    else:
        run_guest("kms", with_drm=True)
        run_guest("alternate-mode", with_drm=True, mode=(1024, 768))
        run_guest("no-drm", with_drm=False)
        run_usb_input_guest()
        run_usb_input_guest(close_with_pointer=True)
        run_usb_input_guest(include_usb_keyboard=False)
