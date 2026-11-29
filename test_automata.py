"""
test_automata.py
================
Unit test komprehensif untuk `automata.py` (Lexer Manual + PDA Infix & Postfix).

Cakupan pengujian:
1. Lexer manual: identifier, bilangan integer/desimal, operator, kurung, whitespace,
   karakter ilegal, format angka invalid, serta verifikasi bebas `re` & bebas `eval`.
2. Sinkronisasi 1-to-1 tabel transisi dan 7-tuple terhadap `DESIGN.md`.
3. Kasus valid, invalid, dan edge cases PDA Infix.
4. Kasus valid, invalid, dan edge cases PDA Postfix (termasuk verifikasi helper state).
5. Pengujian perbandingan lintas notasi melalui `validate_both()`.
"""

import ast
import pathlib
import unittest

import automata
from automata import (
    INFIX_PDA,
    INFIX_TRANSITIONS,
    POSTFIX_PDA,
    POSTFIX_TRANSITIONS,
    LexicalError,
    Token,
    format_trace_table,
    tokenize,
    validate_both,
    validate_infix,
    validate_postfix,
)

TRACE_REQUIRED_KEYS = {
    "step",
    "state_before",
    "token",
    "stack_before",
    "transition_rule",
    "state_after",
    "stack_after",
}


class TestDesignConstraintsAndSync(unittest.TestCase):
    """Memastikan kode bebas regex/eval dan sinkron 1-to-1 dengan DESIGN.md."""

    def test_no_regex_and_no_eval_in_automata_source(self) -> None:
        source_path = pathlib.Path(automata.__file__)
        tree = ast.parse(source_path.read_text(encoding="utf-8"))

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertNotEqual(alias.name, "re", "Library `re` dilarang digunakan.")
            elif isinstance(node, ast.ImportFrom):
                self.assertNotEqual(node.module, "re", "Library `re` dilarang digunakan.")
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                self.assertNotIn(
                    node.func.id,
                    {"eval", "exec"},
                    f"Fungsi `{node.func.id}()` dilarang digunakan.",
                )

    def test_infix_pda_7_tuple_and_transition_count(self) -> None:
        self.assertEqual(INFIX_PDA.states, frozenset({"q0", "q1", "q_acc"}))
        self.assertEqual(INFIX_PDA.stack_alphabet, frozenset({"Z0", "P"}))
        self.assertEqual(INFIX_PDA.start_state, "q0")
        self.assertEqual(INFIX_PDA.start_stack_symbol, "Z0")
        self.assertEqual(INFIX_PDA.accept_states, frozenset({"q_acc"}))
        # IN-01..IN-08 dengan ekspansi 5 operator untuk IN-05 & IN-06 => 16 entri
        self.assertEqual(len(INFIX_TRANSITIONS), 16)

    def test_postfix_pda_7_tuple_and_transition_count(self) -> None:
        self.assertEqual(POSTFIX_PDA.states, frozenset({"q0", "q_pop", "q_check", "q_acc"}))
        self.assertEqual(POSTFIX_PDA.stack_alphabet, frozenset({"Z0", "E"}))
        self.assertEqual(POSTFIX_PDA.start_state, "q0")
        self.assertEqual(POSTFIX_PDA.start_stack_symbol, "Z0")
        self.assertEqual(POSTFIX_PDA.accept_states, frozenset({"q_acc"}))
        # PO-01..PO-06 dengan ekspansi 5 operator untuk PO-03 => 10 entri
        self.assertEqual(len(POSTFIX_TRANSITIONS), 10)


