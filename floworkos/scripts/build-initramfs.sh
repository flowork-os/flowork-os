#!/bin/sh
set -eu

ROOT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
FLOWCODE_DIR=${FLOWCODE_DIR:-"$(dirname -- "$ROOT_DIR")/FlowCode"}
KERNEL_BUILD=${KERNEL_BUILD:-"$ROOT_DIR/build/kernel"}
BUILD_DIR="$ROOT_DIR/build"
FLOW_TOOL_DIR="$BUILD_DIR/flowcode-bin"
FLOW_APP="$BUILD_DIR/flowcode-hello"
FLOW_FS_READ="$BUILD_DIR/flowcode-fs-read"
FLOW_FS_ERROR="$BUILD_DIR/flowcode-fs-error"
FLOW_FS_PERSIST="$BUILD_DIR/flowcode-persist"
FLOW_CONSOLE="$BUILD_DIR/floworkos-console"
FLOW_KERNEL_RELEASE="$BUILD_DIR/floworkos-kernel-release"
FLOW_MOUNT="$BUILD_DIR/floworkos-mount"
FLOW_MOUNT_ERROR="$BUILD_DIR/flowcode-fs-mount-error"
FLOW_INIT="$BUILD_DIR/floworkos-init"
CPIO_LIST="$BUILD_DIR/initramfs.list"
INITRAMFS="$BUILD_DIR/initramfs.cpio"

if [ ! -f "$FLOWCODE_DIR/bin/flow" ]; then
	printf 'FlowCode CLI not found: %s/bin/flow\n' "$FLOWCODE_DIR" >&2
	exit 1
fi
if [ ! -x "$KERNEL_BUILD/scripts/gen_init_cpio" ]; then
	printf 'Kernel initramfs generator not found. Build the kernel first.\n' >&2
	exit 1
fi
mkdir -p "$BUILD_DIR"
mkdir -p "$FLOW_TOOL_DIR"
cp -R "$FLOWCODE_DIR/bin/." "$FLOW_TOOL_DIR/"
find "$FLOW_TOOL_DIR" -maxdepth 1 -type f -exec chmod u+x {} +
"$FLOW_TOOL_DIR/flowc" build "$ROOT_DIR/examples/hello.flow" \
	-o "$FLOW_APP" --native
"$FLOW_TOOL_DIR/flowc" build "$ROOT_DIR/examples/fs-read.flow" \
	-o "$FLOW_FS_READ" --native
"$FLOW_TOOL_DIR/flowc" build "$ROOT_DIR/examples/fs-error.flow" \
	-o "$FLOW_FS_ERROR" --native
"$FLOW_TOOL_DIR/flowc" build "$ROOT_DIR/examples/fs-persist.flow" \
	-o "$FLOW_FS_PERSIST" --native
"$FLOW_TOOL_DIR/flowc" build "$ROOT_DIR/examples/console.flow" \
	-o "$FLOW_CONSOLE" --native
"$FLOW_TOOL_DIR/flowc" build "$ROOT_DIR/examples/floworkos-init.flow" \
	-o "$FLOW_INIT" --native
"$FLOW_TOOL_DIR/flowc" build "$ROOT_DIR/examples/kernel-release.flow" \
	-o "$FLOW_KERNEL_RELEASE" --native
"$FLOW_TOOL_DIR/flowc" build "$ROOT_DIR/examples/mount.flow" \
	-o "$FLOW_MOUNT" --native
"$FLOW_TOOL_DIR/flowc" build "$FLOWCODE_DIR/examples/phase2/fs-mount.flow" \
	-o "$FLOW_MOUNT_ERROR" --native

cat > "$CPIO_LIST" <<EOF
dir /bin 0755 0 0
dir /dev 0755 0 0
nod /dev/console 0600 0 0 c 5 1
dir /proc 0555 0 0
dir /sys 0555 0 0
file /bin/flowcode-hello $FLOW_APP 0755 0 0
file /bin/flowcode-fs-read $FLOW_FS_READ 0755 0 0
file /bin/flowcode-fs-error $FLOW_FS_ERROR 0755 0 0
file /bin/flowcode-persist $FLOW_FS_PERSIST 0755 0 0
file /bin/floworkos-console $FLOW_CONSOLE 0755 0 0
file /bin/floworkos-kernel-release $FLOW_KERNEL_RELEASE 0755 0 0
file /bin/floworkos-mount $FLOW_MOUNT 0755 0 0
file /bin/flowcode-fs-mount-error $FLOW_MOUNT_ERROR 0755 0 0
file /bin/floworkos-init $FLOW_INIT 0755 0 0
file /init $FLOW_INIT 0755 0 0
file /floworkos-fs-fixture.txt $ROOT_DIR/examples/fs-fixture.txt 0644 0 0
EOF

"$KERNEL_BUILD/scripts/gen_init_cpio" -t 0 -o "$INITRAMFS" "$CPIO_LIST"
gzip -n -c "$INITRAMFS" > "$INITRAMFS.gz"
printf 'Initramfs: %s.gz\n' "$INITRAMFS"
