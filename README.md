# PDA Math Recognizer (Infix & Postfix)

Implementasi **Pushdown Automaton (PDA)** sebagai **automata recognizer (validator sintaksis)** — bukan kalkulator — untuk mengenali validitas ekspresi matematika dalam notasi **Infix** dan **Postfix (Reverse Polish Notation / RPN)**.

Seluruh pipeline dibangun secara bersih dari nol (**tanpa regex/`re` dan tanpa `eval()`**):
`Input String → Lexer Manual → Engine PDA (Infix / Postfix) → ACCEPTED / REJECTED + Tabel Trace`

**Link Repository:** https://github.com/FahryFauzi-001/pda-math-recognizer

---

## 1. Anggota Kelompok

| No | Nama Lengkap | NIM |
| :-: | :--- | :--- |
| 1 | Fernandes | 2802396644 |
| 2 | Muhammad Fahry Fauzi | 2802534222 |
| 3 | Billy Ananda Arianto | 2802478096 |
| 4 | Nathanael Calvin | 2802399835 |
| 5 | Jeremy Karsten Setiady | 2802408764 |

---

## 2. Notasi yang Dipilih & Alasan Pemilihan PDA

### Notasi & Scope Bahasa
- **Notasi yang dikenali:** **Infix** (contoh: `(a + b) * c`) dan **Postfix / RPN** (contoh: `a b + c *`).
- **Alfabet Terminal:** $\Sigma = \lbrace \text{id}, +, -, *, /, \hat{}, (, ) \rbrace$
  - `id`: abstraksi token untuk operand (variabel/identifier seperti `a`, `x1`, `var_2` serta bilangan integer/desimal seperti `12`, `3.5`).
  - Operator biner: $\text{op} \in \lbrace +, -, *, /, \hat{} \rbrace$ (**tanpa operator unary**).
  - Tanda kurung `(` dan `)`: **hanya valid pada Infix** dan otomatis ditolak pada Postfix.

### Mengapa Pushdown Automaton (PDA), bukan DFA/NFA?
1. **Kurung bersarang tak terbatas pada Infix:** Mencocokkan kurung buka dan kurung tutup bersarang seperti `(((a + b)))` memiliki pola menyerupai bahasa $a^n b^n$ yang termasuk *Context-Free Language (CFL)* dan secara matematis tidak dapat dikenali oleh DFA/NFA karena keterbatasan *finite states* (sesuai *Pumping Lemma for Regular Languages*).
2. **Pelacakan keseimbangan operand-operator pada Postfix:** Setiap operator biner membutuhkan minimal 2 operand yang tersedia dan menghasilkan 1 operand baru, serta pada akhir ekspresi harus tersisa tepat 1 operand. Jumlah operand yang menumpuk sebelum operator dapat tumbuh sembarang besar (*unbounded*), sehingga memerlukan memori **Stack (LIFO)** milik PDA.

---

## 3. Desain Automata (Kontrak 1-to-1)

Spesifikasi lengkap beserta verifikasi manual seluruh *edge cases* terdokumentasi di [DESIGN.md](DESIGN.md).

### 3.1 Definisi Formal 7-Tuple

#### PDA Infix — $M_{\text{infix}}$
$$M_{\text{infix}} = (Q_{\text{in}}, \Sigma, \Gamma_{\text{in}}, \delta_{\text{in}}, q_0, Z_0, F_{\text{in}})$$
- $Q_{\text{in}} = \lbrace q_0, q_1, q_{\text{acc}} \rbrace$ ($q_0$: *expect operand*, $q_1$: *expect operator / `)` / akhir input*, $q_{\text{acc}}$: *accept state*)
- $\Sigma = \lbrace \text{id}, +, -, *, /, \hat{}, (, ) \rbrace$
- $\Gamma_{\text{in}} = \lbrace Z_0, P \rbrace$ ($Z_0$: dasar stack, $P$: penanda kurung buka `(`)
- State awal: $q_0$, simbol awal stack: $Z_0$, state penerima: $F_{\text{in}} = \lbrace q_{\text{acc}} \rbrace$

