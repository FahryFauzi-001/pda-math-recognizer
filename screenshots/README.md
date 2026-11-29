# Checklist Screenshot untuk Lampiran Laporan PDF

Simpan seluruh screenshot bukti pengerjaan, pengujian, dan penggunaan AI di folder `screenshots/` ini sebelum menyusun `laporan_pda_automata.pdf`. Gunakan penamaan file berikut agar cocok langsung dengan tabel di `README.md` dan mudah direferensikan ke PDF:

## Daftar Screenshot Wajib

- [ ] `01_desain_formal.png` — Bukti prompt & hasil penyusunan desain formal 7-tuple serta tabel transisi PDA (`DESIGN.md`).
- [ ] `02_core_dan_unittest.png` — Bukti prompt implementasi `automata.py` & `test_automata.py` beserta hasil terminal `py -m unittest -v test_automata.py` (semua test **OK**).
- [ ] `03_demo_notebook.png` — Tangkapan layar `demo_automata.ipynb` yang menampilkan tabel perbandingan otomatis, contoh step-by-step trace, dan widget interaktif.
- [ ] `04_diagram_dan_readme.png` — Bukti prompt & hasil pembuatan diagram (`diagrams/pda_infix.png`, `diagrams/pda_postfix.png`) serta tampilan repositori GitHub / `README.md`.
- [ ] `05_laporan_pdf.png` — *(Opsional / tahap akhir)* Bukti prompt penyusunan `laporan_pda_automata.pdf`.

## Tips Screenshot agar Rapi di PDF

1. Gunakan resolusi layar yang tajam (zoom browser/VS Code 100%–110%) supaya teks tabel trace dan hasil `unittest` terbaca jelas tanpa pecah.
2. Crop bagian yang tidak relevan (taskbar, tab lain yang tidak berhubungan) agar fokus ke prompt/hasil.
3. Simpan dalam format `.png` (hindari `.jpg` terkompresi agar teks tidak buram).
