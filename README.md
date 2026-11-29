# PDA Math Recognizer (Infix & Postfix)

Implementasi **Lexer manual** (tanpa `regex` maupun `eval`) dan **Pushdown Automaton (PDA)** untuk mengenali validitas sintaksis ekspresi matematika dalam notasi **Infix** dan **Postfix (RPN)**, lengkap dengan trace eksekusi step-by-step.

## Struktur Repositori

```text
pda-math-recognizer/
├── DESIGN.md                # Definisi formal 7-tuple, tabel transisi δ, & diagram Mermaid PDA
├── automata.py              # Lexer manual (tanpa regex/eval) + Engine PDA Infix & Postfix
├── test_automata.py         # Unit test kasus valid, invalid, edge cases, & lintas notasi
├── demo_automata.ipynb      # Notebook demo interaktif (widget input + tabel trace)
├── diagrams/                # Diagram PDA (Mermaid + PNG/SVG)
├── screenshots/             # Folder penyimpanan screenshot demo & hasil pengujian
├── README.md                # Dokumentasi repositori
└── laporan_pda_automata.pdf # Laporan akhir tugas Teori Bahasa dan Automata
```

## Spesifikasi Grammar & Token

- **Alfabet Terminal:** $\Sigma = \{\text{id}, +, -, *, /, \hat{}, (, )\}$
- **Operand (`id`):**
  - Bilangan integer (contoh: `0`, `42`) dan desimal (contoh: `3.14`, `0.5`)
  - Variabel / identifier (contoh: `a`, `x1`, `var_2`)
- **Operator Biner:** `+`, `-`, `*`, `/`, `^` (tanpa operator unary)
- **Delimiter (khusus Infix):** tanda kurung `(` dan `)` — ditolak pada notasi Postfix
- **Notasi yang Didukung:**
  - **Infix** — validasi urutan operand/operator dan keseimbangan tanda kurung melalui stack PDA
  - **Postfix (RPN)** — validasi ketersediaan operand untuk operator biner dan sisa tepat 1 operand di akhir input melalui stack PDA
- **Trace Eksekusi:** pencatatan step-by-step untuk setiap transisi PDA

## Progres Pengembangan

- [x] Desain formal 7-tuple, tabel transisi $\delta$, dan diagram PDA (`DESIGN.md`, `diagrams/`)
- [x] Implementasi Lexer manual & Engine PDA Infix/Postfix (`automata.py`)
- [x] Unit test lengkap valid, invalid, edge cases, & lintas notasi (`test_automata.py`)
- [ ] Notebook demo interaktif (`demo_automata.ipynb`)
- [ ] Dokumentasi akhir & laporan (`laporan_pda_automata.pdf`)