#### PDA Postfix — $M_{\text{postfix}}$
$$M_{\text{postfix}} = (Q_{\text{post}}, \Sigma, \Gamma_{\text{post}}, \delta_{\text{post}}, q_0, Z_0, F_{\text{post}})$$
- $Q_{\text{post}} = \lbrace q_0, q_{\text{pop}}, q_{\text{check}}, q_{\text{acc}} \rbrace$ ($q_0$: baca token, $q_{\text{pop}}$: helper cek operand ke-2, $q_{\text{check}}$: helper cek tepat 1 operand di akhir input, $q_{\text{acc}}$: *accept state*)
- $\Sigma = \lbrace \text{id}, +, -, *, /, \hat{}, (, ) \rbrace$ (`(` dan `)` tidak memiliki transisi di $\delta_{\text{post}}$)
- $\Gamma_{\text{post}} = \lbrace Z_0, E \rbrace$ ($Z_0$: dasar stack, $E$: penanda 1 operand / hasil sub-ekspresi)
- State awal: $q_0$, simbol awal stack: $Z_0$, state penerima: $F_{\text{post}} = \lbrace q_{\text{acc}} \rbrace$

---

### 3.2 Tabel Transisi Lengkap δ(state, input, stack_top) → (next_state, stack_push)

> **Konvensi:** Setiap transisi hanya membaca **1 simbol puncak stack**. Simbol paling kiri pada `Stack Push` adalah puncak stack baru (TOP), $\varepsilon$ berarti *pop*, dan $\text{op} \in \lbrace +, -, *, /, \hat{} \rbrace$. Kombinasi di luar tabel otomatis **REJECTED**.

#### Tabel Transisi PDA Infix ($\delta_{\text{in}}$ — 8 kelompok aturan / 16 entri)

| Rule ID | State | Input | Stack Top | Next State | Stack Push | Keterangan |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `IN-01` | $q_0$ | `id` | $Z_0$ | $q_1$ | $Z_0$ | Baca operand di luar kurung |
| `IN-02` | $q_0$ | `id` | $P$ | $q_1$ | $P$ | Baca operand di dalam kurung |
| `IN-03` | $q_0$ | `(` | $Z_0$ | $q_0$ | $P\,Z_0$ | Push penanda kurung `P` di atas $Z_0$ |
| `IN-04` | $q_0$ | `(` | $P$ | $q_0$ | $P\,P$ | Push penanda kurung bersarang `P` di atas `P` |
| `IN-05` | $q_1$ | `op` | $Z_0$ | $q_0$ | $Z_0$ | Baca operator biner di luar kurung |
| `IN-06` | $q_1$ | `op` | $P$ | $q_0$ | $P$ | Baca operator biner di dalam kurung |
| `IN-07` | $q_1$ | `)` | $P$ | $q_1$ | $\varepsilon$ | Cocokkan kurung tutup, pop `P` |
| `IN-08` | $q_1$ | $\varepsilon$ *(EOF)* | $Z_0$ | $q_{\text{acc}}$ | $Z_0$ | Input habis & semua kurung seimbang $\implies$ terima |

#### Tabel Transisi PDA Postfix ($\delta_{\text{post}}$ — 6 kelompok aturan / 10 entri)

| Rule ID | State | Input | Stack Top | Next State | Stack Push | Keterangan |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `PO-01` | $q_0$ | `id` | $Z_0$ | $q_0$ | $E\,Z_0$ | Push operand pertama `E` di atas $Z_0$ |
| `PO-02` | $q_0$ | `id` | $E$ | $q_0$ | $E\,E$ | Push operand tambahan `E` di atas `E` |
| `PO-03` | $q_0$ | `op` | $E$ | $q_{\text{pop}}$ | $\varepsilon$ | Pop operand ke-1 (`E`), masuk helper $q_{\text{pop}}$ |
| `PO-04` | $q_{\text{pop}}$ | $\varepsilon$ | $E$ | $q_0$ | $E$ | Verifikasi/pop operand ke-2 & push hasil `E` (net $-1$ `E`) |
| `PO-05` | $q_0$ | $\varepsilon$ *(EOF)* | $E$ | $q_{\text{check}}$ | $\varepsilon$ | Akhir input: pop 1 `E`, masuk helper $q_{\text{check}}$ |
| `PO-06` | $q_{\text{check}}$ | $\varepsilon$ | $Z_0$ | $q_{\text{acc}}$ | $Z_0$ | Top = $Z_0$ (tersisa tepat 1 operand) $\implies$ terima |

