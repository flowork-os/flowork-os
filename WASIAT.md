# WASIAT — Handoff untuk Agent Penerus

Tanggal: 2026-12-29

## Status

- FO-2 multi-descriptor polling selesai: `net.poll_readable_many`, native
  Linux x86-64, 1–63 descriptor, timeout 1–60.000 ms, bitmask per indeks.
- Lulus fixed-point, `verify.sh` 12/12, conformance 139/139 contoh dan
  197/197 probe, fuzz 220/220 tanpa crash, serta fixture integrasi.
- Catatan dan evidence ada di `FlowCode/doc/DONE.md`,
  `FlowCode/doc/TEST_RESULTS.md`, dan `floworkos/docs/done.md`.
- Belum ada acceptance QEMU untuk primitive ini. FO-2 tetap terbuka.

## Tugas berikutnya

Kerjakan **FO-2: Unix-domain stream sockets** sebagai slice terkecil berikutnya.

1. Baca `/home/mrflow/Projects/roadmap.md`,
   `floworkos/docs/ARCHITECT.md`, `floworkos/docs/done.md`, serta
   `FlowCode/doc/ROADMAP.md`, `DONE.md`, `FEATURE_MATRIX.md`,
   `TEST_RESULTS.md`, `REQUIREMENT.md`, dan `FlowCode/skill`.
2. Tentukan kontrak API lokal yang bounded dengan pola `net` yang sudah ada:
   path validation, capability, descriptor ownership/cleanup, timeout, dan
   structured errors. Jangan menambah API spekulatif.
3. Implementasikan stream listen/connect/accept di FlowCode native runtime
   saja. Tambahkan contoh dan tes positif, negatif, serta integrasi untuk
   exchange data, path/error cases, timeout, dan cleanup.
4. Jalankan `env -i PATH=/usr/bin:/bin sh scripts/verify.sh`,
   `python3 scripts/conformance.py`, `python3 scripts/fuzz_smoke.py`, serta
   fixture fokus. Catat hasil aktual.
5. Setelah lulus, arsipkan hanya slice yang selesai ke DONE, hapus slice itu
   dari roadmap, dan sinkronkan Feature Matrix serta ARCHITECT/README bila
   terkait. Jangan tandai FO-2 selesai.

Scope ini **tidak** menutup Unix datagram, nonblocking accept/read/write,
partial-I/O, bounded framing, atau QEMU acceptance.

## Batas wajib

- OS logic, userland, device integration, dan display/window system FloworkOS
  harus FlowCode. Pengecualian: kernel Linux dan Slint.
- Jangan gunakan X11/X.Org, Wayland server, compositor eksternal, atau
  adapter/host project-authored C++, Rust, maupun bahasa lain.
- Jangan klaim dukungan hardware dari QEMU. Jangan tutup FO-5/FO-8 tanpa
  acceptance end-to-end yang compliant.
- Jangan tampilkan credential, jangan mencantumkan Copilot sebagai author/
  contributor, dan jangan commit `update.env`.
- Push hanya jika diminta eksplisit, melalui `python3
  /home/mrflow/Projects/FlowCode/update.py` untuk FlowCode atau `python3
  /home/mrflow/Projects/update.py` untuk workspace/FloworkOS. Jangan push
  manual atau lewat host/tool GitHub lain.
- Credential updater pernah tampil di output sesi; owner perlu merotasinya.