class TestManualLexer(unittest.TestCase):
    """Pengujian Lexer manual karakter demi karakter."""

    def test_tokenize_identifiers_numbers_operators_and_parens(self) -> None:
        tokens = tokenize("(a + x1) * 12 / 3.5 ^ var_2 - 0.75")
        expected = [
            ("(", "("),
            ("id", "a"),
            ("+", "+"),
            ("id", "x1"),
            (")", ")"),
            ("*", "*"),
            ("id", "12"),
            ("/", "/"),
            ("id", "3.5"),
            ("^", "^"),
            ("id", "var_2"),
            ("-", "-"),
            ("id", "0.75"),
        ]
        self.assertEqual([(t.type, t.lexeme) for t in tokens], expected)

    def test_tokenize_without_spaces_and_with_extra_whitespace(self) -> None:
        self.assertEqual(
            [(t.type, t.lexeme) for t in tokenize("a+b*c")],
            [("id", "a"), ("+", "+"), ("id", "b"), ("*", "*"), ("id", "c")],
        )
        self.assertEqual(
            [(t.type, t.lexeme) for t in tokenize("  \t a \n +   b \r\n ")],
            [("id", "a"), ("+", "+"), ("id", "b")],
        )

    def test_tokenize_empty_and_whitespace_only(self) -> None:
        self.assertEqual(tokenize(""), [])
        self.assertEqual(tokenize("   \t\n  "), [])

    def test_tokenize_illegal_characters(self) -> None:
        for bad_expr, bad_char in [
            ("a @ b", "@"),
            ("a $ b", "$"),
            ("a + b;", ";"),
            ("a % b", "%"),
            ("a # b", "#"),
        ]:
            with self.subTest(expr=bad_expr):
                with self.assertRaises(LexicalError) as ctx:
                    tokenize(bad_expr)
                self.assertEqual(ctx.exception.char, bad_char)
                self.assertIn(bad_char, ctx.exception.message)

    def test_tokenize_invalid_number_formats(self) -> None:
        for bad_expr in ["3.", ".5", "3..5", "3.5.2", "12a", "3.5x"]:
            with self.subTest(expr=bad_expr):
                with self.assertRaises(LexicalError):
                    tokenize(bad_expr)

    def test_token_display_preserves_lexeme(self) -> None:
        tok = Token(type="id", lexeme="x1", position=0)
        self.assertEqual(tok.display(), "id ('x1')")


class TestInfixPDA(unittest.TestCase):
    """Pengujian kasus valid, invalid, dan edge cases untuk PDA Infix."""

    def assertTraceValid(self, trace: list[dict]) -> None:
        self.assertTrue(len(trace) > 0, "Trace PDA tidak boleh kosong untuk input ter-tokenisasi.")
        for idx, row in enumerate(trace, start=1):
            self.assertEqual(set(row.keys()), TRACE_REQUIRED_KEYS)
            self.assertEqual(row["step"], idx)

    def test_valid_infix_expressions(self) -> None:
        valid_cases = [
            "a",
            "42",
            "3.5",
            "a + b",
            "a+b",
            "(a)",
            "(a + b) * c",
            "((a + b))",
            "(((a + b) * (c - d)) / e ^ 2)",
            "x1 + 12 - 3.5 * y2 / z ^ 4",
            "  ( ( x1 ^ 2 ) + ( 3.5 * y ) )  ",
        ]
        for expr in valid_cases:
            with self.subTest(expr=expr):
                res = validate_infix(expr)
                self.assertEqual(res["status"], "ACCEPTED")
                self.assertTrue(res["accepted"])
                self.assertIsNone(res["reason"])
                self.assertTraceValid(res["trace"])
                self.assertEqual(res["trace"][-1]["state_after"], "q_acc")
                self.assertEqual(res["trace"][-1]["stack_after"], "Z0")

    def test_invalid_infix_expressions(self) -> None:
        invalid_cases = [
            ("()", "kurung kosong"),
            ("(a + b", "kurung buka tidak ditutup"),
            ("((a + b)", "kurung bersarang tidak seimbang"),
            ("a + b)", "kurung tutup berlebih"),
            ("(a + b))", "kurung tutup berlebih"),
            ("a + * b", "operator berurutan"),
            ("a +", "operator di akhir"),
            ("+ a", "operator di awal"),
            ("-a", "operator unary ditolak"),
            ("(a + )", "operator sebelum kurung tutup"),
            ("a (b + c)", "perkalian implisit ditolak"),
            ("(a)(b)", "dua kurung tanpa operator"),
            ("a b +", "notasi postfix ditolak di infix"),
            ("", "string kosong"),
            ("   ", "whitespace saja"),
        ]
        for expr, desc in invalid_cases:
            with self.subTest(expr=expr, desc=desc):
                res = validate_infix(expr)
                self.assertEqual(res["status"], "REJECTED")
                self.assertFalse(res["accepted"])
                self.assertIsNotNone(res["reason"])
                self.assertTraceValid(res["trace"])
                self.assertEqual(res["trace"][-1]["state_after"], "REJECTED")

    def test_infix_illegal_character_rejected_at_lexer(self) -> None:
        for expr in ["a @ b", "a $ b", "a + b;"]:
            with self.subTest(expr=expr):
                res = validate_infix(expr)
                self.assertEqual(res["status"], "REJECTED")
                self.assertFalse(res["accepted"])
                self.assertIn("Lexical Error", res["reason"])
                self.assertEqual(res["trace"], [])


