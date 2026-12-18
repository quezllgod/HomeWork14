"""Разбор файла по грамматике учебного языка."""

from lark import Lark, UnexpectedInput

PARSER = Lark.open("language.lark", rel_to=__file__, parser="lalr")


def parse(source):
    """Построить дерево или указать место синтаксической ошибки."""
    try:
        return PARSER.parse(source)
    except UnexpectedInput as error:
        position = f"строка {error.line}, столбец {error.column}"
        context = error.get_context(source)
        raise ValueError(f"Ошибка синтаксиса, {position}\n{context}") from error