---

### 3.3 Diagram Transisi State PDA

#### Diagram PDA Infix ($M_{\text{infix}}$)
![Diagram Transisi State PDA Infix](diagrams/pda_infix.png)

#### Diagram PDA Postfix ($M_{\text{postfix}}$)
![Diagram Transisi State PDA Postfix](diagrams/pda_postfix.png)

*(Versi vektor SVG dan sumber Mermaid juga tersedia di folder `diagrams/`: `pda_infix.svg`, `pda_postfix.svg`, `pda_infix.mmd`, `pda_postfix.mmd`.)*

---

## 4. Arsitektur Program & Sinkronisasi 1-to-1

### Alur Eksekusi (`automata.py`)
```text
Input String
   │
   ▼
tokenize(expr)              [Lexer manual karakter-per-karakter, TANPA re & TANPA eval()]
   │  └─ Karakter ilegal / angka tak valid ─► LexicalError ─► REJECTED
   ▼
PushdownAutomaton.run()     [Mesin PDA deterministik berbasis Python list sebagai Stack LIFO]
   │  ├─ Lookup (state, token.type, stack[-1]) pada dictionary transisi δ
   │  ├─ Jalankan helper ε-transisi segera bila masuk q_pop (Postfix)
   │  └─ Saat EOF, jalankan ε-transisi akhir (IN-08 / PO-05 → PO-06) menuju q_acc
   ▼
Hasil: {status: ACCEPTED/REJECTED, reason, tokens, trace[step..stack_after]}
```

### Sinkronisasi 1-to-1 dengan Desain Formal
- Seluruh aturan pada [DESIGN.md](DESIGN.md) dipetakan langsung ke dictionary eksplisit `INFIX_TRANSITIONS` (`IN-01` s.d. `IN-08`, 16 entri) dan `POSTFIX_TRANSITIONS` (`PO-01` s.d. `PO-06`, 10 entri) di [automata.py](automata.py).
- Setiap langkah transisi mencatat `step`, `state_before`, `token`, `stack_before`, `transition_rule` (lengkap dengan Rule ID), `state_after`, dan `stack_after`.
- Kepatuhan bebas `re` dan bebas `eval`/`exec` serta kecocokan 7-tuple & jumlah aturan diverifikasi otomatis oleh unit test di [test_automata.py](test_automata.py) (`TestDesignConstraintsAndSync`).

### Struktur Repositori

```text
pda-math-recognizer/
├── DESIGN.md                # Definisi formal 7-tuple, tabel transisi δ, verifikasi manual, & Mermaid
├── automata.py              # Lexer manual (tanpa regex/eval) + Engine PDA Infix & Postfix
├── test_automata.py         # Unit test kasus valid, invalid, edge cases, & lintas notasi
├── demo_automata.ipynb      # Notebook demo (widget input + tabel trace)
├── requirements.txt         # Dependensi minimal untuk notebook demo
├── diagrams/                # Diagram PDA (PNG, SVG, & Mermaid .mmd)
├── screenshots/             # Folder penyimpanan screenshot untuk lampiran laporan PDF
├── README.md                # Dokumentasi lengkap repositori
└── laporan_pda_automata.pdf # Laporan akhir tugas Teori Bahasa dan Automata
```

---

## 5. Instalasi & Cara Menjalankan

### Prasyarat
- **Python 3.10+** (core program `automata.py` dan `test_automata.py` hanya menggunakan *Python standard library*, tanpa dependensi eksternal).
- Untuk menjalankan notebook demo (`demo_automata.ipynb`), pasang dependensi minimal dari `requirements.txt`:

```powershell
py -m pip install -r requirements.txt
```
*(Di macOS/Linux, ganti `py` dengan `python3`.)*

