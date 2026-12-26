"""Строковые константы: типы документов, группы и уведомления."""

from __future__ import annotations

# --- Типы документов ---
DOC_TYPE_OUTGOING = "Исходящий (Автотест)"
DOC_TYPE_OUTGOING_MEDO = "Исходящий МЭДО (Автотест)"
DOC_TYPE_INCOMING = "Входящий (Автотест)"
DOC_TYPE_INTERNAL_NO_PRINT_TEMPLATE = "Внутренний. Без Шаблона Печати (Автотест)"

# --- Группы классификаторов ---
GROUP_FROM_PROFILE = "Автотестовая группа из профиля"
GROUP_MY_ORGANIZATION_USERS = "Пользователи моей организации"

# --- Уведомления и сообщения ---
NOTIFICATION_DOCUMENT_CREATED = "Документ создан"
NOTIFICATION_DOCUMENT_SAVED = "Документ сохранен"
NOTIFICATION_FIELDS_NOT_FILLED = "Не все поля заполнены корректно."
