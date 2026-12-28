# WASIAT UNTUK AI PENERUS — Fokus Membuka Blocker

Tanggal: 2026-12-28

## Misi

Jangan mengulang pekerjaan yang sudah lulus. Cari blocker aktif, buktikan
penyebabnya, lalu buka blocker dengan perubahan sekecil mungkin dan tes
end-to-end. Jika blocker tidak dapat dibuka tanpa melanggar batas arsitektur,
laporkan NO-GO dengan bukti dan lanjutkan hanya ke blocker independen.

## Batas Mutlak FloworkOS

- Di luar FlowCode, hanya kernel Linux dan Slint yang boleh menjadi komponen
  FloworkOS.
- Userland, layanan, utilitas, device integration, display/window system,
  compositor, dan logika integrasi Slint milik proyek harus FlowCode.
- Jangan gunakan atau implementasikan X11/X.Org, Wayland server, display server
  eksternal, compositor eksternal, ataupun host/adapter buatan proyek dalam
  C++, Rust, atau bahasa lain.
- FloworkOS harus membuat display/window system sendiri dalam FlowCode.
- Slint adalah pengecualian GUI, bukan izin untuk menambah shim bahasa lain.

## Keadaan Terverifikasi

- FlowCode `#029` **PARTIAL**: native Linux x86-64 menerima
  `#[extern("C")]` tanpa argumen dengan hasil `int`, dari `libc.so.6`.
- ELF dengan impor memakai loader, hash/symbol table SysV, `DT_RELAENT`, PLT/GOT,
  dan `R_X86_64_JUMP_SLOT`; program tanpa impor tetap static. Simbol hilang
  ditolak loader dengan pesan eksplisit. VM dan debugger menolak impor tersebut.
- Fixed-point `bin/flowc`: `1,545,837` byte,
  SHA-256 `eed7ac2dc4bac1d630a24ea0d5adbda28d3932491178b869e38b33846a207d1e`.
  `scripts/rebuild_flowc.sh` lulus: verification `12/12`, Phase 1 `11/11`,
  Phase 2 `124/124`, conformance `136/136` contoh dan `196/196` supported
  probes, `60` WASM closure negatives, checksum/W^X `9/9`.
- Feature matrix FlowCode: `196 SUPPORTED`, `1 PARTIAL`, `26 DEFERRED`.
  Pekerjaan awal `#029` sudah diarsipkan di `FlowCode/doc/DONE.md`; jangan
  menghapus seluruh `#029` dari roadmap karena typed ABI/capability work masih
  terbuka.
- Slint SDK 1.19.1 belum menunjukkan public supported C ABI untuk pembuatan UI,
  surface, property/callback lifecycle, event loop, dan shutdown. Simbol
  `cbindgen_private` bersifat internal dan **bukan** jalan yang diizinkan.
- FloworkOS FO-5/FO-6 tetap NO-GO sampai tersedia jalur Slint yang didukung dan
  sesuai batas FlowCode-only. Host C++/NDJSON yang ada hanya prototype evidence,
  bukan arsitektur final. Guest shutdown, runtime display mode change, display
  system sendiri, isolation, dan release gate juga masih terbuka.

## Urutan Kerja Penerus

1. **Mulai dari blocker Slint FO-5.** Periksa hanya dokumentasi/API publik yang
   didukung. Buka kembali keputusan NO-GO hanya jika ditemukan API resmi yang
   dapat dikendalikan FlowCode tanpa project-authored host/adapter. Jika tidak
   ada, jangan panggil ABI privat dan jangan membuat shim; catat blocker beserta
   bukti lalu hentikan jalur integrasi tersebut.
2. **Jangan perluas FFI secara spekulatif.** `#029` umum belum menyediakan typed
   args/returns, capability-scoped library selection, pointer/ownership,
   callbacks, structured loader errors, atau backend parity. Tambahkan hanya
   bagian yang diminta consumer konkret dan tetap patuh batas FloworkOS.
3. **Kerjakan blocker independen berdasarkan demo dan roadmap workspace:**
   FO-2 owned descriptors/local IPC (Unix sockets, nonblocking I/O, poll/epoll,
   timeout), FO-3 bounded binary data, FO-4 capability-gated DRM/KMS dan evdev.
   Hindari unrestricted `ioctl` dan raw pointers di Safe Core.
4. **Sebelum multi-client:** kontrakkan lalu buktikan satu client/window, buffer
   lifecycle, input/focus, redraw/resize, failure handling, dan isolation.
5. **Jangan tutup release gate** sebelum QEMU membuktikan input nyata, update
   display, guest shutdown, recovery path, dan output yang dapat direproduksi.

Roadmap FloworkOS yang aktif adalah
[`roadmap.md`](./roadmap.md); ringkasan blocker Slint ada di
[`floworkos/docs/ARCHITECT.md`](./floworkos/docs/ARCHITECT.md) dan
[`floworkos/docs/done.md`](./floworkos/docs/done.md). Roadmap FlowCode ada di
[`FlowCode/doc/ROADMAP.md`](./FlowCode/doc/ROADMAP.md). Baca juga
[`FlowCode/doc/DONE.md`](./FlowCode/doc/DONE.md),
[`FlowCode/doc/FEATURE_MATRIX.md`](./FlowCode/doc/FEATURE_MATRIX.md),
[`FlowCode/doc/TEST_RESULTS.md`](./FlowCode/doc/TEST_RESULTS.md), serta skill
dan dokumen ABI yang relevan sebelum mengubah kode.

## Aturan Eksekusi dan Pencatatan

- Jangan menandai fitur selesai sebelum implementasi, contoh positif/negatif,
  tes integrasi, fixed-point, dan gate terkait lulus.
- Pindahkan hanya pekerjaan yang benar-benar selesai dari roadmap ke `DONE.md`;
  pertahankan residual scope sebagai open item yang jelas.
- Jika README berubah, perbarui `GITHUB_COMMIT_MESSAGE` dengan edit terarah;
  jangan pernah menampilkan isi konfigurasi updater atau credential.
- Push hanya jika diminta eksplisit: FlowCode melalui
  `python3 /home/mrflow/Projects/FlowCode/update.py`, workspace/FloworkOS melalui
  `python3 /home/mrflow/Projects/update.py`. Jangan push manual dan jangan
  menambahkan Copilot sebagai author/contributor.
- Credential updater pernah terekspos dalam output percakapan sebelumnya.
  Jangan gunakan atau cetak ulang; pemilik harus merotasinya sebelum publikasi.

**Fokus utama: buka blocker nyata, jangan menambah pekerjaan dekoratif atau
mengklaim FloworkOS siap sebelum jalur Slint yang compliant benar-benar
terbukti.**
