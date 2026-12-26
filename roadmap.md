# Roadmap FloworkOS — Open Work Only

Dokumen ini hanya mencatat pekerjaan yang belum selesai. Milestone dan
acceptance evidence yang sudah lulus dipindahkan ke
[`floworkos/docs/done.md`](./floworkos/docs/done.md). Jangan mempertahankan
checkbox selesai, pekerjaan berulang, atau ringkasan milestone selesai di
roadmap.

## Prinsip dan batas proyek

- **FlowCode adalah prioritas utama.** Jika FloworkOS terhambat karena bahasa,
  compiler, runtime, atau standard library belum cukup, lengkapi FlowCode dan
  tesnya; jangan memindahkan logika ke bahasa lain.
- Kernel Linux upstream tetap menjadi basis sistem. Gunakan driver dan fasilitas
  kernel yang ada kecuali kebutuhan yang teruji membuktikan sebaliknya.
- Di luar kode FlowCode, hanya kernel Linux dan Slint yang diizinkan. Seluruh
  userland, layanan, utilitas, device integration, display/window system,
  compositor, dan logika FloworkOS harus FlowCode.
- Dilarang memakai atau mengimplementasikan X11/X.Org, Wayland server, maupun
  display server/compositor eksternal.
- Slint adalah pengecualian GUI. Integrasi OS harus dikendalikan FlowCode;
  project-authored C++/Rust/other-language host atau adapter tidak boleh menjadi
  bagian final FloworkOS.
- Kerjakan berdasarkan demo reproducible. Uji perubahan image di QEMU sebelum
  menambah lingkup; QEMU bukan bukti dukungan perangkat fisik.
- FloworkOS distro Linux dan eksperimen bare-metal FlowCode adalah target
  berbeda dengan boot, runtime, dan acceptance test masing-masing.

## Urutan dependensi wajib

1. Tutup `#025` FlowCode dengan compiler, VM, fixed-point, dan full regression.
2. Buktikan feasibility Slint yang dikendalikan FlowCode tanpa host/adapter OS
   buatan sendiri. Jika batas tersebut tidak dapat dipenuhi, dokumentasikan
   blocker dan jangan membuat adapter terlarang.
3. Kunci kontrak FloworkOS dan tambahkan FlowCode API hanya bila prototype
   membuktikan gap.
4. Buktikan satu client/window, device/input lifecycle, dan isolation sebelum
   multi-client atau workloads yang saling tidak dipercaya.
5. Tutup release gate hanya setelah guest shutdown, resize/display updates,
   input, failure paths, serta reproduksi QEMU lulus.

Tidak semua item bahasa, optimisasi, atau interop FlowCode adalah prasyarat
FloworkOS. Gunakan roadmap FlowCode untuk urutan lengkapnya; jangan mengambil
fitur spekulatif lebih awal.

## Baseline dan blocker aktif

Boot Linux/QEMU, initramfs/ext4, console FlowCode, helper `mkdir`/kernel release,
Slint LinuxKMS prototype, USB input, dan failure handling yang sudah diverifikasi
diarsipkan di [`floworkos/docs/done.md`](./floworkos/docs/done.md). Prototipe
Slint saat ini masih memakai host C++/NDJSON transisional dan tidak memenuhi
batas arsitektur final.

Blocker terbuka: penggantian BusyBox belum tuntas; guest `poweroff` belum
terverifikasi; runtime display-mode change belum tersedia pada jalur Slint yang
ada; FlowCode-only Slint boundary belum dibuktikan; display/window system
FloworkOS sendiri belum dikontrak atau diimplementasikan; isolation dan release
gate belum lulus.

Jalankan verifikasi dari root workspace:

```sh
./floworkos/scripts/build-and-test.sh
./floworkos/scripts/build-slint-prototype.sh
python3 ./floworkos/scripts/test-slint-kms.py
```

