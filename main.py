"""Консольная утилита поиска подстрок."""
import argparse
import logging
import time
from functools import wraps
from pathlib import Path
from typing import Callable, ParamSpec, TypeVar

from search import search

P = ParamSpec('P')
T = TypeVar('T')


def log_time(function: Callable[P, T]) -> Callable[P, T]:
    """Записать время выполнения функции в журнал."""
    @wraps(function)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
        start = time.perf_counter()
        try:
            return function(*args, **kwargs)
        finally:
            logging.info('Время поиска: %.6f с', time.perf_counter() - start)
    return wrapper


def main() -> None:
    """Прочитать аргументы и вывести результат."""
    parser = argparse.ArgumentParser(description='Поиск алгоритмом Бойера — Мура — Хорспула')
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--text', help='Текст для поиска')
    source.add_argument('--file', type=Path, help='Файл в кодировке UTF-8')
    parser.add_argument('patterns', nargs='+', help='Одна или несколько подстрок')
    parser.add_argument('--case-sensitive', action='store_true', help='Учитывать регистр')
    parser.add_argument('--last', action='store_true', help='Искать с конца')
    parser.add_argument('--count', type=int, help='Максимальное число совпадений')
    parser.add_argument('--time', action='store_true', help='Показать время поиска')
    parser.add_argument('--color', action='store_true', help='Выделить совпадения цветом')
    args = parser.parse_args()
    if args.count is not None and args.count < 0:
        parser.error('--count должен быть неотрицательным')
    try:
        text = args.text if args.file is None else args.file.read_text(encoding='utf-8')
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    logging.basicConfig(level=logging.INFO if args.time else logging.WARNING, format='%(message)s')
    patterns = args.patterns
    result = log_time(search)(text, patterns[0] if len(patterns) == 1 else patterns,
                              args.case_sensitive, 'last' if args.last else 'first', args.count)
    print(result)
    if args.color and result:
        found = {patterns[0]: result} if len(patterns) == 1 else result
        colors = [31, 32, 33, 34, 35, 36]
        marks = {}
        for index, pattern in enumerate(patterns):
            for position in found.get(pattern) or ():
                end = position
                folded_length = 0
                target_length = len(pattern if args.case_sensitive else pattern.casefold())
                while end < len(text) and folded_length < target_length:
                    folded_length += len(text[end] if args.case_sensitive else text[end].casefold())
                    end += 1
                for offset in range(position, end):
                    marks.setdefault(offset, colors[index % len(colors)])
        lines = text.splitlines(keepends=True)[:10]
        end = sum(map(len, lines))
        for position, char in enumerate(text[:end]):
            color = marks.get(position)
            print(f'\033[{color}m{char}\033[0m' if color and char not in '\r\n' else char, end='')
        if lines and not lines[-1].endswith(('\n', '\r')):
            print()


if __name__ == '__main__':
    main()
