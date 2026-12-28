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

1. Selesaikan blocker feasibility Slint tanpa host/adapter OS buatan sendiri.
   Jika tidak ada jalur resmi yang sesuai, hentikan integrasi Slint dan jangan
   membuat adapter terlarang.
2. Setelah batas FO-5 dapat dipenuhi, gunakan kontrak FO-0 di dokumen arsitektur;
   tambahkan FlowCode API hanya bila prototype membuktikan gap.
3. Buktikan satu client/window, device/input lifecycle, dan isolation sebelum
   multi-client atau workloads yang saling tidak dipercaya.
4. Tutup release gate hanya setelah guest shutdown, resize/display updates,
   input, failure paths, serta reproduksi QEMU lulus.

Tidak semua item bahasa, optimisasi, atau interop FlowCode adalah prasyarat
FloworkOS. Gunakan roadmap FlowCode untuk urutan lengkapnya; jangan mengambil
fitur spekulatif lebih awal.

## Blocker aktif

**Status FO-5: blocker implementasi, jalur sudah dipilih.** Pemeriksaan SDK
Slint C++ 1.19.1 tetap berlaku: header publik memakai inline wrappers ke
`cbindgen_private`, dan tidak ada supported callable lifecycle ABI untuk
FlowCode. Jangan ulangi feasibility spike atau panggil simbol privat. Jalur
pengganti yang dipilih adalah memelihara fork Slint yang dipin, menambahkan
ABI C generik di dalam toolkit Slint, lalu memperluas FlowCode `#029` sebagai
caller bertipe. ABI tersebut tidak boleh menjadi host/adapter FloworkOS dan
tidak boleh memindahkan OS behavior atau UI state keluar dari FlowCode.
Tinjauan lisensi, API lifecycle minimal, implementasi ABI, FFI, tes negatif,
dan acceptance QEMU masih terbuka; FO-5 serta FO-6 yang bergantung UI belum
lulus. Ini tidak menghalangi pekerjaan FlowCode independen seperti FO-2/FO-3.
Detail kontrak dan keputusan ada di
[`floworkos/docs/ARCHITECT.md`](./floworkos/docs/ARCHITECT.md) dan keputusan
feasibility yang diarsipkan di [`floworkos/docs/done.md`](./floworkos/docs/done.md).

Blocker release yang tersisa: guest shutdown dari jalur Slint/release yang
compliant, runtime display-mode change, kontrak dan implementasi display/window
system FloworkOS, isolation, serta acceptance/recovery release gate penuh.

Jalankan verifikasi dari root workspace:

```sh
./floworkos/scripts/build-and-test.sh
./floworkos/scripts/build-slint-prototype.sh
python3 ./floworkos/scripts/test-slint-kms.py
```

Prasyarat host: `make`, GCC, Flex, Bison, `bc`, Perl, `pkg-config`,
development libraries OpenSSL/libelf/zlib/zstd, `busybox-static`, `gzip`,
`e2fsprogs`, `truncate`, QEMU x86 dengan `bochs-display`, dan `vgabios`.
Prototype Slint saat ini memerlukan CMake 3.21+, compiler C++20, Slint C++ SDK
1.19.1, Fontconfig/DejaVu fonts, dan `xkb-data`. Jalur FO-5 juga memerlukan
source fork Slint yang dipin beserta build dependencies yang cocok. Simpan versi
kernel/config/tool, logs, dan checksums untuk setiap acceptance run.

## Stage 4 — Selesaikan runtime display mode

- [ ] Verifikasi perubahan display mode saat aplikasi berjalan. Slint LinuxKMS
  1.19.1 memilih mode saat startup dan prototype fullscreen yang ada tidak
  menyediakan runtime KMS resize. Implementasikan hanya setelah jalur FlowCode
  display/window system dapat mengendalikan modeset dengan aman.

**Gate:** modeset/resize runtime dapat direproduksi di QEMU dengan bounds,
failure handling, dan output frame tervalidasi.

## FO-2 — Owned descriptors dan local IPC

- [ ] Tambahkan Unix-domain stream/datagram sockets, nonblocking accept/read/write,
  dan partial-I/O handling.

**Gate:** satu proses melayani beberapa FlowCode client dengan bounded framing,
disconnect bersih, timeout, dan negative tests.

## FO-3 — Bounded binary data

- [ ] Buktikan partial frames dan payload length arbitrer dengan framing
  bounded.
- [ ] Tambahkan byte slices/cursors dan endian conversions hanya bila demo
  konkret membuktikan gap.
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

- [ ] Pin fork Slint yang dipelihara proyek dan tinjau lisensi/distribusinya.
  Implementasikan C ABI generik di dalam toolkit Slint, bukan sebagai host atau
  adapter FloworkOS terpisah.
- [ ] Tetapkan API minimum Slint untuk lifecycle komponen, surface, akses
  property bertipe, polling input/event, error, dan shutdown. Hindari simbol
  privat dan pointer tak terbatas.
- [ ] Perluas FlowCode `#029` hanya untuk pemanggilan bertipe yang dibutuhkan,
  dengan opaque handle terbatas, aturan ownership/lifecycle, dan error eksplisit.
- [ ] Tambahkan tes positif, negatif, dan integrasi; buktikan FlowCode mengatur
  start, input, update state, dan shutdown melalui QEMU.
- [ ] Jaga UI state dan OS behavior di FlowCode; Slint hanya rendering/widgets.
- [ ] Hapus host C++ dari final FloworkOS path setelah FlowCode-controlled
  alternative lulus end-to-end.

**Gate:** Slint mulai, menerima real input, memperbarui state, dan shutdown
melalui FlowCode di QEMU. C ABI menjadi bagian dari library Slint yang dipin;
tidak boleh ada host/adapter FloworkOS terpisah dalam C++/Rust/bahasa lain.
FO-5 tetap terbuka sampai ABI, caller FlowCode, tes negatif, dan acceptance
lifecycle lulus.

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
  resize, dan guest shutdown dari jalur final yang compliant; pastikan tidak
  memasang/menjalankan X11/X.Org, Wayland server, atau external display server.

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
- [ ] Verifikasi input-driven UI redraw/present dan runtime resize/display
  updates pada UI FloworkOS.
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

## FO-9 — CVE/advisory scanning untuk FloworkOS

Fitur ini hanya boleh dilaksanakan setelah `#025`, FO-1, dan dependency OS aktif
yang membuktikan gap scanner. Seluruh scanner, SBOM, cache, update, dan
reporting harus ditulis dalam FlowCode; audit database/advisory external tetap
adalah data, bukan logic OS.

- [ ] 9.1 Definisikan schema SBOM dan hasil CVE terstruktur.
- [ ] 9.2 Tambahkan local advisory index/checksum/signature verification.
- [ ] 9.3 Tambahkan version-range matcher dan negative/malformed cases.
- [ ] 9.4 Tambahkan signed network sync dengan timeout, size limits, and cache rollback.
- [ ] 9.5 Integrasikan package/update policy dan default-deny capability.
- [ ] 9.6 Tambahkan QEMU acceptance untuk stale/corrupt/advisory-missing,
  report, deny, and fail-closed update paths.

**Gate:** FloworkOS dapat menghasilkan SBOM dan memindai package/update secara
reproducible dari pinned/adversarial advisory snapshot tanpa memindahkan
scanner logic ke bahasa lain dan tanpa mengklaim zero-CVE atau zero-risk.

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
