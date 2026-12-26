import pytest

from data.constants import (
    DOC_TYPE_INCOMING,
    DOC_TYPE_INTERNAL_NO_PRINT_TEMPLATE,
    DOC_TYPE_OUTGOING,
    DOC_TYPE_OUTGOING_MEDO,
    GROUP_FROM_PROFILE,
    GROUP_MY_ORGANIZATION_USERS,
    NOTIFICATION_DOCUMENT_CREATED,
    NOTIFICATION_DOCUMENT_SAVED,
    NOTIFICATION_FIELDS_NOT_FILLED,
)
from data.users import (
    CROSS_DEPARTMENT_USERS,
    CURATORS_AND_OTHER_DEPARTMENTS,
    DEPARTMENT_CURATORS,
    DEPARTMENT_USERS,
    GROUP_WITH_ORGANIZATIONS_FROM_PROFILE,
    USERS_FROM_OTHER_DEPARTMENTS,
    USERS_WITH_MKU,
    USERS_WITH_MKU_AND_CURATORS,
    USERS_WITHOUT_CURATORS,
)
from pages.components.layout_component import LayoutComponent
from pages.document_edit_page import DocumentEditPage
from utils.helpers import extract_user_parts


def test_open_document_creation_window(responsible_user: LayoutComponent):
    responsible_user.click_quick_doc_create_button()
    responsible_user.assert_doc_create_window_visible()


def test_cancel_document_creation_window(responsible_user: LayoutComponent):
    responsible_user.click_quick_doc_create_button()
    responsible_user.click_cancel_doc_create_button()
    responsible_user.assert_doc_create_window_hidden()


def test_close_document_creation_window(responsible_user: LayoutComponent):
    responsible_user.click_quick_doc_create_button()
    responsible_user.click_close_doc_create_button()
    responsible_user.assert_doc_create_window_hidden()


def test_search_document_type_in_document_creation_window(
    responsible_user: LayoutComponent,
):
    responsible_user.click_quick_doc_create_button()
    responsible_user.click_doc_type_select_field()
    responsible_user.assert_dropdown_list_contain_options(DOC_TYPE_OUTGOING)
    responsible_user.assert_dropdown_list_contain_options(DOC_TYPE_OUTGOING_MEDO)
    responsible_user.assert_dropdown_list_contain_options(DOC_TYPE_INCOMING)
    responsible_user.assert_dropdown_list_contain_options(
        DOC_TYPE_INTERNAL_NO_PRINT_TEMPLATE
    )
    responsible_user.fill_doc_type_search_field("исходящий")
    responsible_user.assert_dropdown_list_contain_options(DOC_TYPE_OUTGOING)
    responsible_user.assert_dropdown_list_contain_options(DOC_TYPE_OUTGOING_MEDO)
    responsible_user.assert_dropdown_list_not_contain_options(DOC_TYPE_INCOMING)
    responsible_user.assert_dropdown_list_not_contain_options(
        DOC_TYPE_INTERNAL_NO_PRINT_TEMPLATE
    )


def test_search_nonexistent_document_type(responsible_user: LayoutComponent):
    responsible_user.click_quick_doc_create_button()
    responsible_user.click_doc_type_select_button()
    responsible_user.fill_doc_type_search_field("Негативный тест")
    responsible_user.assert_dropdown_list_without_options()


def test_reselect_document_type_in_document_creation_window(
    responsible_user: LayoutComponent,
):
    responsible_user.click_quick_doc_create_button()
    responsible_user.click_doc_type_select_button()
    responsible_user.select_doc_type(DOC_TYPE_OUTGOING)
    responsible_user.assert_doc_option_selected(DOC_TYPE_OUTGOING)
    responsible_user.click_doc_type_select_field()
    responsible_user.assert_dropdown_list_not_contain_options(DOC_TYPE_OUTGOING)
    responsible_user.assert_dropdown_list_contain_options(DOC_TYPE_INCOMING)
    responsible_user.assert_dropdown_list_contain_options(DOC_TYPE_OUTGOING_MEDO)
    responsible_user.assert_dropdown_list_contain_options(
        DOC_TYPE_INTERNAL_NO_PRINT_TEMPLATE
    )
    responsible_user.select_doc_type(DOC_TYPE_INCOMING)
    responsible_user.assert_doc_option_selected(DOC_TYPE_INCOMING)


