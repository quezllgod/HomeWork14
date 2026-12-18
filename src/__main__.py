"""Преобразование конфигурации в TOML."""

import argparse
import sys
from pathlib import Path

import tomli_w

from .evaluator import translate
from .parser import parse


def main():
    """Прочитать файл и вывести документ либо диагностику."""
    parser = argparse.ArgumentParser(allow_abbrev=False,
                                     description="Конвертер в TOML")
    parser.add_argument("-i", "--input", type=Path, required=True,
                        help="путь к конфигурации UTF-8")
    args = parser.parse_args()
    try:
        source = args.input.read_text(encoding="utf-8-sig")
        document = translate(parse(source))
        sys.stdout.write(tomli_w.dumps(document))
    except (OSError, ValueError, OverflowError, RecursionError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
