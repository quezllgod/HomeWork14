"""Вычисление значений в порядке объявления констант."""

import math
import operator

OPERATIONS = {
    "add": operator.add,
    "sub": operator.sub,
    "mul": operator.mul,
    "div": operator.truediv,
    "root": math.sqrt,
    "remainder": operator.mod,
}


def collect(entries, constants=None):
    """Собрать объявления или поля с проверкой уникальности имён."""
    result = {}
    scope = result if constants is None else constants
    for entry in entries:
        name, value = entry.children
        if name in result:
            raise ValueError(f"Строка {name.line}: повтор имени {name}")
        result[str(name)] = evaluate(value, scope)
    return result


def calculate(operation, args):
    """Выполнить операцию над числами и проверить результат."""
    if any(isinstance(arg, dict) for arg in args):
        raise ValueError("Операция над словарём")
    try:
        result = OPERATIONS[operation](*args)
    except ZeroDivisionError as error:
        raise ValueError("Деление на ноль") from error
    except ValueError as error:
        raise ValueError("Корень из отрицательного числа") from error
    if isinstance(result, float) and not math.isfinite(result):
        raise ValueError("Переполнение")
    return result


def evaluate(node, constants):
    """Вычислить узел дерева с учётом ранее заданных констант."""
    kind = node.data
    first = node.children[0] if node.children else None
    if kind == "dictionary":
        return collect(node.children, constants)
    if kind == "binary":
        return int(first, 2)
    if kind == "integer":
        return int(first)
    if kind == "reference":
        if first not in constants:
            raise ValueError(f"Строка {first.line}: неизвестное имя {first}")
        return constants[first]
    if kind == "calculation":
        return evaluate(first, constants)
    return calculate(kind, [evaluate(arg, constants) for arg in node.children])


def translate(tree):
    """Вернуть корневой словарь без служебных объявлений."""
    *entries, document = tree.children
    return evaluate(document, collect(entries))