Prasyarat host: `make`, GCC, Flex, Bison, `bc`, Perl, `pkg-config`,
development libraries OpenSSL/libelf/zlib/zstd, `busybox-static`, `gzip`,
`e2fsprogs`, `truncate`, QEMU x86 dengan `bochs-display`, dan `vgabios`.
Prototype Slint juga memerlukan CMake 3.21+, compiler C++20, Slint C++ SDK
1.19.1, Fontconfig/DejaVu fonts, dan `xkb-data`. Simpan versi
kernel/config/tool, logs, dan checksums untuk setiap acceptance run.

## Stage 3 — Selesaikan migrasi BusyBox

BusyBox hanya boleh menjadi alat bootstrap sementara, bukan bagian image final.
Inventaris awal dan migrasi FlowCode `mkdir -p /run` serta `uname -r` tercatat
di `floworkos/docs/done.md`.

- [ ] Ganti shell BusyBox pada `/init`, `init-rootfs`, dan `init-slint` dengan
  entrypoint FlowCode; pertahankan error handling dan console tanpa shell
  interaktif BusyBox.
- [ ] Ganti mount `proc`, `sysfs`, dan tmpfs dengan jalur FlowCode yang teruji;
  kunci capability, validasi argumen, status error, dan efek mount.
- [ ] Ganti dua pemanggilan `sync` dengan mekanisme FlowCode yang dites pada
  kegagalan dan menjamin kontrak persistensi.
- [ ] Putuskan kebutuhan symlink diagnostik `uname`, `ls`, `cat`, `poweroff`,
  dan `reboot`; sediakan pengganti FlowCode atau hapus symlink/referensi yang
  tidak dibutuhkan.
- [ ] Setelah migrasi terkait selesai, uji image/QEMU, userland, persistensi,
  dan failure paths; jangan hapus applet sebelum penggantinya lulus.
- [ ] Pastikan image final tidak menyertakan BusyBox atau symlink applet setelah
  kebutuhan boot, operasi inti, dan diagnosis dipenuhi FlowCode.

**Gate:** reproducible image boot, filesystem yang dipilih berfungsi, aplikasi
FlowCode dapat diluncurkan, seluruh path error diuji, BusyBox tidak ada di
image final. Guest shutdown tetap harus diuji terpisah.

## Stage 4 — Selesaikan runtime display mode

- [ ] Verifikasi perubahan display mode saat aplikasi berjalan. Slint LinuxKMS
  1.19.1 memilih mode saat startup dan prototype fullscreen yang ada tidak
  menyediakan runtime KMS resize. Implementasikan hanya setelah jalur FlowCode
  display/window system dapat mengendalikan modeset dengan aman.

**Gate:** modeset/resize runtime dapat direproduksi di QEMU dengan bounds,
failure handling, dan output frame tervalidasi.

## FO-0 — Kunci kontrak FloworkOS

- [ ] Dokumentasikan Linux `x86_64`, DRM/KMS, evdev, Slint, dan FlowCode sebagai
  stack implementasi yang dikunci.
- [ ] Nyatakan X11/X.Org dan semua external display/window system terlarang.
- [ ] Nyatakan tidak boleh ada project-owned C++/Rust/other-language host atau
  adapter di FloworkOS final.
- [ ] Definisikan public status/error model untuk `ERR_UNSUPPORTED_CAP`,
  `ERR_DENIED`, `ERR_TIMEOUT`, dan resource exhaustion.

**Gate:** architecture, roadmap, threat model, dan sample layout konsisten.

## FO-1 — Tutup closure untuk callback OS

- [ ] Selesaikan FlowCode inventory `025` untuk first-class/escaping closure,
  callback storage, callable typing, ownership, dan semua backend yang
  didukung.
- [ ] Tambah contoh event dispatch, UI callbacks, socket readiness callbacks,
  serta callback removal yang bersih.
- [ ] Tambah positive, negative, lifecycle/integration tests dan fixed-point
  verification.

**Gate:** service dapat register, retain, invoke, dan remove callbacks tanpa
leak atau ownership duplication.