### Menjalankan Unit Test
```powershell
py -m unittest -v test_automata.py
```

### Menjalankan Contoh CLI
```powershell
py automata.py
```

### Membuka Demo Jupyter Notebook
```powershell
py -m jupyter notebook demo_automata.ipynb
```
Jalankan seluruh cell dari atas ke bawah (*Run All*). Bagian akhir menyediakan widget interaktif (`ipywidgets`) serta cell fallback berbasis `input()` standar.

---

## 6. Contoh Hasil Pengujian & Tabel Trace

### Ringkasan Perbandingan Lintas Notasi

| Ekspresi | PDA Infix | PDA Postfix | Penjelasan |
| :--- | :---: | :---: | :--- |
| `a + b` | **ACCEPTED** | **REJECTED** | Infix valid; di Postfix, `+` kekurangan operand ke-2 (`q_pop` melihat `Z0`) |
| `a b +` | **REJECTED** | **ACCEPTED** | Postfix valid; di Infix, dua operand berurutan ditolak di `q1` |
| `(a + b) * c` | **ACCEPTED** | **REJECTED** | Kurung valid di Infix; tanda kurung ditolak di Postfix |
| `a b + c *` | **REJECTED** | **ACCEPTED** | Postfix majemuk valid; ditolak di Infix |
| `a + * b` | **REJECTED** | **REJECTED** | Operator berurutan — invalid pada kedua notasi |
| `(a + b` | **REJECTED** | **REJECTED** | Kurung buka tak ditutup (`top = P` saat EOF di Infix; `(` ditolak di Postfix) |
| `a` | **ACCEPTED** | **ACCEPTED** | Operand tunggal valid di kedua notasi |

### Contoh Tabel Trace — Infix Valid: `(a + b) * c` → **ACCEPTED**

| Step | State Before | Token | Stack Before | Transition Rule | State After | Stack After |
| :-: | :---: | :---: | :---: | :--- | :---: | :---: |
| 1 | `q0` | `(` | `Z0` | `IN-03: δ(q0, (, Z0) → (q0, P Z0)` | `q0` | `P Z0` |
| 2 | `q0` | `id ('a')` | `P Z0` | `IN-02: δ(q0, id, P) → (q1, P)` | `q1` | `P Z0` |
| 3 | `q1` | `+` | `P Z0` | `IN-06: δ(q1, +, P) → (q0, P)` | `q0` | `P Z0` |
| 4 | `q0` | `id ('b')` | `P Z0` | `IN-02: δ(q0, id, P) → (q1, P)` | `q1` | `P Z0` |
| 5 | `q1` | `)` | `P Z0` | `IN-07: δ(q1, ), P) → (q1, ε)` | `q1` | `Z0` |
| 6 | `q1` | `*` | `Z0` | `IN-05: δ(q1, *, Z0) → (q0, Z0)` | `q0` | `Z0` |
| 7 | `q0` | `id ('c')` | `Z0` | `IN-01: δ(q0, id, Z0) → (q1, Z0)` | `q1` | `Z0` |
| 8 | `q1` | `ε (EOF)` | `Z0` | `IN-08: δ(q1, ε, Z0) → (q_acc, Z0)` | `q_acc` | `Z0` |

### Contoh Tabel Trace — Postfix Valid: `a b + c *` → **ACCEPTED**

| Step | State Before | Token | Stack Before | Transition Rule | State After | Stack After |
| :-: | :---: | :---: | :---: | :--- | :---: | :---: |
| 1 | `q0` | `id ('a')` | `Z0` | `PO-01: δ(q0, id, Z0) → (q0, E Z0)` | `q0` | `E Z0` |
| 2 | `q0` | `id ('b')` | `E Z0` | `PO-02: δ(q0, id, E) → (q0, E E)` | `q0` | `E E Z0` |
| 3 | `q0` | `+` | `E E Z0` | `PO-03: δ(q0, +, E) → (q_pop, ε)` | `q_pop` | `E Z0` |
| 4 | `q_pop` | `ε` | `E Z0` | `PO-04: δ(q_pop, ε, E) → (q0, E)` | `q0` | `E Z0` |
| 5 | `q0` | `id ('c')` | `E Z0` | `PO-02: δ(q0, id, E) → (q0, E E)` | `q0` | `E E Z0` |
| 6 | `q0` | `*` | `E E Z0` | `PO-03: δ(q0, *, E) → (q_pop, ε)` | `q_pop` | `E Z0` |
| 7 | `q_pop` | `ε` | `E Z0` | `PO-04: δ(q_pop, ε, E) → (q0, E)` | `q0` | `E Z0` |
| 8 | `q0` | `ε (EOF)` | `E Z0` | `PO-05: δ(q0, ε, E) → (q_check, ε)` | `q_check` | `Z0` |
| 9 | `q_check` | `ε (EOF)` | `Z0` | `PO-06: δ(q_check, ε, Z0) → (q_acc, Z0)` | `q_acc` | `Z0` |

