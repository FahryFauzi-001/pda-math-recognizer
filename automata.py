"""
automata.py
===========
Lexer manual (tanpa regex / `re` dan tanpa `eval()`) serta Engine Pushdown Automaton (PDA)
untuk pengenalan validitas ekspresi matematika notasi Infix dan Postfix (RPN).

Kontrak 1-to-1 dengan `DESIGN.md`:
- Alfabet terminal : Σ = {id, +, -, *, /, ^, (, )}
- Operator biner   : +, -, *, /, ^ (tanpa operator unary)
- PDA Infix        : Q = {q0, q1, q_acc}, Γ = {Z0, P}, F = {q_acc}, Rules IN-01..IN-08 (16 entri)
- PDA Postfix      : Q = {q0, q_pop, q_check, q_acc}, Γ = {Z0, E}, F = {q_acc}, Rules PO-01..PO-06 (10 entri)

Alur eksekusi:
    input string -> tokenize() [Lexer Manual] -> PushdownAutomaton.run() -> hasil + tabel trace
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


# ==============================================================================
# Konstanta Formal Alfabet & Simbol PDA (sinkron dengan DESIGN.md)
# ==============================================================================

EPSILON: str = "ε"
Z0: str = "Z0"

BINARY_OPERATORS: tuple[str, ...] = ("+", "-", "*", "/", "^")
PARENTHESES: tuple[str, ...] = ("(", ")")
TERMINAL_ALPHABET: frozenset[str] = frozenset({"id", *BINARY_OPERATORS, *PARENTHESES})


# ==============================================================================
# Struktur Data Token, Error Leksikal, dan Aturan Transisi
# ==============================================================================

@dataclass(frozen=True)
class Token:
    """Representasi satu token hasil lexer manual."""

    type: str      # Simbol terminal PDA: 'id', '+', '-', '*', '/', '^', '(', ')'
    lexeme: str    # Teks asli dari input (mis. 'x1', '3.5', '+')
    position: int  # Indeks karakter awal (0-based) pada input string

    def display(self) -> str:
        """Format token yang jelas untuk ditampilkan pada tabel trace."""
        if self.type == "id":
            return f"id ('{self.lexeme}')"
        return self.type


class LexicalError(Exception):
    """Error yang muncul ketika input mengandung karakter atau format token ilegal."""

    def __init__(self, message: str, char: str, position: int) -> None:
        super().__init__(message)
        self.message = message
        self.char = char
        self.position = position


@dataclass(frozen=True)
class Transition:
    """
    Satu aturan transisi PDA standar:
        δ(state, input_symbol, stack_top) -> (next_state, stack_push)

    Konvensi `stack_push`:
    - Simbol paling kiri (index 0) adalah puncak stack (TOP) yang baru.
    - Tuple kosong `()` merepresentasikan ε (hanya pop `stack_top`).
    """

    rule_id: str
    next_state: str
    stack_push: tuple[str, ...]
    description: str

    def format_push(self) -> str:
        """Format string stack_push sesuai notasi DESIGN.md (TOP di kiri)."""
        if not self.stack_push:
            return EPSILON
        return " ".join(self.stack_push)


# ==============================================================================
# Lexer Manual (Karakter demi Karakter — TANPA regex & TANPA eval)
# ==============================================================================

def _is_ascii_letter(ch: str) -> bool:
    return ("a" <= ch <= "z") or ("A" <= ch <= "Z")


def _is_digit(ch: str) -> bool:
    return "0" <= ch <= "9"


def _is_ident_start(ch: str) -> bool:
    return _is_ascii_letter(ch) or ch == "_"


def _is_ident_part(ch: str) -> bool:
    return _is_ascii_letter(ch) or _is_digit(ch) or ch == "_"


def _is_whitespace(ch: str) -> bool:
    return ch in (" ", "\t", "\n", "\r")


def tokenize(expr: str) -> list[Token]:
    """
    Memecah string ekspresi matematika menjadi daftar Token secara manual
    (karakter demi karakter, tanpa library `re` dan tanpa `eval()`).

    Aturan leksikal:
    - Identifier : diawali huruf/underscore, dilanjutkan huruf/digit/underscore (mis. a, x1, var_2) -> 'id'
    - Bilangan   : digit integer atau desimal valid (mis. 12, 3.5) -> 'id'
    - Operator   : +, -, *, /, ^
    - Kurung     : (, )
    - Whitespace : spasi, tab, newline dilewati sebagai pemisah token
    - Selain itu : memicu LexicalError dengan informasi karakter & posisi
    """
    if not isinstance(expr, str):
        raise TypeError("Input ekspresi harus berupa string (str).")

    tokens: list[Token] = []
    n = len(expr)
    i = 0

    while i < n:
        ch = expr[i]

        # 1. Lewati whitespace
        if _is_whitespace(ch):
            i += 1
            continue

        # 2. Identifier (huruf / underscore diikuti huruf / angka / underscore)
        if _is_ident_start(ch):
            start = i
            i += 1
            while i < n and _is_ident_part(expr[i]):
                i += 1
            lexeme = expr[start:i]
            tokens.append(Token(type="id", lexeme=lexeme, position=start))
            continue

        # 3. Bilangan integer atau desimal (mis. 12, 3.5)
        if _is_digit(ch):
            start = i
            while i < n and _is_digit(expr[i]):
                i += 1

            # Cek bagian desimal opsional
            if i < n and expr[i] == ".":
                dot_pos = i
                i += 1
                if i >= n or not _is_digit(expr[i]):
                    raise LexicalError(
                        message=(
                            f"Lexical Error pada posisi {dot_pos}: "
                            f"format bilangan desimal tidak valid ('{expr[start:i]}' harus diikuti digit)."
                        ),
                        char=".",
                        position=dot_pos,
                    )
                while i < n and _is_digit(expr[i]):
                    i += 1
                if i < n and expr[i] == ".":
                    raise LexicalError(
                        message=(
                            f"Lexical Error pada posisi {i}: "
                            f"format bilangan desimal tidak valid (lebih dari satu titik pada '{expr[start:i + 1]}')."
                        ),
                        char=".",
                        position=i,
                    )

            # Tolak huruf/underscore yang langsung menempel pada angka (mis. 12x)
            if i < n and _is_ident_start(expr[i]):
                bad_ch = expr[i]
                raise LexicalError(
                    message=(
                        f"Lexical Error pada posisi {i}: "
                        f"karakter '{bad_ch}' tidak boleh langsung mengikuti bilangan '{expr[start:i]}'."
                    ),
                    char=bad_ch,
                    position=i,
                )

            lexeme = expr[start:i]
            tokens.append(Token(type="id", lexeme=lexeme, position=start))
            continue

        # 4. Operator biner (+, -, *, /, ^)
        if ch in BINARY_OPERATORS:
            tokens.append(Token(type=ch, lexeme=ch, position=i))
            i += 1
            continue

        # 5. Tanda kurung (, )
        if ch in PARENTHESES:
            tokens.append(Token(type=ch, lexeme=ch, position=i))
            i += 1
            continue

        # 6. Titik berdiri sendiri di awal token (mis. '.5' atau '.')
        if ch == ".":
            raise LexicalError(
                message=(
                    f"Lexical Error pada posisi {i}: "
                    f"karakter ilegal '.' (bilangan desimal harus diawali digit, mis. 0.5)."
                ),
                char=ch,
                position=i,
            )

        # 7. Karakter ilegal lainnya (mis. @, $, ;, #, %, &)
        raise LexicalError(
            message=f"Lexical Error pada posisi {i}: karakter ilegal '{ch}' tidak termasuk dalam alfabet.",
            char=ch,
            position=i,
        )

    return tokens


# ==============================================================================
# Tabel Transisi Formal PDA (Sinkron 1-to-1 dengan DESIGN.md)
# ==============================================================================

TransitionKey = tuple[str, str, str]  # (current_state, input_symbol_or_epsilon, stack_top)


def build_infix_transitions() -> dict[TransitionKey, Transition]:
    """
    Membangun tabel transisi δ_in untuk PDA Infix (M_infix),
    sinkron 1-to-1 dengan Bagian 2.1 di `DESIGN.md` (Rule IN-01 s.d. IN-08).
    """
    table: dict[TransitionKey, Transition] = {
        # IN-01: δ(q0, id, Z0) -> (q1, Z0)
        ("q0", "id", Z0): Transition(
            rule_id="IN-01",
            next_state="q1",
            stack_push=(Z0,),
            description="Baca operand di luar kurung, pindah tunggu operator/akhir",
        ),
        # IN-02: δ(q0, id, P) -> (q1, P)
        ("q0", "id", "P"): Transition(
            rule_id="IN-02",
            next_state="q1",
            stack_push=("P",),
            description="Baca operand di dalam kurung, pindah tunggu operator/')'",
        ),
        # IN-03: δ(q0, (, Z0) -> (q0, P Z0)
        ("q0", "(", Z0): Transition(
            rule_id="IN-03",
            next_state="q0",
            stack_push=("P", Z0),
            description="Baca '(' terluar, push P di atas Z0",
        ),
        # IN-04: δ(q0, (, P) -> (q0, P P)
        ("q0", "(", "P"): Transition(
            rule_id="IN-04",
            next_state="q0",
            stack_push=("P", "P"),
            description="Baca '(' bersarang, push P di atas P",
        ),
        # IN-07: δ(q1, ), P) -> (q1, ε)
        ("q1", ")", "P"): Transition(
            rule_id="IN-07",
            next_state="q1",
            stack_push=(),
            description="Baca ')' yang cocok, pop P dari stack",
        ),
        # IN-08: δ(q1, ε, Z0) -> (q_acc, Z0)
        ("q1", EPSILON, Z0): Transition(
            rule_id="IN-08",
            next_state="q_acc",
            stack_push=(Z0,),
            description="Akhir input dengan stack Z0 (kurung seimbang), terima",
        ),
    }

    # IN-05 & IN-06: ekspansi eksplisit untuk tiap operator biner op ∈ {+, -, *, /, ^}
    for op in BINARY_OPERATORS:
        # IN-05: δ(q1, op, Z0) -> (q0, Z0)
        table[("q1", op, Z0)] = Transition(
            rule_id="IN-05",
            next_state="q0",
            stack_push=(Z0,),
            description=f"Baca operator '{op}' di luar kurung, kembali tunggu operand",
        )
        # IN-06: δ(q1, op, P) -> (q0, P)
        table[("q1", op, "P")] = Transition(
            rule_id="IN-06",
            next_state="q0",
            stack_push=("P",),
            description=f"Baca operator '{op}' di dalam kurung, kembali tunggu operand",
        )

    return table


def build_postfix_transitions() -> dict[TransitionKey, Transition]:
    """
    Membangun tabel transisi δ_post untuk PDA Postfix (M_postfix),
    sinkron 1-to-1 dengan Bagian 2.2 di `DESIGN.md` (Rule PO-01 s.d. PO-06).
    """
    table: dict[TransitionKey, Transition] = {
        # PO-01: δ(q0, id, Z0) -> (q0, E Z0)
        ("q0", "id", Z0): Transition(
            rule_id="PO-01",
            next_state="q0",
            stack_push=("E", Z0),
            description="Baca operand pertama, push E di atas Z0",
        ),
        # PO-02: δ(q0, id, E) -> (q0, E E)
        ("q0", "id", "E"): Transition(
            rule_id="PO-02",
            next_state="q0",
            stack_push=("E", "E"),
            description="Baca operand tambahan, push E di atas E",
        ),
        # PO-04: δ(q_pop, ε, E) -> (q0, E)
        ("q_pop", EPSILON, "E"): Transition(
            rule_id="PO-04",
            next_state="q0",
            stack_push=("E",),
            description="Helper cek operand ke-2: pop E ke-2 & push hasil E (net -1 E)",
        ),
        # PO-05: δ(q0, ε, E) -> (q_check, ε)
        ("q0", EPSILON, "E"): Transition(
            rule_id="PO-05",
            next_state="q_check",
            stack_push=(),
            description="Akhir input: pop 1 E, masuk helper q_check validasi tepat 1 operand",
        ),
        # PO-06: δ(q_check, ε, Z0) -> (q_acc, Z0)
        ("q_check", EPSILON, Z0): Transition(
            rule_id="PO-06",
            next_state="q_acc",
            stack_push=(Z0,),
            description="Helper q_check mendapati Z0 (tepat 1 operand tersisa), terima",
        ),
    }

    # PO-03: ekspansi eksplisit untuk tiap operator biner op ∈ {+, -, *, /, ^}
    for op in BINARY_OPERATORS:
        # PO-03: δ(q0, op, E) -> (q_pop, ε)
        table[("q0", op, "E")] = Transition(
            rule_id="PO-03",
            next_state="q_pop",
            stack_push=(),
            description=f"Baca operator '{op}': pop operand ke-1 (E), masuk helper q_pop",
        )

    return table


INFIX_TRANSITIONS: dict[TransitionKey, Transition] = build_infix_transitions()
POSTFIX_TRANSITIONS: dict[TransitionKey, Transition] = build_postfix_transitions()


# ==============================================================================
# Engine Pushdown Automaton (PDA) Deterministik Berbasis Stack Nyata
# ==============================================================================

def _format_stack(stack: list[str]) -> str:
    """
    Memformat isi stack dari puncak (TOP) di kiri ke dasar (Z0) di kanan,
    konsisten dengan konvensi konfigurasi (q, w, α) di DESIGN.md.
    """
    if not stack:
        return EPSILON
    return " ".join(reversed(stack))


def _format_rule(state: str, input_sym: str, stack_top: str, tr: Transition) -> str:
    """Memformat teks aturan transisi lengkap untuk kolom `transition_rule` pada trace."""
    return (
        f"{tr.rule_id}: δ({state}, {input_sym}, {stack_top}) "
        f"→ ({tr.next_state}, {tr.format_push()})"
    )


class PushdownAutomaton:
    """
    Mesin Pushdown Automaton (PDA) formal 7-tuple (Q, Σ, Γ, δ, q0, Z0, F)
    yang mengeksekusi tabel transisi secara deterministik dengan stack nyata.
    """

    def __init__(
        self,
        notation: str,
        states: frozenset[str],
        input_alphabet: frozenset[str],
        stack_alphabet: frozenset[str],
        transitions: dict[TransitionKey, Transition],
        start_state: str,
        start_stack_symbol: str,
        accept_states: frozenset[str],
        helper_epsilon_states: frozenset[str] = frozenset(),
    ) -> None:
        self.notation = notation
        self.states = states
        self.input_alphabet = input_alphabet
        self.stack_alphabet = stack_alphabet
        self.transitions = transitions
        self.start_state = start_state
        self.start_stack_symbol = start_stack_symbol
        self.accept_states = accept_states
        self.helper_epsilon_states = helper_epsilon_states

    def _apply_transition(self, stack: list[str], tr: Transition) -> None:
        """
        Menerapkan operasi stack standar PDA:
        1. Pop tepat 1 simbol puncak stack (stack[-1]).
        2. Push simbol-simbol pada `tr.stack_push` sehingga index 0 menjadi puncak baru.
        """
        stack.pop()
        for sym in reversed(tr.stack_push):
            stack.append(sym)

    def _explain_rejection(
        self,
        state: str,
        token_sym: str,
        token_display: str,
        stack_top: str,
        at_eof: bool,
        tokens_empty: bool,
    ) -> str:
        """Menghasilkan alasan penolakan yang spesifik dan mudah dipahami."""
        if tokens_empty and at_eof:
            return (
                f"Ekspresi kosong ditolak: tidak ada transisi dari state {state} "
                f"pada akhir input dengan puncak stack {stack_top}."
            )

        if self.notation == "Infix":
            if at_eof:
                if state == "q0":
                    return (
                        f"Ekspresi Infix tidak lengkap di akhir input (state {state}, stack top {stack_top}): "
                        f"masih mengharapkan operand setelah operator atau kurung buka."
                    )
                if state == "q1" and stack_top == "P":
                    return (
                        f"Kurung buka '(' tidak ditutup: akhir input tercapai di state {state} "
                        f"dengan puncak stack masih 'P' (diharapkan '{Z0}')."
                    )
            else:
                if state == "q0" and token_sym == ")":
                    return (
                        f"Token ')' tidak valid di state {state} (stack top {stack_top}): "
                        f"kurung kosong '()' atau tidak ada operand sebelum ')'."
                    )
                if state == "q0" and token_sym in BINARY_OPERATORS:
                    return (
                        f"Operator '{token_sym}' tidak valid di state {state} (stack top {stack_top}): "
                        f"diharapkan operand atau '(' (operator berurutan/unary tidak diizinkan)."
                    )
                if state == "q1" and token_sym == "id":
                    return (
                        f"Operand {token_display} tidak valid di state {state} (stack top {stack_top}): "
                        f"diharapkan operator biner atau ')' (dua operand berurutan tanpa operator)."
                    )
                if state == "q1" and token_sym == "(":
                    return (
                        f"Kurung buka '(' tidak valid di state {state} (stack top {stack_top}): "
                        f"diharapkan operator biner sebelum '(' (perkalian implisit tidak diizinkan)."
                    )
                if state == "q1" and token_sym == ")" and stack_top == Z0:
                    return (
                        f"Kurung tutup ')' berlebih di state {state}: puncak stack '{Z0}' "
                        f"(tidak ada kurung buka '(' yang cocok)."
                    )

        if self.notation == "Postfix":
            if not at_eof and token_sym in PARENTHESES:
                return (
                    f"Tanda kurung '{token_sym}' ditolak pada notasi Postfix "
                    f"(tidak ada transisi δ({state}, '{token_sym}', {stack_top}))."
                )
            if state == "q0" and token_sym in BINARY_OPERATORS and stack_top == Z0:
                return (
                    f"Operator biner '{token_sym}' kekurangan operand di state {state}: "
                    f"stack masih '{Z0}' (0 operand tersedia, butuh 2)."
                )
            if state == "q_pop" and stack_top == Z0:
                return (
                    f"Operator biner kekurangan operand ke-2 di helper state {state}: "
                    f"setelah pop operand ke-1, puncak stack adalah '{Z0}' (hanya tersedia 1 operand)."
                )
            if state == "q_check" and stack_top == "E":
                return (
                    f"Operand berlebih di akhir input (helper state {state}): "
                    f"setelah pop 1 'E', puncak stack masih 'E' (diharapkan tepat 1 operand di atas '{Z0}')."
                )

        return (
            f"Tidak ada transisi terdefinisi untuk δ({state}, {token_display}, {stack_top})."
        )

    def run(self, expr: str) -> dict[str, Any]:
        """
        Menjalankan pipeline lengkap:
            expr -> tokenize() -> eksekusi PDA -> hasil ACCEPTED/REJECTED + tabel trace
        """
        # Tahap 1: Lexer manual
        try:
            tokens = tokenize(expr)
        except LexicalError as err:
            return {
                "expression": expr,
                "notation": self.notation,
                "status": "REJECTED",
                "accepted": False,
                "reason": err.message,
                "tokens": [],
                "trace": [],
            }

        # Tahap 2: Inisialisasi mesin PDA
        state = self.start_state
        stack: list[str] = [self.start_stack_symbol]
        trace: list[dict[str, Any]] = []
        step = 0

        # Tahap 3: Konsumsi seluruh token input
        for tok in tokens:
            stack_before = _format_stack(stack)
            stack_top = stack[-1]
            key = (state, tok.type, stack_top)
            tr = self.transitions.get(key)

            step += 1
            if tr is None:
                reason = self._explain_rejection(
                    state=state,
                    token_sym=tok.type,
                    token_display=tok.display(),
                    stack_top=stack_top,
                    at_eof=False,
                    tokens_empty=False,
                )
                trace.append(
                    {
                        "step": step,
                        "state_before": state,
                        "token": tok.display(),
                        "stack_before": stack_before,
                        "transition_rule": "NONE (REJECT)",
                        "state_after": "REJECTED",
                        "stack_after": stack_before,
                    }
                )
                return {
                    "expression": expr,
                    "notation": self.notation,
                    "status": "REJECTED",
                    "accepted": False,
                    "reason": reason,
                    "tokens": tokens,
                    "trace": trace,
                }

            state_before = state
            self._apply_transition(stack, tr)
            state = tr.next_state
            trace.append(
                {
                    "step": step,
                    "state_before": state_before,
                    "token": tok.display(),
                    "stack_before": stack_before,
                    "transition_rule": _format_rule(state_before, tok.type, stack_top, tr),
                    "state_after": state,
                    "stack_after": _format_stack(stack),
                }
            )

            # Segera jalankan helper ε-transisi (mis. q_pop pada PDA Postfix)
            while state in self.helper_epsilon_states:
                h_stack_before = _format_stack(stack)
                h_stack_top = stack[-1]
                h_key = (state, EPSILON, h_stack_top)
                h_tr = self.transitions.get(h_key)

                step += 1
                if h_tr is None:
                    reason = self._explain_rejection(
                        state=state,
                        token_sym=EPSILON,
                        token_display=EPSILON,
                        stack_top=h_stack_top,
                        at_eof=False,
                        tokens_empty=False,
                    )
                    trace.append(
                        {
                            "step": step,
                            "state_before": state,
                            "token": EPSILON,
                            "stack_before": h_stack_before,
                            "transition_rule": "NONE (REJECT)",
                            "state_after": "REJECTED",
                            "stack_after": h_stack_before,
                        }
                    )
                    return {
                        "expression": expr,
                        "notation": self.notation,
                        "status": "REJECTED",
                        "accepted": False,
                        "reason": reason,
                        "tokens": tokens,
                        "trace": trace,
                    }

                h_state_before = state
                self._apply_transition(stack, h_tr)
                state = h_tr.next_state
                trace.append(
                    {
                        "step": step,
                        "state_before": h_state_before,
                        "token": EPSILON,
                        "stack_before": h_stack_before,
                        "transition_rule": _format_rule(h_state_before, EPSILON, h_stack_top, h_tr),
                        "state_after": state,
                        "stack_after": _format_stack(stack),
                    }
                )

        # Tahap 4: Akhir input (EOF) — eksekusi transisi ε menuju accept state
        while state not in self.accept_states:
            eof_stack_before = _format_stack(stack)
            eof_stack_top = stack[-1]
            eof_key = (state, EPSILON, eof_stack_top)
            eof_tr = self.transitions.get(eof_key)

            step += 1
            if eof_tr is None:
                reason = self._explain_rejection(
                    state=state,
                    token_sym=EPSILON,
                    token_display=f"{EPSILON} (EOF)",
                    stack_top=eof_stack_top,
                    at_eof=True,
                    tokens_empty=(len(tokens) == 0),
                )
                trace.append(
                    {
                        "step": step,
                        "state_before": state,
                        "token": f"{EPSILON} (EOF)",
                        "stack_before": eof_stack_before,
                        "transition_rule": "NONE (REJECT)",
                        "state_after": "REJECTED",
                        "stack_after": eof_stack_before,
                    }
                )
                return {
                    "expression": expr,
                    "notation": self.notation,
                    "status": "REJECTED",
                    "accepted": False,
                    "reason": reason,
                    "tokens": tokens,
                    "trace": trace,
                }

            eof_state_before = state
            self._apply_transition(stack, eof_tr)
            state = eof_tr.next_state
            trace.append(
                {
                    "step": step,
                    "state_before": eof_state_before,
                    "token": f"{EPSILON} (EOF)",
                    "stack_before": eof_stack_before,
                    "transition_rule": _format_rule(eof_state_before, EPSILON, eof_stack_top, eof_tr),
                    "state_after": state,
                    "stack_after": _format_stack(stack),
                }
            )

        # Seluruh input habis dan berada di state penerima F
        return {
            "expression": expr,
            "notation": self.notation,
            "status": "ACCEPTED",
            "accepted": True,
            "reason": None,
            "tokens": tokens,
            "trace": trace,
        }


# ==============================================================================
# Instansiasi PDA Infix & PDA Postfix (sesuai 7-tuple pada DESIGN.md)
# ==============================================================================

INFIX_PDA = PushdownAutomaton(
    notation="Infix",
    states=frozenset({"q0", "q1", "q_acc"}),
    input_alphabet=TERMINAL_ALPHABET,
    stack_alphabet=frozenset({Z0, "P"}),
    transitions=INFIX_TRANSITIONS,
    start_state="q0",
    start_stack_symbol=Z0,
    accept_states=frozenset({"q_acc"}),
    helper_epsilon_states=frozenset(),
)

POSTFIX_PDA = PushdownAutomaton(
    notation="Postfix",
    states=frozenset({"q0", "q_pop", "q_check", "q_acc"}),
    input_alphabet=TERMINAL_ALPHABET,
    stack_alphabet=frozenset({Z0, "E"}),
    transitions=POSTFIX_TRANSITIONS,
    start_state="q0",
    start_stack_symbol=Z0,
    accept_states=frozenset({"q_acc"}),
    helper_epsilon_states=frozenset({"q_pop"}),
)


# ==============================================================================
# API Publik
# ==============================================================================

def validate_infix(expr: str) -> dict[str, Any]:
    """Memvalidasi ekspresi matematika terhadap PDA Infix (M_infix)."""
    return INFIX_PDA.run(expr)


def validate_postfix(expr: str) -> dict[str, Any]:
    """Memvalidasi ekspresi matematika terhadap PDA Postfix (M_postfix)."""
    return POSTFIX_PDA.run(expr)


def validate_both(expr: str) -> dict[str, Any]:
    """Memvalidasi ekspresi matematika terhadap kedua PDA (Infix & Postfix) sekaligus."""
    return {
        "expression": expr,
        "infix": validate_infix(expr),
        "postfix": validate_postfix(expr),
    }


def format_trace_table(trace: list[dict[str, Any]]) -> str:
    """Memformat list trace menjadi tabel teks rapi untuk tampilan terminal/CLI."""
    if not trace:
        return "(Tidak ada langkah transisi PDA — input ditolak pada tahap Lexer.)"

    headers = [
        ("step", "Step"),
        ("state_before", "State Before"),
        ("token", "Token"),
        ("stack_before", "Stack Before"),
        ("transition_rule", "Transition Rule"),
        ("state_after", "State After"),
        ("stack_after", "Stack After"),
    ]

    widths = []
    for key, label in headers:
        max_cell = max(len(str(row[key])) for row in trace)
        widths.append(max(len(label), max_cell))

    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    header_row = "| " + " | ".join(label.ljust(w) for (_, label), w in zip(headers, widths)) + " |"

    lines = [sep, header_row, sep]
    for row in trace:
        line = "| " + " | ".join(str(row[key]).ljust(w) for (key, _), w in zip(headers, widths)) + " |"
        lines.append(line)
    lines.append(sep)
    return "\n".join(lines)


if __name__ == "__main__":
    sample_expressions = [
        "(a + b) * c",
        "a b + c *",
        "a + * b",
    ]
    for sample in sample_expressions:
        res = validate_both(sample)
        print(f"=== Ekspresi: {sample!r} ===")
        for mode in ("infix", "postfix"):
            r = res[mode]
            print(f"[{r['notation']}] Status: {r['status']}")
            if r["reason"]:
                print(f"  Alasan: {r['reason']}")
            print(format_trace_table(r["trace"]))
            print()