def test_create_document_button_disabled_after_clearing_field(
    responsible_user: LayoutComponent,
):
    responsible_user.click_quick_doc_create_button()
    responsible_user.assert_doc_type_search_field_is_empty()
    responsible_user.assert_create_doc_button_disabled()
    responsible_user.click_doc_type_select_field()
    responsible_user.select_doc_type(DOC_TYPE_INCOMING)
    responsible_user.assert_doc_option_selected(DOC_TYPE_INCOMING)
    responsible_user.assert_create_doc_button_enabled()
    responsible_user.click_doc_type_search_field_clear_button()
    responsible_user.assert_doc_type_search_field_is_empty()
    responsible_user.assert_create_doc_button_disabled()


def test_autofill_default_fields(
    responsible_user: LayoutComponent, doc_edit_page: DocumentEditPage
):
    user_information = responsible_user.get_basic_user_information()
    doc_edit_page.open_doc_edit_page(DOC_TYPE_OUTGOING)
    doc_edit_page.assert_document_creation_tab_visible(DOC_TYPE_OUTGOING)
    doc_edit_page.check_default_fields(user_information)


def test_change_print_template(doc_edit_page: DocumentEditPage):
    doc_edit_page.open_doc_edit_page(DOC_TYPE_OUTGOING)
    doc_edit_page.assert_field_is_filled(
        "Шаблон (для печати) *", "Первый автотестовый шаблон"
    )
    doc_edit_page.change_print_template("второй")
    doc_edit_page.assert_field_is_filled("Шаблон (для печати) *", "Второй для печати")


def test_search_nonexistent_print_template(
    doc_edit_page: DocumentEditPage,
):
    doc_edit_page.open_doc_edit_page(DOC_TYPE_OUTGOING)
    doc_edit_page.assert_field_is_filled(
        "Шаблон (для печати) *", "Первый автотестовый шаблон"
    )
    doc_edit_page.clear_classifier_by_name("Шаблон (для печати) *")
    doc_edit_page.enter_text_in_the_classifier(
        "Шаблон (для печати) *", "второй несуществующий"
    )
    doc_edit_page.assert_dropdown_list_without_options()


def test_check_empty_print_template(doc_edit_page: DocumentEditPage):
    doc_edit_page.open_doc_edit_page(DOC_TYPE_INTERNAL_NO_PRINT_TEMPLATE)
    doc_edit_page.assert_field_is_empty_by_name("Шаблон (для печати)")
    doc_edit_page.click_classifier("Шаблон (для печати)")
    doc_edit_page.assert_dropdown_list_without_options()


def test_fill_content_editor_via_content_template(
    doc_edit_page: DocumentEditPage,
):
    doc_edit_page.open_doc_edit_page(DOC_TYPE_OUTGOING)
    doc_edit_page.assert_content_editor_is_empty()
    doc_edit_page.select_content_template("Первый шаблон для Исходящего документа")
    doc_edit_page.assert_content_editor_has_text(
        "Автотест для проверки добавления первого шаблона содержимого!"
    )
    doc_edit_page.select_content_template("Второй свой шаблон для Исходящего документа")
    doc_edit_page.assert_content_editor_has_text(
        "Автотест для проверки добавления первого шаблона содержимого!"
        "Это второй шаблон для автотеста, который проверяет, что добавляется второй шаблон в дополнении к первому"
    )