class TestPostfixPDA(unittest.TestCase):
    """Pengujian kasus valid, invalid, dan edge cases untuk PDA Postfix."""

    def assertTraceValid(self, trace: list[dict]) -> None:
        self.assertTrue(len(trace) > 0, "Trace PDA tidak boleh kosong untuk input ter-tokenisasi.")
        for idx, row in enumerate(trace, start=1):
            self.assertEqual(set(row.keys()), TRACE_REQUIRED_KEYS)
            self.assertEqual(row["step"], idx)

    def test_valid_postfix_expressions(self) -> None:
        valid_cases = [
            "a",
            "12",
            "3.5",
            "a b +",
            "a b + c *",
            "a b c * +",
            "a b + c d - /",
            "x1 2 ^ 3.5 +",
            "a b c d + * -",
            "10 2 / 3 4 * + 5 ^",
        ]
        for expr in valid_cases:
            with self.subTest(expr=expr):
                res = validate_postfix(expr)
                self.assertEqual(res["status"], "ACCEPTED")
                self.assertTrue(res["accepted"])
                self.assertIsNone(res["reason"])
                self.assertTraceValid(res["trace"])
                self.assertEqual(res["trace"][-1]["state_after"], "q_acc")
                self.assertEqual(res["trace"][-1]["stack_after"], "Z0")

    def test_postfix_uses_helper_states_in_trace(self) -> None:
        res = validate_postfix("a b +")
        self.assertEqual(res["status"], "ACCEPTED")
        visited_states = {row["state_after"] for row in res["trace"]}
        self.assertIn("q_pop", visited_states)
        self.assertIn("q_check", visited_states)
        self.assertIn("q_acc", visited_states)

    def test_invalid_postfix_expressions(self) -> None:
        invalid_cases = [
            ("a + b", "notasi infix ditolak di postfix"),
            ("a b", "operand berlebih (2 operand)"),
            ("a b c +", "operand berlebih (tersisa 2)"),
            ("a +", "operand kurang (hanya 1 operand)"),
            ("+", "0 operand sebelum operator"),
            ("a b + +", "operator berlebih"),
            ("(a b +)", "tanda kurung ditolak di postfix"),
            ("a b ) +", "kurung tutup ditolak di postfix"),
            ("", "string kosong"),
            ("   ", "whitespace saja"),
        ]
        for expr, desc in invalid_cases:
            with self.subTest(expr=expr, desc=desc):
                res = validate_postfix(expr)
                self.assertEqual(res["status"], "REJECTED")
                self.assertFalse(res["accepted"])
                self.assertIsNotNone(res["reason"])
                self.assertTraceValid(res["trace"])
                self.assertEqual(res["trace"][-1]["state_after"], "REJECTED")

    def test_postfix_illegal_character_rejected_at_lexer(self) -> None:
        for expr in ["a b @", "a b $", "a b ;"]:
            with self.subTest(expr=expr):
                res = validate_postfix(expr)
                self.assertEqual(res["status"], "REJECTED")
                self.assertFalse(res["accepted"])
                self.assertIn("Lexical Error", res["reason"])
                self.assertEqual(res["trace"], [])


class TestCrossNotationComparison(unittest.TestCase):
    """Pengujian perbandingan lintas notasi menggunakan validate_both()."""

    def test_validate_both_cross_notation_matrix(self) -> None:
        matrix = [
            # (expression, expected_infix, expected_postfix)
            ("a + b", "ACCEPTED", "REJECTED"),
            ("(a + b) * c", "ACCEPTED", "REJECTED"),
            ("((a + b))", "ACCEPTED", "REJECTED"),
            ("a b +", "REJECTED", "ACCEPTED"),
            ("a b + c *", "REJECTED", "ACCEPTED"),
            ("a", "ACCEPTED", "ACCEPTED"),
            ("3.5", "ACCEPTED", "ACCEPTED"),
            ("()", "REJECTED", "REJECTED"),
            ("(a + b", "REJECTED", "REJECTED"),
            ("a + * b", "REJECTED", "REJECTED"),
            ("a b", "REJECTED", "REJECTED"),
            ("a +", "REJECTED", "REJECTED"),
            ("(a b +)", "REJECTED", "REJECTED"),
            ("", "REJECTED", "REJECTED"),
            ("a @ b", "REJECTED", "REJECTED"),
        ]
        for expr, exp_in, exp_post in matrix:
            with self.subTest(expr=expr):
                res = validate_both(expr)
                self.assertEqual(res["expression"], expr)
                self.assertEqual(res["infix"]["status"], exp_in)
                self.assertEqual(res["postfix"]["status"], exp_post)

    def test_format_trace_table_helper(self) -> None:
        res = validate_infix("a + b")
        table_str = format_trace_table(res["trace"])
        self.assertIn("IN-01", table_str)
        self.assertIn("IN-05", table_str)
        self.assertIn("IN-08", table_str)
        self.assertIn("q_acc", table_str)

        lex_err_res = validate_infix("a @ b")
        self.assertIn("Lexer", format_trace_table(lex_err_res["trace"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