## FO-2 — Owned descriptors dan local IPC

- [ ] Tetapkan descriptor ownership dan deterministic cleanup. Jangan
  menjanjikan close-on-scope sebelum ownership/`Drop` tersedia; sementara itu
  gunakan close eksplisit dan tes setiap exit path.
- [ ] Tambahkan Unix-domain stream/datagram sockets, nonblocking accept/read/write,
  dan partial-I/O handling.
- [ ] Tambahkan `poll` atau `epoll` dengan `EINTR`, readiness snapshots,
  edge/error cases, dan timeout wajib.
- [ ] Buat FlowCode localhost-style socket demo.

**Gate:** satu proses melayani beberapa FlowCode client dengan bounded framing,
disconnect bersih, timeout, dan negative tests.

## FO-3 — Bounded binary data

- [ ] Buktikan apakah byte/file/network APIs saat ini menangani embedded NUL,
  non-UTF-8, partial frames, dan payload length arbitrer.
- [ ] Tambahkan byte slices/cursors, bounded reads, endian conversions hanya
  bila demo konkret membuktikan gap.
- [ ] Cegah overflow/underflow pada frame length dan offsets; laporkan
  structured errors.

**Gate:** malformed, truncated, oversized, endian-inconsistent, dan interrupted
frames ditolak deterministik.

## FO-4 — Capability-gated DRM/KMS dan evdev

- [ ] Tambahkan API FlowCode sempit untuk membuka/menginventarisasi hanya node
  yang diizinkan di `/dev/dri/*` dan `/dev/input/event*`.
- [ ] Tambahkan typed operations hanya untuk kebutuhan DRM/KMS dan evdev pada
  prototype QEMU.
- [ ] Ekspos buffer DRM hanya lewat bounded handles dengan dimensi/format
  eksplisit; jangan buka unrestricted `ioctl` atau raw pointer ke Safe Core.
- [ ] Tambahkan permitted/denied capability tests dan device-absent failures.

**Gate:** FlowCode mengenumerasi device QEMU dan menampilkan frame/membaca input
guest di bawah default-deny capability set.

## FO-5 — Buktikan batas Slint yang dikendalikan FlowCode

- [ ] Jalankan feasibility spike yang menemukan path API/ABI Slint tanpa
  project-authored non-FlowCode host/adapter; generic FFI tidak otomatis cukup.
- [ ] Tes UI creation, surface attachment, property updates, event dispatch,
  callback removal, worker lifecycle, dan clean shutdown.
- [ ] Jaga UI state dan OS behavior di FlowCode; Slint hanya rendering/widgets.
- [ ] Hapus host C++ dari final FloworkOS path setelah FlowCode-controlled
  alternative lulus end-to-end.

**Gate:** Slint mulai, menerima real input, memperbarui state, dan shutdown
tanpa project-authored C++/Rust/other-language OS logic. Bila mustahil, catat
blocker dan hentikan jalur ini.

## Stage 5 / FO-6 — Display/window system milik FloworkOS

- [ ] **5.1 Contract:** definisikan surface/window identity, ukuran, pixel
  format, stride, buffer ownership/lifetime, present/damage, allocation bounds;
  input seat/focus/z-order/resize/lifecycle; overflow/resource/error/timeout/
  backpressure; perilaku client mati/hang; contoh protokol valid dan invalid.
- [ ] **5.2 FlowCode-Slint boundary:** selesaikan FO-5 sebelum implementasi
  integrasi UI.
- [ ] **5.3 FlowCode API gaps:** tambahkan hanya DRM/KMS, evdev, buffers, events,
  synchronization yang diminta kontrak; capability checks, bounded handles,
  failure tests, QEMU integration. Jangan buka unrestricted ioctl/raw pointer.
- [ ] **5.4 Single-client server:** FlowCode display server/compositor membuat
  satu window/surface, memvalidasi buffer, present frame, lalu clean close.
