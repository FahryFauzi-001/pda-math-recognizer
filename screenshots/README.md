# Checklist Screenshot Lampiran Penggunaan AI

Simpan screenshot bukti prompting & hasil verifikasi ke folder `screenshots/` ini sebelum menyusun `laporan_pda_automata.pdf`. Dokumentasi prompting dibagi menjadi **3 tahap utama** (sementara `README.md` dan `laporan_pda_automata.pdf` disusun mandiri oleh kelompok):

## Daftar Screenshot (3 Tahap)

- [ ] `01_ide_dan_desain.png` — Bukti prompt penyampaian ide & keputusan desain kelompok (PDA Infix/Postfix, operator biner, $\Sigma$, peran stack, tanpa regex/eval) beserta output definisi formal 7-tuple & tabel transisi $\delta$ (`DESIGN.md`).
- [ ] `02_struktur_proyek.png` — Bukti prompt struktur direktori `pda-math-recognizer/` sesuai keinginan kelompok beserta hasil kerangka folder & file yang terbentuk.
- [ ] `03_generasi_kode_dan_demo.png` — Bukti prompt generasi kode (`automata.py`, `test_automata.py`, `demo_automata.ipynb`) beserta hasil verifikasi unit test (`py -m unittest -v test_automata.py` — 18/18 **OK**) dan cuplikan output trace/demo.
  - *(Opsional jika ingin dipisah agar lebih jelas di PDF: `03a_kode_dan_unittest.png` dan `03b_demo_notebook.png`.)*

## Tips Screenshot agar Rapi di PDF

1. Gunakan zoom layar 100%–110% agar teks prompt, tabel transisi, dan hasil terminal `unittest` terbaca tajam.
2. Crop bagian yang tidak relevan (taskbar/sidebar) supaya fokus ke isi prompt dan hasil.
3. Simpan dalam format `.png` agar teks tidak buram saat dimasukkan ke PDF.
