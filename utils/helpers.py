"""Чистые вспомогательные функции, не зависящие от Playwright.

Здесь живут генераторы и преобразователи данных, которые могут
использоваться и в page-объектах, и в тестах.
"""

from __future__ import annotations

import datetime
import random

from mimesis import Generic

generic_ru = Generic("ru")
generic_en = Generic("en")


def generate_date_offset_days(days: int = 0, year: bool = False) -> str:
    """Вернуть дату со смещением в днях (или только год).

    :param days: смещение относительно текущей даты в днях.
    :param year: если ``True`` — вернуть только год в формате ``%Y``.
    :return: дата в формате ``%d.%m.%Y`` или год в формате ``%Y``.
    """
    date_offset = datetime.datetime.now() + datetime.timedelta(days=days)
    return date_offset.strftime("%Y") if year else date_offset.strftime("%d.%m.%Y")


def generate_random_input() -> str:
    """Сгенерировать случайное значение вида ``Слово-Word/123.456``."""
    return (
        f"{generic_ru.text.word().capitalize()}-"
        f"{generic_en.text.word().capitalize()}/{random.uniform(100, 999):.3f}"
    )


def get_shortened_name(full_names, all_initials: bool = False):
    """Сократить ФИО.

    :param full_names: строка ``"Фамилия Имя Отчество"`` или их список.
    :param all_initials: ``True`` → ``"Фамилия И.О."``,
        ``False`` → ``"И. Фамилия"``.
    :return: сокращённое имя (строка) или список имён.
    """
    if isinstance(full_names, str):
        full_names = [full_names]
        single = True
    else:
        single = False

    result = []
    for full_name in full_names:
        parts = full_name.split()
        last_name = parts[0]
        first_initial = parts[1][0]
        second_initial = parts[2][0]

        if all_initials:
            short_name = f"{last_name} {first_initial}.{second_initial}."
        else:
            short_name = f"{first_initial}. {last_name}"

        result.append(short_name)

    return result[0] if single else result


def extract_user_parts(user_data: str, parts) -> str:
    """Извлечь части записи пользователя (``fio`` / ``organization`` / ``position``).

    :param user_data: строка вида ``"ФИО | Организация | Должность"``.
    :param parts: одна часть или список частей для извлечения.
    :return: извлечённые части, объединённые через ``" | "``.
    """
    if isinstance(parts, str):
        parts = [parts]
    components = user_data.split(" | ")
    mapping = {"fio": 0, "organization": 1, "position": 2}
    result = [
        components[mapping[p]]
        for p in parts
        if p in mapping and mapping[p] < len(components)
    ]
    return " | ".join(result)
