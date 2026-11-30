from dataclasses import dataclass

OPERATORS = set("+-*/^")
SYMBOLS = OPERATORS | {"(", ")"}

@dataclass
class Token:
    type: str
    lexeme: str
    position: int

# 1. LEXER MANUAL (Tanpa regex & tanpa eval)
def tokenize(expr: str) -> list[Token]:
    tokens = []
    i, n = 0, len(expr)

    while i < n:
        ch = expr[i]
        if ch.isspace():
            i += 1
        elif ch.isalpha() or ch == "_":          # Variabel -> "id"
            start = i
            while i < n and (expr[i].isalnum() or expr[i] == "_"):
                i += 1
            tokens.append(Token("id", expr[start:i], start))
        elif ch.isdigit():                        # Angka -> "id"
            start = i
            while i < n and (expr[i].isdigit() or expr[i] == "."):
                i += 1
            lexeme = expr[start:i]
            if lexeme.count(".") > 1 or lexeme.endswith("."):
                raise ValueError(f"Angka tidak valid: {lexeme}")
            tokens.append(Token("id", lexeme, start))
        elif ch in SYMBOLS:                       # Operator & kurung
            tokens.append(Token(ch, ch, i))
            i += 1
        else:
            raise ValueError(f"Karakter tidak dikenal: '{ch}'")

    return tokens

# Helper untuk mencetak baris tabel stack
def print_row(step: int | str, token: str, state: str, aksi: str, stack: list[str]):
    isi_stack = " ".join(stack)
    print(f"{str(step):<5} | {token:<10} | {state:<7} | {aksi:<24} | [{isi_stack}]")

# 2. VALIDATOR PDA INFIX + TABEL STACK
def validate_infix(expr: str, show_table: bool = True) -> bool:
    if show_table:
        print(f"\n=== TRACE STACK INFIX: '{expr}' ===")
        print(f"{'Step':<5} | {'Token':<10} | {'State':<7} | {'Aksi':<24} | Stack (Bawah -> TOP)")
        print("-" * 72)

    try:
        tokens = tokenize(expr)
    except ValueError as err:
        if show_table:
            print(f"ERROR LEKSIKAL: {err}")
        return False

    state = "q0"
    stack = ["Z0"]
    if show_table:
        print_row(0, "START", state, "Inisialisasi stack", stack)

    for step, tok in enumerate(tokens, start=1):
        t = tok.type
        label_tok = f"{tok.lexeme} ({t})" if t == "id" else tok.lexeme

        if state == "q0":
            if t == "(":
                stack.append("P")
                if show_table:
                    print_row(step, label_tok, state, "Push P", stack)
            elif t == "id":
                state = "q1"
                if show_table:
                    print_row(step, label_tok, state, "Pindah ke q1", stack)
            else:
                if show_table:
                    print_row(step, label_tok, state, "DITOLAK (invalid di q0)", stack)
                return False

        elif state == "q1":
            if t == ")":
                if stack[-1] != "P":
                    if show_table:
                        print_row(step, label_tok, state, "DITOLAK (tanpa '(')", stack)
                    return False
                stack.pop()
                if show_table:
                    print_row(step, label_tok, state, "Pop P", stack)
            elif t in OPERATORS:
                state = "q0"
                if show_table:
                    print_row(step, label_tok, state, "Pindah ke q0", stack)
            else:
                if show_table:
                    print_row(step, label_tok, state, "DITOLAK (invalid di q1)", stack)
                return False

    # Pengecekan akhir input (epsilon)
    if state == "q1" and stack == ["Z0"]:
        state = "q_acc"
        if show_table:
            print_row("END", "ε (habis)", state, "DITERIMA (stack = Z0)", stack)
        return True

    if show_table:
        print_row("END", "ε (habis)", state, "DITOLAK (belum selesai)", stack)
    return False

# 3. VALIDATOR PDA POSTFIX + TABEL STACK
def validate_postfix(expr: str, show_table: bool = True) -> bool:
    if show_table:
        print(f"\n=== TRACE STACK POSTFIX: '{expr}' ===")
        print(f"{'Step':<5} | {'Token':<10} | {'State':<7} | {'Aksi':<24} | Stack (Bawah -> TOP)")
        print("-" * 72)

    try:
        tokens = tokenize(expr)
    except ValueError as err:
        if show_table:
            print(f"ERROR LEKSIKAL: {err}")
        return False

    stack = ["Z0"]
    if show_table:
        print_row(0, "START", "q0", "Inisialisasi stack", stack)

    for step, tok in enumerate(tokens, start=1):
        t = tok.type
        label_tok = f"{tok.lexeme} ({t})" if t == "id" else tok.lexeme

        if t == "id":
            stack.append("E")
            if show_table:
                print_row(step, label_tok, "q0", "Push E", stack)
        elif t in OPERATORS:
            if len(stack) < 3:
                if show_table:
                    print_row(step, label_tok, "q0", "DITOLAK (operand < 2)", stack)
                return False
            stack.pop()
            stack.pop()
            stack.append("E")
            if show_table:
                print_row(step, label_tok, "q0", "Pop 2 E, Push 1 E", stack)
        else:
            if show_table:
                print_row(step, label_tok, "q0", "DITOLAK (kurung dilarang)", stack)
            return False

    if stack == ["Z0", "E"]:
        if show_table:
            print_row("END", "ε (habis)", "q_acc", "DITERIMA (stack = Z0 E)", stack)
        return True

    if show_table:
        pesan = "DITOLAK (input kosong)" if stack == ["Z0"] else "DITOLAK (sisa > 1 E)"
        print_row("END", "ε (habis)", "q0", pesan, stack)
    return False

# 4. PENGUJIAN KEDUA NOTASI SEKALIGUS
def validate_both(expr: str, show_table: bool = True) -> dict:
    hasil_infix = validate_infix(expr, show_table=show_table)
    hasil_postfix = validate_postfix(expr, show_table=show_table)
    return {
        "expression": expr,
        "infix": hasil_infix,
        "postfix": hasil_postfix,
    }

# --- Contoh Menjalankan Program ---
if __name__ == "__main__":
    daftar_ekspresi = [
        "a + b",
        "(a + b) * c",
        "((a + b))",
        "()",
        "(a + b",
        "a + * b",
        "a b +",
        "a b + c *",
        "a",
        "a b",
        "a +",
        "(a b +)",
        "",
    ]

    for expr in daftar_ekspresi:
        print(validate_both(expr))
