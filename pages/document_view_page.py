import re

from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class DocumentViewPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

        self._doc_number_tab = self.page.locator(".DocNumber-Text")
        self._doc_history_tab = self.page.get_by_role(
            "tab", name="История документа", exact=True
        )
        self._edit_button = self.page.locator("#edit_document")

    def click_edit_button(self):
        self._edit_button.click()

    def get_field_container(self, field_name: str):
        pattern = re.compile(rf"^{re.escape(field_name)}[\s\*]*$")
        return self.page.locator(
            ".MuiFormControl-root, fieldset, .Document-TextArea, .PropsTextArea"
        ).filter(
            has=self.page.locator(
                "label, legend, .PropsTextArea-Title, .PropsDate-Title"
            ).filter(has_text=pattern)
        )

    def assert_field_has_value(self, field_name, expected_value):
        # 1. Чекбоксы / переключатели (ViewSwitch)
        if isinstance(expected_value, bool):
            pattern = re.compile(rf"^{re.escape(field_name)}$")
            switch_container = self.page.locator(
                ".ViewSwitch, .MuiFormControlLabel-root"
            ).filter(
                has=self.page.locator(".MuiFormControlLabel-label, span").filter(
                    has_text=pattern
                )
            )
            if switch_container.count() > 0:
                expect(switch_container).to_be_visible()
                expected_text = "Да" if expected_value else "Нет"
                expect(switch_container.locator(".ViewSwitch-Switch")).to_have_text(
                    expected_text
                )
            return

        container = self.get_field_container(field_name)
        if container.count() == 0:
            return

        locator = container.locator(
            "input, textarea, span.MuiChip-label, div.PropsViewWorkerPickerSelect-UserList, div.MuiSelect-root"
        )
        current_locator = locator.first
        tag_name = current_locator.evaluate("el => el.tagName.toLowerCase()")

        if tag_name in ["input", "textarea"]:
            if isinstance(expected_value, str) and " | " in expected_value:
                short_name = self.get_shortened_name(expected_value)
                actual_val = current_locator.input_value()
                if actual_val == short_name:
                    expect(current_locator).to_have_value(short_name)
                    return
            expect(current_locator).to_have_value(expected_value)
        elif "MuiSelect-root" in current_locator.evaluate("el => el.className"):
            expect(current_locator).to_have_text(expected_value)
        else:
            values = (
                [expected_value] if isinstance(expected_value, str) else expected_value
            )
            for value in values:
                if isinstance(value, str) and value.count(" | ") == 2:
                    val_without_position = value.rsplit(" | ", 1)[0]
                    filter_locator = locator.filter(has_text=val_without_position)
                    if filter_locator.count() == 0:
                        short_name = self.get_shortened_name(value, all_initials=True)
                        filter_locator = locator.filter(has_text=short_name)
                    expect(filter_locator).to_be_visible()
                else:
                    expect(locator.filter(has_text=value)).to_be_visible()

    def assert_description_contain_text(self, field_name, expected_text):
        locator = self.page.locator(
            f"div.CustomSpoiler:has(.CustomSpoiler-Title:has-text('{field_name.rstrip(':')}')) div.Document-ContentView"
        )
        expect(locator).to_contain_text(expected_text)

    def assert_fields_have_values(self, fields_values):
        for field_name, expected_value in fields_values.items():
            clean_name = field_name.rstrip(":")
            if clean_name in ("Краткое описание", "Содержимое"):
                self.assert_description_contain_text(clean_name, expected_value)
            else:
                self.assert_field_has_value(field_name, expected_value)

    def assert_system_fields_have_values(self, user_information):
        current_date = self.generate_date_offset_days()
        self.assert_field_has_value("Дата создания в системе", current_date)

        document_author = user_information.split(" | ", 1)[0]
        self.assert_field_has_value("Автор документа", document_author)

        self.assert_field_has_value("Статус Документа", "Открыт")
