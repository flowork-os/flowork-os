#!/bin/sh
set -eu

ROOT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
BUILD_DIR="$ROOT_DIR/build"
ROOTFS_DIR="$BUILD_DIR/rootfs"
ROOTFS_IMAGE="$BUILD_DIR/rootfs.ext4"
FLOW_MKDIR="$BUILD_DIR/floworkos-mkdir"
FLOW_KERNEL_RELEASE="$BUILD_DIR/floworkos-kernel-release"
FLOW_SYNC="$BUILD_DIR/floworkos-sync"
FLOW_MOUNT="$BUILD_DIR/floworkos-mount"
FLOW_INIT="$BUILD_DIR/floworkos-init"

for tool in mkfs.ext4 truncate; do
	if ! command -v "$tool" >/dev/null 2>&1; then
		printf 'Missing required rootfs image tool: %s\n' "$tool" >&2
		exit 1
	fi
done
"$ROOT_DIR/scripts/build-initramfs.sh"
"$BUILD_DIR/flowcode-bin/flowc" build "$ROOT_DIR/examples/mkdir.flow" \
	-o "$FLOW_MKDIR" --native
"$BUILD_DIR/flowcode-bin/flowc" build "$ROOT_DIR/examples/sync-filesystem.flow" \
	-o "$FLOW_SYNC" --native
"$BUILD_DIR/flowcode-bin/flowc" build "$ROOT_DIR/examples/mount.flow" \
	-o "$FLOW_MOUNT" --native

mkdir -p "$ROOTFS_DIR/bin" "$ROOTFS_DIR/dev" "$ROOTFS_DIR/etc" \
	"$ROOTFS_DIR/proc" "$ROOTFS_DIR/root" "$ROOTFS_DIR/sys" "$ROOTFS_DIR/tmp" \
	"$ROOTFS_DIR/usr/bin" "$ROOTFS_DIR/var/lib/floworkos"
cp "$BUILD_DIR/flowcode-hello" "$ROOTFS_DIR/bin/flowcode-hello"
cp "$BUILD_DIR/flowcode-fs-read" "$ROOTFS_DIR/bin/flowcode-fs-read"
cp "$BUILD_DIR/flowcode-fs-error" "$ROOTFS_DIR/bin/flowcode-fs-error"
cp "$BUILD_DIR/flowcode-persist" "$ROOTFS_DIR/bin/flowcode-persist"
cp "$BUILD_DIR/floworkos-console" "$ROOTFS_DIR/bin/floworkos-console"
cp "$FLOW_MKDIR" "$ROOTFS_DIR/bin/floworkos-mkdir"
cp "$FLOW_KERNEL_RELEASE" "$ROOTFS_DIR/bin/floworkos-kernel-release"
cp "$FLOW_SYNC" "$ROOTFS_DIR/bin/floworkos-sync"
cp "$FLOW_MOUNT" "$ROOTFS_DIR/bin/floworkos-mount"
cp "$BUILD_DIR/flowcode-fs-mount-error" "$ROOTFS_DIR/bin/flowcode-fs-mount-error"
cp "$FLOW_INIT" "$ROOTFS_DIR/bin/floworkos-init"
cp "$ROOT_DIR/examples/fs-fixture.txt" "$ROOTFS_DIR/floworkos-fs-fixture.txt"
cp "$FLOW_INIT" "$ROOTFS_DIR/init"
chmod 0755 "$ROOTFS_DIR/bin/flowcode-hello" \
	"$ROOTFS_DIR/bin/flowcode-fs-read" "$ROOTFS_DIR/bin/flowcode-fs-error" \
	"$ROOTFS_DIR/bin/flowcode-persist" "$ROOTFS_DIR/bin/floworkos-console" \
	"$ROOTFS_DIR/bin/floworkos-mkdir" "$ROOTFS_DIR/bin/floworkos-kernel-release" \
	"$ROOTFS_DIR/bin/floworkos-sync" \
	"$ROOTFS_DIR/bin/floworkos-mount" \
	"$ROOTFS_DIR/bin/flowcode-fs-mount-error" \
	"$ROOTFS_DIR/bin/floworkos-init" \
	"$ROOTFS_DIR/init"

rm -f "$ROOTFS_DIR/bin/busybox"
for applet in sh ls cat poweroff reboot mount; do
	rm -f "$ROOTFS_DIR/bin/$applet"
done
ln -sfn floworkos-kernel-release "$ROOTFS_DIR/bin/uname"

truncate -s "${ROOTFS_SIZE:-256M}" "$ROOTFS_IMAGE"
mkfs.ext4 -F -q -d "$ROOTFS_DIR" "$ROOTFS_IMAGE"
printf 'Ext4 root filesystem: %s\n' "$ROOTFS_IMAGE"