def test_select_empty_content_template(doc_edit_page: DocumentEditPage):
    doc_edit_page.open_doc_edit_page(DOC_TYPE_OUTGOING)
    doc_edit_page.select_content_template("Без шаблона")
    doc_edit_page.assert_content_editor_is_empty()


@pytest.mark.parametrize(
    "field_name",
    [
        "Вид документа",
        "Тематика",
        "Корреспондент",
        "Встреча с коллективами предприятий",
        "Выездные совещания",
        "Размер шрифта(при печати)",
    ],
)
def test_search_option_in_classifier(doc_edit_page: DocumentEditPage, field_name):
    doc_edit_page.open_doc_edit_page(DOC_TYPE_OUTGOING)
    doc_edit_page.enter_text_in_the_classifier(field_name, "тест значение")
    doc_edit_page.assert_dropdown_list_contain_text("тест значение")
    doc_edit_page.assert_dropdown_list_not_contain_text("негативная проверка")


def test_fill_organization_classifier_via_group(
    doc_edit_page: DocumentEditPage,
):
    doc_edit_page.open_doc_edit_page(DOC_TYPE_OUTGOING)
    doc_edit_page.fill_classifier_group("Выберите группу", GROUP_FROM_PROFILE)
    doc_edit_page.assert_field_is_filled(
        "target_department_after_sign",
        GROUP_WITH_ORGANIZATIONS_FROM_PROFILE,
        is_multiform=True,
    )
    doc_edit_page.clear_group_field_by_id("target_department_after_sign")
    doc_edit_page.assert_group_and_field_is_empty("target_department_after_sign")


def test_fill_user_classifier_via_grop(doc_edit_page: DocumentEditPage):
    doc_edit_page.open_doc_edit_page(DOC_TYPE_OUTGOING)
    doc_edit_page.fill_classifier_group(
        "Добавить из группы", GROUP_MY_ORGANIZATION_USERS
    )
    doc_edit_page.assert_field_is_filled(
        "send_forward_after_signature",
        DEPARTMENT_USERS,
        is_multiform=True,
    )
    doc_edit_page.clear_group_field_by_id("send_forward_after_signature")
    doc_edit_page.assert_group_and_field_is_empty("send_forward_after_signature")


@pytest.mark.parametrize(
    "main_field, second_field",
    [("signature", "position"), ("coordinator_name", "coordinator_pos")],
)
def test_autofill_position_classifier(
    doc_edit_page: DocumentEditPage, main_field, second_field
):
    doc_edit_page.open_doc_edit_page(DOC_TYPE_OUTGOING)
    doc_edit_page.fill_classifier_by_id(main_field, DEPARTMENT_USERS[0])
    doc_edit_page.assert_field_is_filled(
        second_field,
        extract_user_parts(DEPARTMENT_USERS[0], parts="position"),
    )
    doc_edit_page.clear_classifier_by_id(main_field)
    doc_edit_page.assert_field_is_empty_by_id(main_field)
    doc_edit_page.assert_field_is_empty_by_id(second_field)
    doc_edit_page.fill_classifier_by_id(main_field, DEPARTMENT_USERS[1])
    doc_edit_page.assert_field_is_filled(
        second_field,
        extract_user_parts(DEPARTMENT_USERS[1], parts="position"),
    )


