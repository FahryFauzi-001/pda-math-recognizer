"""
automata.py
===========
Manual Lexer (tanpa regex / eval) & Engine Pushdown Automaton (PDA)
untuk pengenalan ekspresi matematika notasi Infix dan Postfix (RPN).

Spesifikasi yang direncanakan:
- Token:
  - Bilangan integer & desimal (contoh: 42, 3.14)
  - Variabel / identifier opsional (contoh: x, var1)
  - Operator biner: +, -, *, /, ^
  - Tanda kurung (khusus Infix): (, )
- Engine PDA:
  - PDA Infix (dengan validasi keseimbangan tanda kurung dan aturan operator/operand)
  - PDA Postfix / RPN (dengan validasi kedalaman stack operand)
  - Trace eksekusi step-by-step (State, Input Token, Stack, Aksi/Transisi)

Status: Placeholder — akan diimplementasikan pada tahap/prompt berikutnya.
"""

# TODO: Implementasi Tokenizer / Lexer manual (tanpa modul `re` dan tanpa `eval`)
# TODO: Implementasi Engine PDA Infix + pencatatan trace step-by-step
# TODO: Implementasi Engine PDA Postfix (RPN) + pencatatan trace step-by-step