### Contoh Tabel Trace — Infix Invalid: `a + * b` → **REJECTED**

| Step | State Before | Token | Stack Before | Transition Rule | State After | Stack After |
| :-: | :---: | :---: | :---: | :--- | :---: | :---: |
| 1 | `q0` | `id ('a')` | `Z0` | `IN-01: δ(q0, id, Z0) → (q1, Z0)` | `q1` | `Z0` |
| 2 | `q1` | `+` | `Z0` | `IN-05: δ(q1, +, Z0) → (q0, Z0)` | `q0` | `Z0` |
| 3 | `q0` | `*` | `Z0` | `NONE (REJECT)` | `REJECTED` | `Z0` |

> **Alasan:** Operator `*` tidak valid di state `q0` (diharapkan operand atau `(`; operator berurutan tidak diizinkan).

---

## 7. Lampiran Penggunaan AI

Sesuai ketentuan keterbukaan penggunaan AI dalam pengerjaan tugas, bantuan AI difokuskan pada formalisasi desain dari ide kelompok, inisialisasi struktur proyek, serta generasi kode program dan pengujian. Penyusunan dokumentasi `README.md` dan laporan akhir `laporan_pda_automata.pdf` dilakukan secara mandiri oleh kelompok berdasarkan hasil verifikasi tersebut. Bukti tangkapan layar (*screenshot*) tiap tahap disimpan di folder [screenshots/](screenshots/README.md).

| No | Tahap | Peran Kelompok & Ringkasan Prompt | Output & Verifikasi Kelompok | File Screenshot |
| :-: | :--- | :--- | :--- | :--- |
| 1 | Penyampaian Ide & Formalisasi Desain PDA | Kelompok menentukan ide & batasan sistem (PDA Infix & Postfix, operator biner `+ - * / ^` tanpa unary, $\Sigma = \lbrace \text{id}, +, -, *, /, \hat{}, (, ) \rbrace$, peran stack, tanpa regex/eval) lalu meminta penyusunan 7-tuple, tabel transisi $\delta$, verifikasi manual 16 *edge cases*, dan diagram Mermaid | Diverifikasi kesesuaian aturan 1-simbol puncak stack & helper state (`q_pop`, `q_check`) pada `DESIGN.md` serta diagram di `diagrams/` | `screenshots/01_ide_dan_desain.png` |
| 2 | Pembuatan Struktur Proyek | Kelompok memberikan rancangan pohon direktori proyek `pda-math-recognizer/` dan spesifikasi grammar/token, lalu meminta pembuatan kerangka struktur folder dan file sesuai desain | Diverifikasi susunan folder (`automata.py`, `test_automata.py`, `demo_automata.ipynb`, `diagrams/`, `screenshots/`) sesuai rencana | `screenshots/02_struktur_proyek.png` |
| 3 | Generasi Kode Program, Unit Test, & Demo | Meminta implementasi lexer manual + engine PDA 1-to-1 dengan `DESIGN.md` (`automata.py`), unit test (`test_automata.py`), serta notebook demo (`demo_automata.ipynb` & `requirements.txt`) | Diverifikasi bebas `re`/`eval` (AST check), 18/18 unit test PASS, dan 11 cell notebook berjalan 0 error (*Run All*) | `screenshots/03_generasi_kode_dan_demo.png` |