def test_search_user_in_creation_document_fields(
    doc_edit_page: DocumentEditPage,
):
    doc_edit_page.open_doc_edit_page(DOC_TYPE_OUTGOING)
    doc_edit_page.clear_multivalues_field("От кого")
    doc_edit_page.assert_picker_contain_users("От кого", CROSS_DEPARTMENT_USERS)
    doc_edit_page.assert_picker_contain_users("Кому", CROSS_DEPARTMENT_USERS)
    doc_edit_page.assert_picker_contain_users("Подпись", USERS_WITH_MKU_AND_CURATORS)
    doc_edit_page.assert_picker_not_contain_users(
        "Подпись", USERS_FROM_OTHER_DEPARTMENTS
    )
    doc_edit_page.assert_picker_contain_users(
        "Имя согласователя", USERS_WITH_MKU_AND_CURATORS
    )
    doc_edit_page.assert_picker_not_contain_users(
        "Имя согласователя", USERS_FROM_OTHER_DEPARTMENTS
    )
    doc_edit_page.assert_picker_contain_users(
        "Ответственный исполнитель", CROSS_DEPARTMENT_USERS
    )
    doc_edit_page.assert_picker_contain_users(
        "Получатели после подписания", USERS_WITH_MKU_AND_CURATORS
    )
    doc_edit_page.assert_picker_not_contain_users(
        "Получатели после подписания", USERS_FROM_OTHER_DEPARTMENTS
    )
    doc_edit_page.assert_picker_contain_users(
        "Пользователи своей орги",
        USERS_WITH_MKU_AND_CURATORS,
        fill_field=False,
    )
    doc_edit_page.assert_picker_not_contain_users(
        "Пользователи своей орги",
        USERS_FROM_OTHER_DEPARTMENTS,
        fill_field=False,
    )


def test_search_user_in_creation_document_medo_fields(
    doc_edit_page: DocumentEditPage,
):
    doc_edit_page.open_doc_edit_page(DOC_TYPE_OUTGOING_MEDO)
    doc_edit_page.clear_multivalues_field("От кого")
    doc_edit_page.assert_picker_contain_users("От кого", USERS_WITHOUT_CURATORS)
    doc_edit_page.assert_picker_not_contain_users("От кого", DEPARTMENT_CURATORS)
    doc_edit_page.assert_picker_contain_users(
        "Кому", CROSS_DEPARTMENT_USERS, fill_field=False
    )
    doc_edit_page.assert_picker_contain_users(
        "Подпись", CROSS_DEPARTMENT_USERS, fill_field=False
    )
    doc_edit_page.assert_picker_contain_users(
        "Имя согласователя", CROSS_DEPARTMENT_USERS, fill_field=False
    )
    doc_edit_page.assert_picker_contain_users(
        "Ответственный исполнитель",
        CROSS_DEPARTMENT_USERS,
        fill_field=False,
    )
    doc_edit_page.assert_picker_contain_users(
        "Получатели после подписания", USERS_WITH_MKU
    )
    doc_edit_page.assert_picker_not_contain_users(
        "Получатели после подписания", CURATORS_AND_OTHER_DEPARTMENTS
    )
    doc_edit_page.assert_picker_contain_users(
        "Пользователи своей орги", USERS_WITH_MKU_AND_CURATORS
    )
    doc_edit_page.assert_picker_not_contain_users(
        "Пользователи своей орги", USERS_FROM_OTHER_DEPARTMENTS
    )


@pytest.mark.parametrize(
    "save_action", ["click_upper_save_button", "click_bottom_save_button"]
)
def test_save_document_buttons(doc_edit_page: DocumentEditPage, save_action):
    doc_edit_page.open_doc_edit_page(DOC_TYPE_INTERNAL_NO_PRINT_TEMPLATE)
    doc_edit_page.fill_short_description()
    getattr(doc_edit_page, save_action)()
    doc_edit_page.assert_document_tab_visible("Документ №")
    doc_edit_page.assert_snackbar_displayed(NOTIFICATION_DOCUMENT_CREATED)


@pytest.mark.parametrize(
    "save_action", ["click_upper_edit_button", "click_bottom_edit_button"]
)
def test_edit_document_buttons(doc_edit_page: DocumentEditPage, save_action):
    doc_edit_page.open_doc_edit_page(DOC_TYPE_INTERNAL_NO_PRINT_TEMPLATE)
    doc_edit_page.fill_short_description()
    getattr(doc_edit_page, save_action)()
    doc_edit_page.assert_document_tab_visible("Редактирование документа №")
    doc_edit_page.assert_snackbar_displayed(NOTIFICATION_DOCUMENT_CREATED)


