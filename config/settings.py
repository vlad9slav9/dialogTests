"""Централизованная конфигурация тестового окружения.

Все значения читаются из переменных окружения (файл ``.env``), чтобы не
разбрасывать ``os.getenv`` по page-объектам, фикстурам и тестам.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Настройки, загружаемые из окружения."""

    base_url: str | None = os.getenv("BASE_URL")
    responsible_username: str | None = os.getenv("RESPONSIBLE_USERNAME")
    responsible_password: str | None = os.getenv("RESPONSIBLE_PASSWORD")
    browser_path_gost: str | None = os.getenv("BROWSER_PATH_GOST")
    browser_path_yandex: str | None = os.getenv("BROWSER_PATH_YANDEX")

    def browser_path(self, browser_name: str | None) -> str | None:
        """Вернуть путь к кастомному браузеру по его имени.

        :param browser_name: имя браузера (``"gost"``, ``"yandex"`` или иное).
        :return: путь к исполняемому файлу браузера либо ``None``.
        """
        paths = {
            "gost": self.browser_path_gost,
            "yandex": self.browser_path_yandex,
        }
        return paths.get(browser_name or "")


settings = Settings()
