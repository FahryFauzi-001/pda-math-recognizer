# PDA Math Recognizer (Infix & Postfix)

Implementasi **Lexer manual** (tanpa `regex` maupun `eval`) dan **Pushdown Automaton (PDA)** untuk mengenali validitas sintaksis ekspresi matematika dalam notasi **Infix** dan **Postfix (RPN)**, lengkap dengan trace eksekusi step-by-step.

> **Status Proyek:** Tahap inisialisasi kerangka repositori (pengerjaan bertahap per prompt).

## Struktur Repositori

```text
pda-math-recognizer/
├── automata.py              # Lexer manual (tanpa regex/eval) + Engine PDA Infix & Postfix
├── test_automata.py         # Unit test kasus valid, invalid, edge cases, & lintas notasi
├── demo_automata.ipynb      # Notebook demo interaktif (widget input + tabel trace)
├── diagrams/                # Diagram PDA (Mermaid + PNG/SVG)
├── screenshots/             # Folder penyimpanan screenshot prompt & hasil (untuk PDF)
├── README.md                # Dokumentasi lengkap repo (selaras dengan isi laporan)
└── laporan_pda_automata.pdf # Laporan akhir (dibuat di Prompt 5 / tahap akhir)
```

## Spesifikasi Grammar & Token (Rencana)

- **Operand:**
  - Bilangan integer (contoh: `0`, `42`) dan desimal (contoh: `3.14`, `0.5`)
  - Variabel / identifier opsional (contoh: `x`, `y1`)
- **Operator:** `+`, `-`, `*`, `/`, `^`
- **Delimiters (Infix):** tanda kurung `(` dan `)`
- **Notasi yang Didukung:**
  - **Infix** — validasi urutan operand/operator dan keseimbangan tanda kurung via stack PDA
  - **Postfix (RPN)** — validasi struktur operand/operator via stack PDA
- **Trace Eksekusi:** pencatatan step-by-step untuk setiap transisi PDA

## Tahapan Pengerjaan

- [x] Inisialisasi struktur folder & file placeholder
- [ ] Implementasi Lexer manual & Engine PDA Infix/Postfix (`automata.py`)
- [ ] Pembuatan Unit Test lengkap (`test_automata.py`)
- [ ] Pembuatan Diagram PDA (`diagrams/`)
- [ ] Pembuatan Notebook Demo Interaktif (`demo_automata.ipynb`)
- [ ] Penyusunan dokumentasi akhir (`README.md`) & laporan (`laporan_pda_automata.pdf`)
