# Desain Formal Pushdown Automaton (PDA) — Math Expression Recognizer

Dokumen ini menjadi **kontrak desain 1-to-1** sebelum tahap implementasi kode (`automata.py`). Seluruh definisi formal, tabel transisi $\delta$, verifikasi *edge cases*, dan diagram state di bawah ini akan dipetakan secara langsung ke aturan transisi di dalam kode program (**tanpa regex** dan **tanpa `eval()`**).

---

## 0. Ringkasan Keputusan Desain & Konvensi

### Mengapa Pushdown Automaton (PDA)?
Pengenalan ekspresi matematika **Infix** (dengan tanda kurung bersarang tak terbatas seperti `(((a + b)))`) dan **Postfix** (yang mengharuskan pelacakan jumlah operand tersedia di stack untuk setiap operator biner) termasuk **Context-Free Language (CFL)**, bukan *Regular Language*. DFA/NFA hanya memiliki memori berhingga (*finite states*) sehingga tidak mampu mencocokkan kedalaman kurung sembarang maupun menghitung keseimbangan operand-operator. PDA mengatasi hal ini dengan menambahkan struktur memori **Stack** (*LIFO*).

### Kontrak Alur & Alfabet
$$\text{Input String} \longrightarrow \text{Lexer Manual (tanpa regex/eval)} \longrightarrow \text{PDA (Infix / Postfix)} \longrightarrow \text{ACCEPTED / REJECTED + Tabel Trace}$$

- **Alfabet Terminal Global:**
  $$\Sigma = \lbrace \text{id}, +, -, *, /, \hat{}, (, ) \rbrace$$
  - `id`: token abstraksi dari lexer untuk operand (variabel/identifier seperti `a`, `x1`, serta bilangan integer/desimal seperti `42`, `3.14`).
  - Operator biner: $\text{op} \in \lbrace +, -, *, /, \hat{} \rbrace$ (**tanpa operator unary**).
  - Delimiter kurung: `(`, `)` — **hanya valid pada PDA Infix** dan **ditolak pada PDA Postfix**.
  - Spasi/whitespace diabaikan oleh lexer sebagai pemisah token. Karakter ilegal (di luar aturan leksikal) ditolak pada tahap lexer sebelum mencapai PDA.

