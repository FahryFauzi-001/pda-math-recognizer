# PDA Math Recognizer (Infix & Postfix)

Implementasi **Pushdown Automaton (PDA)** sederhana menggunakan Python murni sebagai **validator sintaksis (recognizer)** — bukan kalkulator — untuk mengecek validitas ekspresi matematika dalam notasi **Infix** dan **Postfix (RPN)** lengkap dengan tampilan tabel trace isi stack langkah demi langkah.

Program dibangun tanpa library `re` (regex), tanpa `eval()`, dan tanpa dependensi eksternal:
`Input String → tokenize() [Lexer Manual] → validate_infix() / validate_postfix() → True/False + Tabel Trace Stack`

**Link Repository:** https://github.com/FahryFauzi-001/pda-math-recognizer

---

## Anggota Kelompok

| No | Nama Lengkap | NIM |
| :-: | :--- | :--- |
| 1 | Fernandes | 2802396644 |
| 2 | Muhammad Fahry Fauzi | 2802534222 |
| 3 | Billy Ananda Arianto | 2802478096 |
| 4 | Nathanael Calvin | 2802399835 |
| 5 | Jeremy Karsten Setiady | 2802408764 |
| 6 | Nara Samuel Parmonangan Sianturi | 2802524101 |

---

## Struktur Repositori

```text
pda-math-recognizer/
├── automata.py   # Lexer manual + Validator PDA Infix & Postfix + Tabel Trace Stack
└── README.md     # Dokumentasi program
```

---

## Ringkasan Cara Kerja (`automata.py`)

1. **Lexer Manual (`tokenize(expr)`):**
   Memecah string masukan karakter demi karakter (tanpa regex dan tanpa `eval`):
   - Variabel (`a`, `x1`, `var_2`) dan bilangan integer/desimal (`12`, `3.5`) diubah menjadi token bertipe `id`.
   - Operator biner yang didukung: `+`, `-`, `*`, `/`, `^`.
   - Tanda kurung `(` dan `)` dikenali sebagai token simbol.
   - Spasi/whitespace diabaikan, sedangkan karakter tidak dikenal atau format desimal tidak valid memicu `ValueError`.

2. **Validator PDA Infix (`validate_infix(expr, show_table=True)`):**
   - Menggunakan state `q0` (menunggu operand `id` atau `(`), `q1` (menunggu operator biner atau `)`), dan `q_acc` (diterima), serta stack awal `["Z0"]`.
   - Setiap kurung buka `(` melakukan **Push `P`**, dan setiap kurung tutup `)` melakukan **Pop `P`**.
   - Ekspresi dinyatakan valid (`True`) jika di akhir input mesin berada di `q1` dan stack kembali menjadi `["Z0"]`.

3. **Validator PDA Postfix (`validate_postfix(expr, show_table=True)`):**
   - Menggunakan stack awal `["Z0"]` dan melarang tanda kurung `(` maupun `)`.
   - Setiap operand `id` melakukan **Push `E`**.
   - Setiap operator biner mengecek ketersediaan minimal 2 operand di stack (`len(stack) >= 3`), lalu melakukan **Pop 2 `E`, Push 1 `E`**.
   - Ekspresi dinyatakan valid (`True`) jika di akhir input stack menyisakan tepat 1 hasil (`["Z0", "E"]`).

4. **Pengujian Sekaligus (`validate_both(expr, show_table=True)`):**
   Menjalankan `validate_infix` dan `validate_postfix` sekaligus dan mengembalikan dictionary `{"expression": ..., "infix": bool, "postfix": bool}`.

---

## Cara Menjalankan

### Prasyarat
- **Python 3.10+** (hanya menggunakan Python standard library, tidak perlu instalasi package tambahan).

### Menjalankan Program
```bash
python automata.py
```
*(Di Windows jika menggunakan launcher `py`, jalankan `py automata.py`. Program akan otomatis menguji 13 ekspresi uji Infix & Postfix beserta tabel trace stack-nya.)*

---

## Contoh Output Program

```text
=== TRACE STACK INFIX: '(a + b) * c' ===
Step  | Token      | State   | Aksi                     | Stack (Bawah -> TOP)
------------------------------------------------------------------------
0     | START      | q0      | Inisialisasi stack       | [Z0]
1     | (          | q0      | Push P                   | [Z0 P]
2     | a (id)     | q1      | Pindah ke q1             | [Z0 P]
3     | +          | q0      | Pindah ke q0             | [Z0 P]
4     | b (id)     | q1      | Pindah ke q1             | [Z0 P]
5     | )          | q1      | Pop P                    | [Z0]
6     | *          | q0      | Pindah ke q0             | [Z0]
7     | c (id)     | q1      | Pindah ke q1             | [Z0]
END   | ε (habis)  | q_acc   | DITERIMA (stack = Z0)    | [Z0]

=== TRACE STACK POSTFIX: '(a + b) * c' ===
Step  | Token      | State   | Aksi                     | Stack (Bawah -> TOP)
------------------------------------------------------------------------
0     | START      | q0      | Inisialisasi stack       | [Z0]
1     | (          | q0      | DITOLAK (kurung dilarang) | [Z0]
{'expression': '(a + b) * c', 'infix': True, 'postfix': False}

=== TRACE STACK INFIX: 'a b + c *' ===
Step  | Token      | State   | Aksi                     | Stack (Bawah -> TOP)
------------------------------------------------------------------------
0     | START      | q0      | Inisialisasi stack       | [Z0]
1     | a (id)     | q1      | Pindah ke q1             | [Z0]
2     | b (id)     | q1      | DITOLAK (invalid di q1)  | [Z0]

=== TRACE STACK POSTFIX: 'a b + c *' ===
Step  | Token      | State   | Aksi                     | Stack (Bawah -> TOP)
------------------------------------------------------------------------
0     | START      | q0      | Inisialisasi stack       | [Z0]
1     | a (id)     | q0      | Push E                   | [Z0 E]
2     | b (id)     | q0      | Push E                   | [Z0 E E]
3     | +          | q0      | Pop 2 E, Push 1 E        | [Z0 E]
4     | c (id)     | q0      | Push E                   | [Z0 E E]
5     | *          | q0      | Pop 2 E, Push 1 E        | [Z0 E]
END   | ε (habis)  | q_acc   | DITERIMA (stack = Z0 E)  | [Z0 E]
{'expression': 'a b + c *', 'infix': False, 'postfix': True}
```