@pytest.mark.parametrize(
    "save_action",
    [
        "click_upper_save_button",
        "click_upper_edit_button",
        "click_bottom_save_button",
        "click_bottom_edit_button",
    ],
)
def test_save_document_without_filling_required_fields(
    doc_edit_page: DocumentEditPage, save_action
):
    doc_edit_page.open_doc_edit_page(DOC_TYPE_OUTGOING)
    doc_edit_page.clear_property("Срок исполнения *")
    doc_edit_page.clear_property("Дата документа *")
    doc_edit_page.clear_print_template()
    getattr(doc_edit_page, save_action)()
    doc_edit_page.assert_document_creation_tab_visible(DOC_TYPE_OUTGOING)
    doc_edit_page.assert_required_field_error_displayed(
        "Срок исполнения должен быть датой"
    )
    doc_edit_page.assert_required_field_error_displayed(
        'Значение поля "Дата документа" должно быть датой'
    )
    doc_edit_page.assert_required_field_error_displayed(
        'Значение поля "Тип документа" не может быть пустым.'
    )
    doc_edit_page.assert_required_field_error_displayed(
        'Значение поля "№ документа" не может быть пустым.'
    )
    doc_edit_page.assert_required_field_error_displayed(
        'Значение поля "Вид документа" не может быть пустым.'
    )
    doc_edit_page.assert_required_field_error_displayed(
        'Значение поля "Краткое описание" не может быть пустым.'
    )
    doc_edit_page.assert_required_field_error_displayed(
        'Значение поля "Шаблон (для печати)" не может быть пустым.'
    )
    doc_edit_page.assert_snackbar_displayed(NOTIFICATION_FIELDS_NOT_FILLED)


def test_create_document_with_all_fields(
    responsible_user: LayoutComponent, doc_edit_page: DocumentEditPage
):
    user_information = responsible_user.get_basic_user_information()
    doc_view_page, fields_values = doc_edit_page.create_document(DOC_TYPE_OUTGOING)
    doc_view_page.assert_snackbar_displayed(NOTIFICATION_DOCUMENT_CREATED)
    doc_view_page.assert_fields_have_values(fields_values)
    doc_view_page.assert_system_fields_have_values(user_information)


def test_create_document_with_only_required_fields(
    responsible_user: LayoutComponent, doc_edit_page: DocumentEditPage
):
    user_information = responsible_user.get_basic_user_information()
    doc_view_page, fields_values = doc_edit_page.create_document(
        DOC_TYPE_OUTGOING,
        only_required_fields=True,
    )
    doc_view_page.assert_snackbar_displayed(NOTIFICATION_DOCUMENT_CREATED)
    doc_view_page.assert_fields_have_values(fields_values)
    doc_view_page.assert_system_fields_have_values(user_information)


# НЕ ДОДЕЛАН: некорректно работает с чекбоксами (мб выключать при редактировании и проверять выключенные???)
def test_edit_document(
    responsible_user: LayoutComponent, doc_edit_page: DocumentEditPage
):
    user_information = responsible_user.get_basic_user_information()
    doc_view_page, fields_values = doc_edit_page.create_document(DOC_TYPE_OUTGOING)
    doc_view_page.assert_snackbar_displayed(NOTIFICATION_DOCUMENT_CREATED)
    doc_view_page.assert_fields_have_values(fields_values)
    doc_view_page.assert_system_fields_have_values(user_information)
    doc_view_page.click_edit_button()
    doc_edit_page.assert_document_tab_visible("Редактирование документа  № АвтоИсход")
    doc_edit_page.clear_editable_fields()
    edited_fields_values = doc_edit_page.fill_empty_fields()
    doc_edit_page.click_bottom_save_button()
    doc_view_page.assert_snackbar_displayed(NOTIFICATION_DOCUMENT_SAVED)
    doc_view_page.assert_fields_have_values(edited_fields_values)
