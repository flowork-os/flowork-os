# WASIAT UNTUK AGENT PENERUS — FLOWCODE #025

## Status terakhir

Wave 109 selesai dan seluruh gate verifikasi lulus. Perubahan FlowCode sudah
dipublikasikan melalui updater resmi ke branch `main`: 15 file berhasil
diunggah, lalu `python3 /home/mrflow/Projects/FlowCode/update.py --dry-run`
melaporkan `changed: 0`. Tidak ada push yang tertunda. `#025` tetap
**PARTIAL**; jangan menyatakan fase closure selesai.

## Wave 109 — stale closure setelah block reuse

`FlowCode/compiler_fc/flow_wasm.flow` memberi setiap environment closure
generation monotonik dan mengembalikan handle
`(generation << 32) | pointer`. Generation disimpan di header GC selama blok
aktif. Invocation trap saat generation handle berbeda dari generation block;
root marking eksplisit hanya menandai block dengan generation yang cocok.
Generation melewati `uint32` ditolak dengan trap. Pointer GC biasa
menggunakan generation nol.

Regression
`FlowCode/examples/wasm_selfhosted/closure_gc_stale_reuse.flow` melepas root,
mengoleksi closure, mengalokasikan closure baru pada block yang dipakai ulang,
lalu memastikan pemanggilan alias lama trap, bukan menjalankan closure baru.
Conformance membangun dan menjalankannya sebagai negative Node/WASM.

Wave 108 juga tetap teruji: churn 10.000 closure menjaga heap bounded,
explicit root mempertahankan callback melintasi collection, dan closure
terkoleksi trap baik sebelum maupun sesudah block dipakai ulang.

## Bukti verifikasi

- `sh scripts/verify.sh`: **12/12**, Phase 1 **11/11**, Phase 2 **119/119**;
  fixed-point `flowc` identik, checksum dan static W^X **9/9**.
- `python3 scripts/conformance.py`: **131/131** examples, **193/193** probes,
  **51** WASM closure negatives; `FLOWCODE_CONFORMANCE=PASS`.
- `python3 scripts/fuzz_smoke.py`: **220/220**, nol crash.
- Formatter lulus untuk source compiler dan fixture regression.
- `bin/flow_wasm`: **134,686 B**, SHA-256
  `75159bb97f5883a5e43446380d0d61e286689dc53b9e1983dee38646d8c70fc5`.
- Total sembilan binary: **2,219,863 B**.

Catatan teknis ada di `FlowCode/doc/DONE.md`, `ROADMAP.md`,
`TEST_RESULTS.md`, `RELEASE_MANIFEST.md`, `WAVE52_025_CLOSURES.md`, dan
`ARCHITECT.md`. README ikut terunggah bersama perubahan yang tertunda; pesan
commit lokal `GITHUB_COMMIT_MESSAGE` telah diperbarui. `update.py` tidak
mengunggah `update.env`.

## Pekerjaan berikutnya

1. Lanjutkan dari gate terbuka `#025` di `FlowCode/doc/ROADMAP.md`. Root WASM
   masih eksplisit: locals, call frames, dan isi list/map tidak dipindai
   otomatis. Jangan mengklaim auto-rooting.
2. Perluas parity/lifecycle closure native, VM, dan WASM untuk bentuk capture,
   return, storage, alias, dan jalur error yang belum tercakup; pertahankan tes
   positif, negatif, dan integrasi.
3. Jalankan fixed-point, `sh scripts/verify.sh`, conformance, fuzz, formatter,
   checksum, serta W^X setelah perubahan selanjutnya. Catat hanya hasil
   terverifikasi di `DONE.md`; pertahankan roadmap hanya untuk pekerjaan yang
   masih terbuka.
4. Jangan push manual. Jika publikasi diminta, gunakan hanya
   `python3 /home/mrflow/Projects/FlowCode/update.py` untuk perubahan FlowCode.

## Batas FloworkOS

Selain kernel Linux dan Slint, seluruh userland, layanan, utilitas, integrasi
perangkat, display/window system, compositor, dan logika FloworkOS harus
FlowCode. Jangan gunakan atau implementasikan X11/X.Org, display server atau
compositor eksternal, maupun host/adapter proyek dalam bahasa lain. Jangan
mencantumkan Copilot sebagai author/contributor.