- [ ] **5.5 Satu-window compositor:** damage/redraw, present/backpressure,
  input routing/focus, resize/runtime modeset, client crash/timeout.
- [ ] **5.6 Satu aplikasi Slint:** integrasikan sebagai satu client melalui
  FlowCode; real input mengubah FlowCode state, redraw berjalan, resize dan
  shutdown bersih.
- [ ] **5.7 Multi-client:** baru setelah satu client stabil, uji minimal dua
  window dengan resource limits, routing/focus, z-order, isolation, redraw,
  backpressure, independent close.
- [ ] **5.8 Hapus prototype host:** hapus C++/NDJSON host/adapter dari jalur
  final hanya setelah FlowCode-controlled Slint end-to-end lulus.
- [ ] **5.9 Acceptance:** normal/malformed protocol, bad buffer/dimensions,
  missing DRM/input, client crash/hang, timeout/backpressure, misrouted input,
  resize, guest shutdown; pastikan tidak memasang/menjalankan X11/X.Org,
  Wayland server, atau external display server.

**Gate bertahap:** satu client present/input/redraw/resize/close di QEMU,
kemudian dua atau lebih clients lulus isolation dan failure tests.

## FO-7 — Process/device isolation

- [ ] Definisikan per-service capability profiles untuk filesystem, process,
  network, UI, DRM, dan input.
- [ ] Implementasikan namespace, cgroup, dan/atau seccomp enforcement lewat
  FlowCode-controlled launch/configuration.
- [ ] Pisahkan privileged device setup dari untrusted app execution.
- [ ] Tambahkan allow/deny, crash, timeout, dan leaked-fd tests.

**Dependency:** minimum isolation dan privileged-device separation harus lulus
sebelum mutually isolated/untrusted multi-client workloads.

## FO-8 dan Stage 6 — Release, perangkat, recovery

- [ ] Boot kernel dan root image di QEMU; launch FlowCode init/service dan
  FlowCode-controlled Slint UI.
- [ ] Verifikasi input-driven UI redraw/present, runtime resize/display updates,
  serta guest-initiated clean shutdown.
- [ ] Tes missing DRM/input, corrupt frames, dan denied device access.
- [ ] Dokumentasikan exact kernel/config/tool versions, reproducible logs, dan
  checksums.
- [ ] Pilih target hardware dan driver Linux yang didukung.
- [ ] Bandingkan kernel mainline dengan rilis LTS yang masih didukung sebelum
  mengunci basis kernel jangka panjang; pin versi/config untuk tiap image.
- [ ] Definisikan privilege, update, configuration, dan image recovery.
- [ ] Setelah QEMU/userland stabil, tambahkan bootloader, installer, dan update
  mechanism.
- [ ] Jalankan regression pada tiap release image dan dokumentasikan batas
  perangkat keras yang diuji.

**Gate:** image dapat boot, launch aplikasi, present/update UI, route input, dan
shutdown tanpa X11/X.Org atau project-authored non-FlowCode OS logic; image
dapat direproduksi, diperbarui, dan dipulihkan.

## Aturan perubahan dan verifikasi

- Roadmap ini hanya memuat pekerjaan yang belum selesai. Setelah acceptance
  lulus, hapus item/checklist dari roadmap dan arsipkan di
  `floworkos/docs/done.md` dengan bukti tes. Jangan pertahankan checkbox
  selesai.
- Setiap perubahan FlowCode untuk FloworkOS disertai contoh FlowCode dan
  positive/negative/integration regression tests.
- Simpan exact commands, kernel/tool versions, config, logs, status, dan
  checksums. Jangan klaim perangkat fisik berdasarkan QEMU.
- Uji perubahan saling terkait dalam batch; full image/QEMU gate pada batas
  batch, bukan sesudah setiap fitur tunggal.
- Jangan menambah installer, multi-architecture, legacy-app support, atau
  desktop luas sebelum tahap aktif lulus.
