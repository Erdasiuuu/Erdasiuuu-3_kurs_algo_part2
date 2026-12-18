"""Поиск подстрок алгоритмом Бойера — Мура — Хорспула."""

from collections.abc import Sequence


def _positions(text: str, pattern: str) -> list[int]:
    """Вернуть все позиции, включая пересекающиеся совпадения."""
    size = len(pattern)
    if not size:
        return list(range(len(text) + 1))
    shifts = {char: size - index - 1 for index, char in enumerate(pattern[:-1])}
    result = []
    start = 0
    while start <= len(text) - size:
        index = size - 1
        while index >= 0 and pattern[index] == text[start + index]:
            index -= 1
        if index < 0:
            result.append(start)
        start += shifts.get(text[start + size - 1], size)
    return result


def _fold(text: str) -> tuple[str, list[int], set[int]]:
    """Преобразовать регистр и сохранить границы исходных символов."""
    pieces = [char.casefold() for char in text]
    offsets = []
    boundaries = {0}
    for index, piece in enumerate(pieces):
        offsets.extend([index] * len(piece))
        boundaries.add(len(offsets))
    offsets.append(len(text))
    return ''.join(pieces), offsets, boundaries


def search(string: str, sub_string: str | Sequence[str],
           case_sensitivity: bool = False, method: str = 'first',
           count: int | None = None) -> tuple[int, ...] | dict[str, tuple[int, ...] | None] | None:
    """Найти вхождения; count ограничивает общее число совпадений."""
    if method not in ('first', 'last'):
        raise ValueError("method должен быть 'first' или 'last'")
    if count is not None and count < 0:
        raise ValueError('count не может быть отрицательным')
    single = isinstance(sub_string, str)
    patterns = [sub_string] if single else list(sub_string)
    if not all(isinstance(pattern, str) for pattern in patterns):
        raise TypeError('Подстроки должны быть строками')
    text, offsets, boundaries = (string, list(range(len(string) + 1)), set(range(len(string) + 1))) if case_sensitivity else _fold(string)
    matches = []
    for order, pattern in enumerate(patterns):
        needle = pattern if case_sensitivity else pattern.casefold()
        for position in _positions(text, needle):
            if position in boundaries and position + len(needle) in boundaries:
                matches.append((offsets[position], order))
    matches.sort(key=lambda item: (-item[0], item[1]) if method == 'last' else item)
    if count is not None:
        matches = matches[:count]
    if not matches:
        return None
    if single:
        return tuple(position for position, _ in matches)
    result: dict[str, list[int]] = {pattern: [] for pattern in patterns}
    for position, order in matches:
        result[patterns[order]].append(position)
    return {pattern: tuple(positions) if positions else None for pattern, positions in result.items()}