### Konvensi Stack & Penerimaan PDA
1. **Representasi Konfigurasi (*Instantaneous Description*):** $(q, w, \alpha)$, dengan $q \in Q$ adalah state saat ini, $w \in \Sigma^*$ adalah sisa urutan token input, dan $\alpha \in \Gamma^*$ adalah isi stack dengan **simbol paling kiri merupakan puncak stack (TOP)** dan $Z_0$ berada di paling kanan (dasar stack).
2. **Aturan Transisi Standar (1 Simbol Puncak Stack):** Setiap transisi $\delta(q, a, X) \to (q', \gamma)$ hanya membaca **tepat 1 simbol puncak stack** $X \in \Gamma$, men-pop $X$, lalu men-push string $\gamma \in \Gamma^*$ (simbol paling kiri $\gamma$ menjadi puncak baru; $\gamma = \varepsilon$ berarti hanya *pop*; $\gamma = X$ berarti stack tidak berubah).
3. **Penerimaan (*Acceptance by Final State*):** Input dinyatakan **ACCEPTED** jika dan hanya jika seluruh token input telah habis terbaca ($w = \varepsilon$) dan PDA berada di state penerima $q \in F$ (pada kedua desain ini, kondisi tersebut sekaligus memastikan stack tepat kembali menjadi $[Z_0]$).
4. **Implicit Reject:** Setiap kombinasi `(state, input, stack_top)` yang tidak tercantum dalam tabel transisi $\delta$ bernilai $\emptyset$ (transisi tidak terdefinisi $\implies$ **REJECTED**).
5. **Kesetaraan Eksekusi Deterministik 1-to-1:** Pada kedua PDA, transisi $\varepsilon$ akhir-input (`IN-08` pada Infix dan `PO-05` pada Postfix) menuju state (`q_acc` / `q_check`) yang tidak memiliki transisi baca-input; sehingga dalam semantik PDA formal, cabang tersebut hanya mungkin berujung *accept* apabila sisa input kosong ($w = \varepsilon$). Oleh karena itu, implementasi mesin PDA nanti dapat mengeksekusi tabel transisi $\delta$ ini secara **1-to-1 dan deterministik (tanpa backtracking)**:
   - Selama token input masih ada: cocokkan `(state, token, stack_top)`, lalu segera jalankan transisi helper $\varepsilon$ jika berada di helper state (mis. `q_pop`).
   - Setelah seluruh token habis (`EOF`): jalankan transisi $\varepsilon$ akhir-input hingga mencapai $q_{\text{acc}}$ atau terhenti (**REJECTED**).

---

## 1. Definisi Formal 7-Tuple

### 1.1 PDA Infix — $M_{\text{infix}}$

$$M_{\text{infix}} = (Q_{\text{in}}, \Sigma, \Gamma_{\text{in}}, \delta_{\text{in}}, q_0, Z_0, F_{\text{in}})$$

| Komponen | Definisi | Keterangan |
| :--- | :--- | :--- |
| $Q_{\text{in}}$ | $\lbrace q_0, q_1, q_{\text{acc}} \rbrace$ | $q_0$: *expect operand* (`id` atau `(`); $q_1$: *expect operator / `)` / akhir input*; $q_{\text{acc}}$: *accept state* |
| $\Sigma$ | $\lbrace \text{id}, +, -, *, /, \hat{}, (, ) \rbrace$ | Alfabet terminal ekspresi matematika |
| $\Gamma_{\text{in}}$ | $\lbrace Z_0, P \rbrace$ | $Z_0$: penanda dasar stack; $P$: penanda kurung buka `(` yang belum ditutup |
| $\delta_{\text{in}}$ | $Q_{\text{in}} \times (\Sigma \cup \lbrace \varepsilon \rbrace) \times \Gamma_{\text{in}} \to \mathcal{P}(Q_{\text{in}} \times \Gamma_{\text{in}}^*)$ | Fungsi transisi lengkap pada Bagian 2.1 |
| $q_0$ | $q_0$ | State awal (mulai dengan mengharapkan operand atau kurung buka) |
| $Z_0$ | $Z_0$ | Simbol awal stack |
| $F_{\text{in}}$ | $\lbrace q_{\text{acc}} \rbrace$ | Himpunan state penerima |

---

### 1.2 PDA Postfix — $M_{\text{postfix}}$

$$M_{\text{postfix}} = (Q_{\text{post}}, \Sigma, \Gamma_{\text{post}}, \delta_{\text{post}}, q_0, Z_0, F_{\text{post}})$$

| Komponen | Definisi | Keterangan |
| :--- | :--- | :--- |
| $Q_{\text{post}}$ | $\lbrace q_0, q_{\text{pop}}, q_{\text{check}}, q_{\text{acc}} \rbrace$ | $q_0$: baca token (`id`/`op`); $q_{\text{pop}}$: helper cek operand ke-2 saat baca operator biner; $q_{\text{check}}$: helper validasi tepat 1 operand di akhir input; $q_{\text{acc}}$: *accept state* |
| $\Sigma$ | $\lbrace \text{id}, +, -, *, /, \hat{}, (, ) \rbrace$ | Alfabet terminal global (`(` dan `)` tidak memiliki transisi di $\delta_{\text{post}}$ sehingga otomatis ditolak) |
| $\Gamma_{\text{post}}$ | $\lbrace Z_0, E \rbrace$ | $Z_0$: penanda dasar stack; $E$: penanda 1 operand / hasil sub-ekspresi yang tersedia di stack |
| $\delta_{\text{post}}$ | $Q_{\text{post}} \times (\Sigma \cup \lbrace \varepsilon \rbrace) \times \Gamma_{\text{post}} \to \mathcal{P}(Q_{\text{post}} \times \Gamma_{\text{post}}^*)$ | Fungsi transisi lengkap pada Bagian 2.2 |
| $q_0$ | $q_0$ | State awal (membaca aliran token Postfix) |
| $Z_0$ | $Z_0$ | Simbol awal stack |
| $F_{\text{post}}$ | $\lbrace q_{\text{acc}} \rbrace$ | Himpunan state penerima |

---

## 2. Tabel Transisi Lengkap δ(state, input, stack_top) → (next_state, stack_push)

> **Catatan Notasi Operator:** Untuk keterbacaan tabel, $\text{op}$ merepresentasikan 5 simbol operator biner secara terpisah: $\text{op} \in \lbrace +, -, *, /, \hat{} \rbrace$. Pada implementasi kode, masing-masing simbol operator memiliki entri transisi sendiri yang identik dengan baris $\text{op}$ terkait.

### 2.1 Tabel Transisi PDA Infix ($\delta_{\text{in}}$)

| Rule ID | Current State | Input | Stack Top | Next State | Stack Push | Makna / Aksi Stack |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `IN-01` | $q_0$ | `id` | $Z_0$ | $q_1$ | $Z_0$ | Baca operand di luar kurung (stack tetap), pindah ke mode tunggu operator |
| `IN-02` | $q_0$ | `id` | $P$ | $q_1$ | $P$ | Baca operand di dalam kurung (stack tetap), pindah ke mode tunggu operator |
| `IN-03` | $q_0$ | `(` | $Z_0$ | $q_0$ | $P\,Z_0$ | Baca kurung buka terluar, **push `P`** di atas $Z_0$, tetap tunggu operand |
| `IN-04` | $q_0$ | `(` | $P$ | $q_0$ | $P\,P$ | Baca kurung buka bersarang, **push `P`** di atas $P$, tetap tunggu operand |
| `IN-05` | $q_1$ | `op` (`+`, `-`, `*`, `/`, `^`) | $Z_0$ | $q_0$ | $Z_0$ | Baca operator biner di luar kurung (stack tetap), kembali tunggu operand kanan |
| `IN-06` | $q_1$ | `op` (`+`, `-`, `*`, `/`, `^`) | $P$ | $q_0$ | $P$ | Baca operator biner di dalam kurung (stack tetap), kembali tunggu operand kanan |
| `IN-07` | $q_1$ | `)` | $P$ | $q_1$ | $\varepsilon$ | Baca kurung tutup yang cocok, **pop `P`**, tetap di $q_1$ (sub-ekspresi selesai) |
| `IN-08` | $q_1$ | $\varepsilon$ *(akhir input)* | $Z_0$ | $q_{\text{acc}}$ | $Z_0$ | Seluruh input habis dan semua kurung seimbang (top = $Z_0$), **terima** |

*Total entri terdefinisi jika `op` diekspansi ke 5 operator: $1 + 1 + 1 + 1 + 5 + 5 + 1 + 1 = 16$ transisi.*

**Ringkasan Kondisi Penolakan Implisit (*Undefined Transitions*) pada PDA Infix:**
- Di $q_0$: menerima `op` (operator di awal / unary / dua operator beruntun), menerima `)` (kurung kosong `()` atau operator sebelum `)`), atau input habis (ekspresi kosong / berakhir di operator).
- Di $q_1$: menerima `id` (dua operand berurutan tanpa operator), menerima `(` (perkalian implisit seperti `a(b)` tidak valid), menerima `)` saat puncak stack $Z_0$ (kurung tutup berlebih), atau input habis saat puncak stack masih $P$ (kurung buka belum ditutup).
- Di $q_{\text{acc}}$: tidak ada transisi keluar.

---

### 2.2 Tabel Transisi PDA Postfix ($\delta_{\text{post}}$)

| Rule ID | Current State | Input | Stack Top | Next State | Stack Push | Makna / Aksi Stack |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `PO-01` | $q_0$ | `id` | $Z_0$ | $q_0$ | $E\,Z_0$ | Baca operand pertama, **push `E`** di atas $Z_0$ |
| `PO-02` | $q_0$ | `id` | $E$ | $q_0$ | $E\,E$ | Baca operand tambahan, **push `E`** di atas $E$ |
| `PO-03` | $q_0$ | `op` (`+`, `-`, `*`, `/`, `^`) | $E$ | $q_{\text{pop}}$ | $\varepsilon$ | Baca operator biner: **pop operand ke-1 (`E`)**, masuk helper $q_{\text{pop}}$ untuk cek operand ke-2 |
| `PO-04` | $q_{\text{pop}}$ | $\varepsilon$ | $E$ | $q_0$ | $E$ | Di $q_{\text{pop}}$, puncak stack adalah `E` (operand ke-2 ada): secara atomik pop operand ke-2 & **push 1 hasil `E`** (efek bersih $-1$ `E`), kembali ke $q_0$ |
| `PO-05` | $q_0$ | $\varepsilon$ *(akhir input)* | $E$ | $q_{\text{check}}$ | $\varepsilon$ | Di akhir input, **pop 1 `E`** dan masuk helper $q_{\text{check}}$ untuk memastikan tidak ada `E` lain di bawahnya |
| `PO-06` | $q_{\text{check}}$ | $\varepsilon$ | $Z_0$ | $q_{\text{acc}}$ | $Z_0$ | Di $q_{\text{check}}$, puncak stack adalah $Z_0$ (berarti tadi tersisa **tepat 1 operand**), **terima** |

*Total entri terdefinisi jika `op` diekspansi ke 5 operator: $1 + 1 + 5 + 1 + 1 + 1 = 10$ transisi.*

**Ringkasan Kondisi Penolakan Implisit (*Undefined Transitions*) pada PDA Postfix:**
- Di $q_0$: menerima `(` atau `)` (tanda kurung tidak valid di Postfix), menerima `op` saat puncak stack $Z_0$ (0 operand tersedia), atau input habis saat puncak stack $Z_0$ (input kosong / 0 operand).
- Di $q_{\text{pop}}$: puncak stack adalah $Z_0$ (operand ke-2 tidak tersedia — mis. `a +` atau `a + b`).
- Di $q_{\text{check}}$: puncak stack masih `E` (di akhir input tersisa $\ge 2$ operand — mis. `a b`).
- Di $q_{\text{acc}}$: tidak ada transisi keluar.

---

## 3. Verifikasi Manual terhadap Edge Cases

Format jejak ringkas: `(q, sisa_input, stack_top_ke_bawah)`.

### 3.1 Verifikasi PDA Infix ($M_{\text{infix}}$)

| No | Input | Token | Ringkasan Jejak Transisi | Hasil | Alasan |
| :-: | :--- | :--- | :--- | :-: | :--- |
| 1 | `"a + b"` | `id + id` | $(q_0, \text{id}+\text{id}, Z_0) \xrightarrow{\text{IN-01}} (q_1, +\text{id}, Z_0) \xrightarrow{\text{IN-05}} (q_0, \text{id}, Z_0) \xrightarrow{\text{IN-01}} (q_1, \varepsilon, Z_0) \xrightarrow{\text{IN-08}} (q_{\text{acc}}, \varepsilon, Z_0)$ | **ACCEPTED** | Urutan `id op id` valid, input habis di $q_1$ dengan stack $Z_0$, mencapai $q_{\text{acc}}$. |
| 2 | `"(a + b) * c"` | `( id + id ) * id` | $(q_0,\dots,Z_0) \xrightarrow{\text{IN-03}} (q_0,\dots,PZ_0) \xrightarrow{\text{IN-02}} (q_1,\dots,PZ_0) \xrightarrow{\text{IN-06}} (q_0,\dots,PZ_0) \xrightarrow{\text{IN-02}} (q_1,)*\text{id},PZ_0) \xrightarrow{\text{IN-07}} (q_1,*\text{id},Z_0) \xrightarrow{\text{IN-05}} (q_0,\text{id},Z_0) \xrightarrow{\text{IN-01}} (q_1,\varepsilon,Z_0) \xrightarrow{\text{IN-08}} (q_{\text{acc}},\varepsilon,Z_0)$ | **ACCEPTED** | Kurung cocok (`P` di-push lalu di-pop), diikuti `*` dan `c`, berakhir di $q_{\text{acc}}$ dengan stack $Z_0$. |
| 3 | `"((a + b))"` | `( ( id + id ) )` | Push `P` dua kali (`IN-03`, `IN-04` $\to PPZ_0$), baca `a + b` (`IN-02`, `IN-06`, `IN-02`), pop `P` dua kali (`IN-07`, `IN-07` $\to Z_0$), lalu `IN-08` $\to (q_{\text{acc}}, \varepsilon, Z_0)$ | **ACCEPTED** | Kurung bersarang seimbang; kedua penanda `P` berhasil di-pop sebelum masuk $q_{\text{acc}}$. |
| 4 | `"()"` | `( )` | $(q_0, (), Z_0) \xrightarrow{\text{IN-03}} (q_0, ), PZ_0) \not\to$ | **REJECTED** | Di $q_0$ dengan puncak stack $P$, tidak ada transisi untuk `)` (kurung kosong tanpa operand). |
| 5 | `"(a + b"` | `( id + id` | $(q_0, (\text{id}+\text{id}, Z_0) \xrightarrow{\text{IN-03}} \xrightarrow{\text{IN-02}} \xrightarrow{\text{IN-06}} \xrightarrow{\text{IN-02}} (q_1, \varepsilon, PZ_0) \not\to$ | **REJECTED** | Input habis di $q_1$, tetapi puncak stack masih $P$ (bukan $Z_0$); kurung buka tidak ditutup sehingga `IN-08` gagal. |
| 6 | `"a + * b"` | `id + * id` | $(q_0, \text{id}+*\text{id}, Z_0) \xrightarrow{\text{IN-01}} (q_1, +*\text{id}, Z_0) \xrightarrow{\text{IN-05}} (q_0, *\text{id}, Z_0) \not\to$ | **REJECTED** | Setelah `+`, PDA berada di $q_0$ (mengharapkan operand), namun menerima `*`; $\delta_{\text{in}}(q_0, *, Z_0)$ tidak terdefinisi. |
| 7 | `"a b +"` | `id id +` | $(q_0, \text{id}\ \text{id}+, Z_0) \xrightarrow{\text{IN-01}} (q_1, \text{id}+, Z_0) \not\to$ | **REJECTED** | Di $q_1$ (mengharapkan operator/`)`), menerima `id` kedua; $\delta_{\text{in}}(q_1, \text{id}, Z_0)$ tidak terdefinisi (lintas notasi Postfix ditolak). |
| 8 | `""` | *(kosong)* | $(q_0, \varepsilon, Z_0) \not\to$ | **REJECTED** | Input kosong di state awal $q_0$; tidak ada transisi $\varepsilon$ dari $q_0$ dan $q_0 \notin F_{\text{in}}$. |

---

### 3.2 Verifikasi PDA Postfix ($M_{\text{postfix}}$)

| No | Input | Token | Ringkasan Jejak Transisi | Hasil | Alasan |
| :-: | :--- | :--- | :--- | :-: | :--- |
| 1 | `"a b +"` | `id id +` | $(q_0, \text{id}\ \text{id}+, Z_0) \xrightarrow{\text{PO-01}} (q_0, \text{id}+, EZ_0) \xrightarrow{\text{PO-02}} (q_0, +, EEZ_0) \xrightarrow{\text{PO-03}} (q_{\text{pop}}, \varepsilon, EZ_0) \xrightarrow{\text{PO-04}} (q_0, \varepsilon, EZ_0) \xrightarrow{\text{PO-05}} (q_{\text{check}}, \varepsilon, Z_0) \xrightarrow{\text{PO-06}} (q_{\text{acc}}, \varepsilon, Z_0)$ | **ACCEPTED** | 2 operand di-push, `+` mengonsumsi 2 `E` & menghasilkan 1 `E`, helper $q_{\text{check}}$ mengonfirmasi tepat 1 `E` tersisa. |
| 2 | `"a b + c *"` | `id id + id *` | Push `a`, `b` ($EEZ_0$) $\xrightarrow{+\text{ (PO-03,04)}} (q_0, \text{id}*, EZ_0) \xrightarrow{\text{PO-02}} (q_0, *, EEZ_0) \xrightarrow{*\text{ (PO-03,04)}} (q_0, \varepsilon, EZ_0) \xrightarrow{\text{PO-05}} (q_{\text{check}}, \varepsilon, Z_0) \xrightarrow{\text{PO-06}} (q_{\text{acc}}, \varepsilon, Z_0)$ | **ACCEPTED** | Sub-ekspresi `a b +` menyisakan 1 `E`, digabung dengan `c` lalu `*` menyisakan tepat 1 `E`, diterima via $q_{\text{check}} \to q_{\text{acc}}$. |
| 3 | `"a"` | `id` | $(q_0, \text{id}, Z_0) \xrightarrow{\text{PO-01}} (q_0, \varepsilon, EZ_0) \xrightarrow{\text{PO-05}} (q_{\text{check}}, \varepsilon, Z_0) \xrightarrow{\text{PO-06}} (q_{\text{acc}}, \varepsilon, Z_0)$ | **ACCEPTED** | Operand tunggal menyisakan tepat 1 `E` di atas $Z_0$, lolos validasi $q_{\text{check}}$. |
| 4 | `"a + b"` | `id + id` | $(q_0, \text{id}+\text{id}, Z_0) \xrightarrow{\text{PO-01}} (q_0, +\text{id}, EZ_0) \xrightarrow{\text{PO-03}} (q_{\text{pop}}, \text{id}, Z_0) \not\to$ | **REJECTED** | Saat `+` dibaca, baru ada 1 `E`; setelah pop pertama di $q_{\text{pop}}$, puncak stack adalah $Z_0$ (operand ke-2 tidak ada; lintas notasi Infix ditolak). |
| 5 | `"a b"` | `id id` | $(q_0, \text{id}\ \text{id}, Z_0) \xrightarrow{\text{PO-01}} (q_0, \text{id}, EZ_0) \xrightarrow{\text{PO-02}} (q_0, \varepsilon, EEZ_0) \xrightarrow{\text{PO-05}} (q_{\text{check}}, \varepsilon, EZ_0) \not\to$ | **REJECTED** | Di akhir input masih ada 2 `E`; setelah `PO-05` mem-pop 1 `E`, helper $q_{\text{check}}$ melihat puncak stack masih `E` (bukan $Z_0$). |
| 6 | `"a +"` | `id +` | $(q_0, \text{id}+, Z_0) \xrightarrow{\text{PO-01}} (q_0, +, EZ_0) \xrightarrow{\text{PO-03}} (q_{\text{pop}}, \varepsilon, Z_0) \not\to$ | **REJECTED** | Operator biner `+` memerlukan 2 operand, tetapi di $q_{\text{pop}}$ puncak stack adalah $Z_0$ (hanya tersedia 1 operand). |
| 7 | `"(a b +)"` | `( id id + )` | $(q_0, (\text{id}\ \text{id}+), Z_0) \not\to$ | **REJECTED** | Token `(` tidak memiliki transisi di $\delta_{\text{post}}$ karena tanda kurung tidak valid pada notasi Postfix. |
| 8 | `""` | *(kosong)* | $(q_0, \varepsilon, Z_0) \not\to$ | **REJECTED** | Input kosong menyisakan 0 operand (puncak stack $Z_0$, bukan `E`); `PO-05` tidak dapat dipicu dan $q_0 \notin F_{\text{post}}$. |

---

## 4. Diagram Transisi State (Mermaid)

Format label panah pada diagram mengikuti notasi standar PDA: `input, stack_top / stack_push` (dengan `op ∈ {+, -, *, /, ^}`). Salinan sumber Mermaid terpisah juga disimpan di [diagrams/pda_infix.mmd](diagrams/pda_infix.mmd) dan [diagrams/pda_postfix.mmd](diagrams/pda_postfix.mmd).

### 4.1 Diagram PDA Infix ($M_{\text{infix}}$)

```mermaid
stateDiagram-v2
    direction LR

    state "q0 (Expect Operand)" as q0
    state "q1 (Expect Op / Close / End)" as q1
    state "q_acc (Accept)" as q_acc

    [*] --> q0

    q0 --> q0 : IN-03 | (, Z0 / P Z0
    q0 --> q0 : IN-04 | (, P / P P
    q0 --> q1 : IN-01 | id, Z0 / Z0
    q0 --> q1 : IN-02 | id, P / P

    q1 --> q0 : IN-05 | op, Z0 / Z0
    q1 --> q0 : IN-06 | op, P / P
    q1 --> q1 : IN-07 | ), P / ε
    q1 --> q_acc : IN-08 | ε, Z0 / Z0

    q_acc --> [*]
```

### 4.2 Diagram PDA Postfix ($M_{\text{postfix}}$)

```mermaid
stateDiagram-v2
    direction LR

    state "q0 (Read Token)" as q0
    state "q_pop (Helper Cek Operand ke-2)" as q_pop
    state "q_check (Helper Cek Tepat 1 Operand)" as q_check
    state "q_acc (Accept)" as q_acc

    [*] --> q0

    q0 --> q0 : PO-01 | id, Z0 / E Z0
    q0 --> q0 : PO-02 | id, E / E E

    q0 --> q_pop : PO-03 | op, E / ε
    q_pop --> q0 : PO-04 | ε, E / E

    q0 --> q_check : PO-05 | ε, E / ε
    q_check --> q_acc : PO-06 | ε, Z0 / Z0

    q_acc --> [*]
```
