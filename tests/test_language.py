"""Проверки языка и командной строки."""

import subprocess
import sys
import tomllib
import unittest

from src.evaluator import translate
from src.parser import parse


def convert(text):
    """Получить результат разбора и вычисления."""
    return translate(parse(text))


def run_cli(*args):
    """Запустить программу в отдельном процессе."""
    return subprocess.run(
        [sys.executable, "-m", "src", *args],
        capture_output=True, text=True, check=False,
    )


class LanguageTests(unittest.TestCase):
    """Проверить синтаксис, семантику и форматы обмена."""

    def test_dictionary(self):
        source = """// начало
        data: { A: 0B11; a: { empty: {}; }; }
        { nested: { copy: ?(data); }; } // конец"""
        expected = {"A": 3, "a": {"empty": {}}}
        self.assertEqual(convert(source), {"nested": {"copy": expected}})

    def test_arithmetic(self):
        source = """n: 0b101
        k: ?(n + 1)
        { x: ?(k - 2 * 3 + 9 / 2);
          y: ?(mod(sqrt((n - 1) * 4), ?(0b11)));
          z: ?(9 - 3 - 1); }"""
        self.assertEqual(convert(source), {"x": 4.5, "y": 1.0, "z": 5})

    def test_comments(self):
        source = "{<!-- ;\n } --> x: ?(0B1 // число\n + 1); }"
        self.assertEqual(convert(source), {"x": 2})

    def test_invalid_syntax(self):
        for text in ("", "{a: 1;}", "{x:0b2;}", "{x:0b1}", "{aA_:{};}",
                     "{x:?(1+);}", "<!-- {}", "{a: {b:0b1;};"):
            with self.subTest(text=text):
                with self.assertRaisesRegex(ValueError, "столбец"):
                    convert(text)

    def test_invalid_values(self):
        for expr in ("1/0", "mod(2,0)", "sqrt(1-2)", "missing", "d+1"):
            with self.subTest(expr=expr):
                with self.assertRaises(ValueError):
                    convert("d:{} {x:?(" + expr + ");}")

    def test_duplicates(self):
        for text in ("a:{} a:{} {}", "{a:{}; a:{};}"):
            with self.assertRaisesRegex(ValueError, "повтор"):
                convert(text)

    def test_audio(self):
        result = run_cli("-i", "examples/audio.conf")
        self.assertEqual(result.returncode, 0, result.stderr)
        audio = {"frequency": 48000, "channels": 2, "buffer": 480.0}
        self.assertEqual(tomllib.loads(result.stdout), {"audio": audio})

    def test_garden(self):
        result = run_cli("--input", "examples/garden.conf")
        self.assertEqual(result.returncode, 0, result.stderr)
        seeds = {"spare": 3, "required": 33}
        expected = {"beds": 16.0, "seeds": seeds}
        self.assertEqual(tomllib.loads(result.stdout), expected)

    def test_cli_errors(self):
        for args in ([], ["-i", "absent.conf"], ["-i", "run.sh"]):
            result = run_cli(*args)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
            self.assertTrue(result.stderr)

    def test_function_comments(self):
        source = """sqrt: 0b100
        {x: ?(sqrt <!-- корень --> (sqrt));
         y: ?(mod // остаток
         (sqrt, 3));}"""
        self.assertEqual(convert(source), {"x": 2.0, "y": 1})

    def test_nested_constants(self):
        source = """n: 0B11
        d: {inside: {x: ?(n + 1);};}
        {a: ?(d); b: ?(d);}"""
        item = {"inside": {"x": 4}}
        self.assertEqual(convert(source), {"a": item, "b": item})

    def test_invalid_calls(self):
        for expr in ("mod(2)", "sqrt(1,2)", "max(1,2)", "1 +", "0b102"):
            with self.subTest(expr=expr):
                with self.assertRaisesRegex(ValueError, "синтаксиса"):
                    convert("{x:?(" + expr + ");}")

    def test_empty_document_table(self):
        self.assertEqual(convert("<!-- пустой словарь --> {}"), {})

    def test_position(self):
        result = run_cli("-i", "run.sh")
        self.assertIn("строка 1, столбец 1", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_required_key(self):
        for args in (["examples/audio.conf"], ["--in", "examples/audio.conf"]):
            result = run_cli(*args)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
